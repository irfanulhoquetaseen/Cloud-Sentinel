"""Archive postmortems locally and, when configured, in private object storage."""
from __future__ import annotations

import json
import os
from pathlib import Path
from uuid import uuid4

from shared.contracts import postmortem_markdown
from shared.store import SupabaseStore, get_store


def _atomic_write(path: Path, contents: bytes) -> None:
    temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        temporary.write_bytes(contents)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def archive_report(report: dict, *, store=None, directory: Path = Path("data/postmortems"),
                   expires_in: int = 3600) -> dict:
    """Save JSON and Markdown; return an ephemeral signed Markdown URL when uploaded.

    A remote failure leaves the local copy available and is reported explicitly.
    Each remote upload uses a unique revision to avoid mixed versions on retry.
    """
    incident_id = report.get("incident_id")
    if isinstance(incident_id, bool) or not isinstance(incident_id, int) or incident_id < 1:
        raise ValueError("incident_id must be a positive integer")
    if isinstance(expires_in, bool) or not isinstance(expires_in, int) or expires_in < 1:
        raise ValueError("expires_in must be a positive integer")
    markdown = postmortem_markdown(report).encode("utf-8")
    payload = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    revision = uuid4().hex
    local = directory / str(incident_id) / revision
    local.mkdir(parents=True)
    _atomic_write(local / "report.json", payload)
    _atomic_write(local / "report.md", markdown)
    result = {"incident_id": incident_id, "backend": "local", "directory": str(local),
              "archive_url": None, "error": None}
    store = store if store is not None else get_store()
    if not isinstance(store, SupabaseStore):
        return result
    prefix = f"incidents/{incident_id}/{revision}"
    try:
        # A signed URL does not protect objects in a public bucket.
        if store._db.storage.get_bucket("postmortems").public is not False:
            raise ValueError("Postmortem bucket must be private")
        bucket = store._db.storage.from_("postmortems")
        bucket.upload(f"{prefix}/report.json", payload, {"content-type": "application/json", "upsert": "false"})
        bucket.upload(f"{prefix}/report.md", markdown, {"content-type": "text/markdown; charset=utf-8", "upsert": "false"})
        signed = bucket.create_signed_url(f"{prefix}/report.md", expires_in)
        url = signed.get("signedURL") or signed.get("signedUrl")
        if not isinstance(url, str) or not url.startswith("https://"):
            raise ValueError("Storage returned no signed URL")
    except Exception:
        # Never put credentials, object URLs, or provider error details in logs.
        result["error"] = "Remote archive failed; the local copy is available."
        return result
    result.update(backend="supabase", archive_url=url, object_prefix=prefix)
    return result

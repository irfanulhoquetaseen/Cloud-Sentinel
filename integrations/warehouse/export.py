"""Export a bounded, privacy-conscious analytics projection to daily Parquet files."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import duckdb

from shared.store import WAREHOUSE_COLUMNS, get_store

SAVING_ACTIONS = {"KILL", "PAUSE", "TOOL_DENY", "TOOL_REWRITE"}


def export(root: Path, store=None, page_size: int = 1000) -> dict:
    """Publish an export only after every table succeeds; old snapshots remain intact.

    High-water IDs bound each table, but this is not a cross-table database snapshot.
    """
    if page_size < 1:
        raise ValueError("page_size must be positive")
    store = store or get_store()
    root = Path(root)
    run_id = uuid4().hex
    run = root / "runs" / run_id
    run.mkdir(parents=True)
    highwater = {table: store.warehouse_highwater(table) for table in WAREHOUSE_COLUMNS}
    counts = {}
    db = duckdb.connect()
    db.execute("SET TimeZone = 'UTC'")
    try:
        for table, cols in WAREHOUSE_COLUMNS.items():
            source = run / (table + ".jsonl")
            roi_file = run / "roi.jsonl"
            count = roi_count = after = 0
            with source.open("w", encoding="utf-8") as output, roi_file.open("w", encoding="utf-8") if table == "actions" else open(os.devnull, "w") as roi:
                while after < highwater[table]:
                    rows = store.warehouse_page(table, after, page_size)
                    if not rows:
                        break
                    for row in rows:
                        row_id = int(row["id"])
                        if row_id <= after:
                            raise ValueError("warehouse page IDs must increase")
                        if row_id > highwater[table]:
                            break
                        after = row_id
                        stamp = datetime.fromisoformat(str(row["created_at"]).replace("Z", "+00:00"))
                        if stamp.tzinfo is None:
                            raise ValueError("warehouse timestamps must include a timezone")
                        row = {col: row.get(col) for col in cols}
                        row["created_at"] = stamp.astimezone(timezone.utc).isoformat()
                        line = json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n"
                        output.write(line)
                        count += 1
                        if table == "actions" and row.get("action") in SAVING_ACTIONS and float(row.get("usd_saved_estimate") or 0) > 0:
                            roi.write(line)
                            roi_count += 1
                    if int(rows[-1]["id"]) > highwater[table]:
                        break
            counts[table] = count
            for name, file, size in [(table, source, count)] + ([("roi", roi_file, roi_count)] if table == "actions" else []):
                if size:
                    # JSON types are explicitly declared so all-null pages remain queryable.
                    types = {col: ("BIGINT" if col == "id" else "DOUBLE" if col in ("cost_usd", "usd_saved_estimate") else "VARCHAR") for col in cols}
                    source_path = str(file).replace("'", "''")
                    schema = "{" + ", ".join(f"'{key}': '{value}'" for key, value in types.items()) + "}"
                    db.execute(f"CREATE OR REPLACE TEMP VIEW input_rows AS SELECT *, CAST(CAST(created_at AS TIMESTAMPTZ) AS DATE) AS date FROM read_json('{source_path}', columns = {schema}, format = 'newline_delimited')")
                    db.execute("COPY input_rows TO ? (FORMAT PARQUET, PARTITION_BY (date))", [str(run / name)])
                file.unlink()
            if table == "actions":
                counts["roi"] = roi_count
    finally:
        db.close()
    manifest = {"version": 1, "run": run_id, "counts": counts, "highwater": highwater}
    temporary = root / (".latest-" + run_id + ".json")
    temporary.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    os.replace(temporary, root / "latest.json")
    return manifest

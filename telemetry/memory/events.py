"""Best-effort, asynchronous indexing of completed memory events."""
from dataclasses import dataclass, replace
import logging
import queue
import threading

from . import MemoryDoc

log = logging.getLogger(__name__)
_pending = queue.Queue(maxsize=1000)
_worker = None
_lock = threading.Lock()


@dataclass(frozen=True)
class _Heal:
    doc_id: str
    fix: str


def _run() -> None:
    from telemetry import memory

    while True:
        item = _pending.get()
        try:
            if isinstance(item, threading.Event):
                item.set()
            elif isinstance(item, _Heal):
                doc = memory.get_store().get_doc(item.doc_id)
                if doc is None:
                    log.warning("Cannot index heal: verdict document is not available")
                else:
                    old_suffix = "\nApplied fix: " + doc.fix if doc.outcome == "healed" and doc.fix else ""
                    text = doc.text[:-len(old_suffix)] if old_suffix and doc.text.endswith(old_suffix) else doc.text
                    memory.index_doc(replace(doc, text=text + "\nApplied fix: " + item.fix,
                                             fix=item.fix, outcome="healed"))
            elif item.kind == "postmortem":
                memory.index_postmortem(item)
            else:
                previous = memory.get_store().get_doc(item.doc_id)
                # A delayed duplicate verdict must not erase an applied heal.
                if previous is None or previous.outcome != "healed":
                    memory.index_doc(item)
        except Exception:
            # Indexing and provider failures must not propagate into the engine.
            log.warning("Background memory indexing failed")
        finally:
            _pending.task_done()


def on_event(event: dict) -> None:
    """Queue a completed verdict, applied heal, or postmortem snapshot.

    Verdict and postmortem events provide a MemoryDoc snapshot. A heal provides
    its verdict document ID and the applied fix; the worker reads the document.
    """
    from . import settings

    global _worker
    try:
        if not getattr(settings, "memory_enabled", False):
            return
        kind = event.get("event")
        if kind == "heal.applied":
            doc_id, fix = event.get("doc_id"), event.get("fix")
            if not isinstance(doc_id, str) or not doc_id.startswith("verdict:") or not isinstance(fix, str) or not fix:
                return
            item = _Heal(doc_id, fix)
        else:
            doc = event.get("doc")
            if not isinstance(doc, MemoryDoc) or not doc.doc_id or not doc.text:
                return
            if kind == "verdict":
                if (doc.kind != "verdict" or not doc.doc_id.startswith("verdict:")
                        or event.get("action") not in {"PAUSE", "KILL"} or doc.fix or doc.outcome):
                    return
            elif kind == "postmortem":
                if doc.kind != "postmortem" or not doc.doc_id.startswith("postmortem:"):
                    return
            else:
                return
            item = replace(doc)
        with _lock:
            if _worker is None or not _worker.is_alive():
                _worker = threading.Thread(target=_run, name="memory-indexer", daemon=True)
                _worker.start()
            _pending.put_nowait(item)
    except queue.Full:
        log.warning("Background memory queue is full; event was dropped")
    except Exception:
        log.warning("Could not enqueue memory event")


def flush(timeout: float = 5.0) -> bool:
    """Wait for previously submitted events; intended for tests and shutdown."""
    barrier = threading.Event()
    with _lock:
        if _worker is None or not _worker.is_alive():
            return True
        try:
            _pending.put_nowait(barrier)
        except queue.Full:
            return False
    return barrier.wait(timeout)

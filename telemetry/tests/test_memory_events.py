"""Background memory indexing is nonblocking and preserves completed events."""
from dataclasses import replace
from queue import Full
from threading import Event
from time import perf_counter_ns
from types import SimpleNamespace

import pytest

from shared.store import LocalStore
from telemetry import memory
from telemetry.memory import MemoryDoc, SqliteMemoryStore, events
from telemetry.memory.embed import Embedder


@pytest.fixture
def backend(monkeypatch):
    assert events.flush(5)
    db = LocalStore(":memory:")
    store = SqliteMemoryStore(db, Embedder())
    monkeypatch.setattr(memory, "settings", SimpleNamespace(memory_enabled=True, memory_min_vector_score=0.0))
    monkeypatch.setattr(memory, "get_store", lambda: store)
    yield store
    assert events.flush(5)
    db._conn.close()


def doc():
    return MemoryDoc("verdict:42", "verdict", "beta", "semantic_loop",
                     "orders API retries; reason: repeated failures", None, None, "2026-01-01")


def test_verdict_and_applied_heal_replace_same_document(backend):
    initial = doc()
    memory.on_event({"event": "verdict", "action": "PAUSE", "doc": initial})
    healed = replace(initial, text=initial.text + "\nApplied fix: bound retries", fix="bound retries", outcome="healed")
    memory.on_event({"event": "heal.applied", "doc_id": initial.doc_id, "fix": "bound retries"})
    memory.on_event({"event": "heal.applied", "doc_id": initial.doc_id, "fix": "bound retries"})
    memory.on_event({"event": "verdict", "action": "PAUSE", "doc": initial})
    assert events.flush(5)
    results = backend.search_similar("orders retries", k=10)
    assert [result.doc for result in results] == [healed]


def test_postmortem_is_chunked_and_reindexed(backend):
    report = replace(doc(), doc_id="postmortem:7", kind="postmortem", text="Symptoms: " + "loop " * 500)
    memory.on_event({"event": "postmortem", "doc": report})
    assert events.flush(5)
    assert len(backend.db.execute("select doc_id from memory_docs").fetchall()) > 1
    memory.on_event({"event": "postmortem", "doc": replace(report, text="Symptoms: loop fixed")})
    assert events.flush(5)
    assert [row[0] for row in backend.db.execute("select doc_id from memory_docs")] == ["postmortem:7#0"]


def test_disabled_and_unfinished_events_are_ignored(backend, monkeypatch):
    memory.on_event({"event": "verdict", "action": "WARN", "doc": doc()})
    memory.on_event({"event": "heal.proposed", "doc_id": doc().doc_id, "fix": "proposed only"})
    monkeypatch.setattr(memory, "settings", SimpleNamespace(memory_enabled=False))
    memory.on_event({"event": "verdict", "action": "KILL", "doc": doc()})
    assert events.flush(5)
    assert backend.db.execute("select count(*) from memory_docs").fetchone()[0] == 0


def test_slow_indexer_does_not_block_caller(backend, monkeypatch):
    started, release = Event(), Event()
    original = backend.index_doc

    def slow(document):
        started.set()
        assert release.wait(5)
        original(document)

    monkeypatch.setattr(backend, "index_doc", slow)
    try:
        start = perf_counter_ns()
        memory.on_event({"event": "verdict", "action": "PAUSE", "doc": doc()})
        elapsed = (perf_counter_ns() - start) / 1_000_000_000
        assert started.wait(2)
        print(f"background event enqueue: {elapsed * 1000:.3f} ms")
        assert elapsed < 0.25
    finally:
        release.set()
    assert events.flush(5)
    assert backend.search_similar("orders retries")[0].doc == doc()


def test_indexer_recovers_after_failure(backend, monkeypatch):
    original = backend.index_doc
    calls = []

    def fails_once(document):
        calls.append(document.doc_id)
        if len(calls) == 1:
            raise RuntimeError("provider failed")
        original(document)

    monkeypatch.setattr(backend, "index_doc", fails_once)
    memory.on_event({"event": "verdict", "action": "PAUSE", "doc": doc()})
    memory.on_event({"event": "verdict", "action": "KILL", "doc": replace(doc(), doc_id="verdict:43")})
    assert events.flush(5)
    assert calls == ["verdict:42", "verdict:43"]
    assert backend.search_similar("orders retries")[0].doc.doc_id == "verdict:43"


def test_full_queue_does_not_raise(backend, monkeypatch, caplog):
    def full(_item):
        raise Full

    with monkeypatch.context() as context:
        context.setattr(events._pending, "put_nowait", full)
        memory.on_event({"event": "verdict", "action": "PAUSE", "doc": doc()})
    assert "queue is full" in caplog.text


def test_heal_without_existing_verdict_does_not_create_partial_document(backend, caplog):
    memory.on_event({"event": "heal.applied", "doc_id": "verdict:missing", "fix": "bounded retries"})
    assert events.flush(5)
    assert backend.get_doc("verdict:missing") is None
    assert "verdict document is not available" in caplog.text

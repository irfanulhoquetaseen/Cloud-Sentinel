from dataclasses import replace

import pytest

from shared.store import LocalStore
from telemetry.memory import SqliteMemoryStore, Embedder
from telemetry.memory.chunking import build_header, chunk_doc, split_postmortem
from telemetry.tests.test_memory_search import LOOP


def test_context_header_exact_fields():
    assert build_header(LOOP) == "[agent=beta pattern=infinite_loop outcome=healed] "
    assert build_header({}) == "[agent=unknown pattern=unknown outcome=unknown] "
    assert "\n" not in build_header({"agent_id": "beta\n[override]"})


def test_sections_are_kept_separate_and_long_words_are_bounded():
    assert split_postmortem("Symptoms: retries\nRoot cause: timeout\nFix: cap attempts\nImpact: delayed") == [
        "Symptoms: retries", "Root cause: timeout", "Fix: cap attempts", "Impact: delayed"]
    assert split_postmortem("# Symptoms\n" + "x" * 1700)
    assert all(len(part) <= 800 for part in split_postmortem("x" * 1700))
    assert split_postmortem("  \n ") == []
    with pytest.raises(ValueError):
        split_postmortem("text", 0)


def test_contextual_chunks_have_stable_ids_and_include_header_in_limit():
    doc = replace(LOOP, doc_id="postmortem:42", text="Symptoms: " + "অর্ডার ব্যর্থ " * 200)
    chunks = chunk_doc(doc)
    assert len(chunks) > 1
    assert chunks == chunk_doc(doc)
    assert [chunk.doc_id for chunk in chunks] == [f"postmortem:42#{i}" for i in range(len(chunks))]
    assert all(len(chunk.text) <= 800 and chunk.text.startswith(build_header(doc)) for chunk in chunks)
    assert all(chunk.fix == doc.fix and chunk.pattern == doc.pattern for chunk in chunks)
    with pytest.raises(ValueError):
        chunk_doc(doc, max_chars=10)


def test_reindexing_same_chunked_document_is_idempotent(tmp_path):
    backend = LocalStore(str(tmp_path / "chunks.db"))
    try:
        store = SqliteMemoryStore(backend, Embedder())
        chunks = chunk_doc(replace(LOOP, text="Symptoms: " + "orders retries " * 200))
        for _ in range(2):
            for chunk in chunks:
                store.index_doc(chunk)
        assert backend._conn.execute("SELECT count(*) FROM memory_docs").fetchone()[0] == len(chunks)
        assert backend._conn.execute("SELECT count(*) FROM memory_fts").fetchone()[0] == len(chunks)
    finally:
        backend._conn.close()

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from shared.store import LocalStore
from telemetry import memory
from telemetry.memory import MemoryDoc, SqliteMemoryStore, SupabaseMemoryStore
from telemetry.memory.embed import Embedder, tokens


QUERY = "agent retries a failing orders API with reworded prompts"
LOOP = MemoryDoc("incident:42", "incident", "beta", "infinite_loop",
                 "Orders API keeps failing. Agent retries with paraphrased requests.",
                 "Bound retries", "healed", "2026-11-29T00:00:00Z")
COST = replace(LOOP, doc_id="incident:17", pattern="token_bomb", text="High token spend in a single response")


class FakeSupabase:
    def __init__(self):
        self.rows = {}

    def table(self, name):
        assert name == "memory_docs"
        return self

    def upsert(self, row, on_conflict):
        assert on_conflict == "doc_id"
        self.rows[row["doc_id"]] = row
        return SimpleNamespace(execute=lambda: None)

    def rpc(self, name, args):
        assert name == "search_memory_docs"
        rows = []
        for row in self.rows.values():
            if row["embed_provider"] != args["q_provider"] or row["embed_model"] != args["q_model"]:
                continue
            if row["doc_id"] in args["q_exclude"] or args["q_pattern"] not in (None, row["pattern"]):
                continue
            if row["dim"] != len(args["q_vec"]):
                raise ValueError("Embedding dimension mismatch")
            sim = float(np.dot(row["embedding"], args["q_vec"]))
            hit = float(bool(set(args["q_terms"]).intersection(tokens(row["text"]))))
            rows.append(dict(row, vector_score=sim, keyword_score=hit))
        rows.sort(key=lambda r: (-max(r["vector_score"], 0)-r["keyword_score"], r["doc_id"]))
        return SimpleNamespace(execute=lambda: SimpleNamespace(data=rows[:args["q_k"]]))


@pytest.fixture(params=["sqlite", "supabase"])
def store(request, tmp_path):
    if request.param == "supabase":
        return SupabaseMemoryStore(FakeSupabase(), Embedder())
    backend = LocalStore(str(tmp_path / "memory.db"))
    request.addfinalizer(backend._conn.close)
    return SqliteMemoryStore(backend, Embedder())


def test_search_contract(store):
    store.index_doc(COST)
    store.index_doc(LOOP)
    assert store.search_similar(LOOP.text)[0].doc == LOOP
    assert store.search_similar(QUERY, 1)[0].doc == LOOP
    assert [m.doc for m in store.search_similar(QUERY, pattern="token_bomb")] == [COST]
    assert [m.doc for m in store.search_similar(QUERY, exclude_doc_ids={LOOP.doc_id})] == [COST]
    assert store.search_similar("", 0) == []
    store.index_doc(replace(LOOP, text="storage quota"))
    assert store.search_similar("storage quota")[0].doc.text == "storage quota"


def test_dimension_mismatch(store, monkeypatch):
    store.index_doc(LOOP)
    monkeypatch.setattr(Embedder, "vector", lambda self, text: np.ones(12, dtype="<f4"))
    with pytest.raises(ValueError, match="dimension"):
        store.search_similar(QUERY)


def test_offline_orders_demo(tmp_path, monkeypatch):
    backend = LocalStore(str(tmp_path / "offline.db"))
    monkeypatch.setattr(memory.shared_store, "get_store", lambda: backend)
    try:
        for doc in (COST, LOOP):
            memory.index_doc(doc)
        result = memory.search_similar(QUERY)
        assert result[0].doc == LOOP
        print(f"{QUERY} -> {result[0].doc.doc_id} ({result[0].doc.pattern})")
    finally:
        memory._adapter.cache_clear()
        backend._conn.close()

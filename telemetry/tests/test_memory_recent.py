from types import SimpleNamespace

import pytest

from shared.store import LocalStore
from telemetry import memory
from telemetry.memory import Embedder, MemoryDoc, SqliteMemoryStore, SupabaseMemoryStore


def doc(doc_id, created_at):
    return MemoryDoc(doc_id, "verdict", "beta", "infinite_loop", "synthetic retry loop",
                     None, None, created_at)


class FakeClient:
    def __init__(self):
        self.rows = {}
        self.calls = []

    def table(self, name):
        assert name == "memory_docs"
        return self

    def upsert(self, row, on_conflict):
        self.rows[row["doc_id"]] = row
        return SimpleNamespace(execute=lambda: None)

    def select(self, columns):
        self.calls.append(("select", columns))
        return self

    def order(self, column, **kwargs):
        self.calls.append(("order", column, kwargs))
        return self

    def limit(self, count):
        self.count = count
        return self

    def execute(self):
        rows = sorted(self.rows.values(), key=lambda row: row["doc_id"])
        rows.sort(key=lambda row: row["created_at"], reverse=True)
        return SimpleNamespace(data=[{key: row[key] for key in MemoryDoc.__dataclass_fields__}
                                     for row in rows[:self.count]])


@pytest.fixture(params=["sqlite", "supabase"])
def store(request, tmp_path):
    if request.param == "supabase":
        return SupabaseMemoryStore(FakeClient(), Embedder())
    backend = LocalStore(str(tmp_path / "recent.db"))
    request.addfinalizer(backend._conn.close)
    return SqliteMemoryStore(backend, Embedder())


def test_recent_orders_limits_and_returns_documents(store):
    assert store.list_recent() == []
    old = doc("old", "2026-11-01T00:00:00Z")
    a = doc("a", "2026-12-01T00:00:00Z")
    b = doc("b", "2026-12-01T00:00:00Z")
    for item in (old, b, a):
        store.index_doc(item)
    assert store.list_recent(2) == [a, b]
    assert store.list_recent() == [a, b, old]
    assert store.list_recent(0) == []
    assert store.list_recent(-1) == []
    if isinstance(store, SupabaseMemoryStore):
        assert ("order", "created_at", {"desc": True, "nullsfirst": False}) in store.client.calls
        assert ("order", "doc_id", {}) in store.client.calls


def test_public_recent_respects_feature_flag(monkeypatch):
    monkeypatch.setattr(memory, "settings", SimpleNamespace(memory_enabled=False))
    monkeypatch.setattr(memory, "get_store", lambda: pytest.fail("disabled memory opened store"))
    assert memory.list_recent() == []
    monkeypatch.setattr(memory, "settings", SimpleNamespace(memory_enabled=True))
    item = doc("a", "2026-12-01T00:00:00Z")
    monkeypatch.setattr(memory, "get_store", lambda: SimpleNamespace(list_recent=lambda limit: [item][:limit]))
    assert memory.list_recent(1) == [item]
    assert memory.list_recent(0) == []

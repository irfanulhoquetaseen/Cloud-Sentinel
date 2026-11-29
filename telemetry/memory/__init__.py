"""C1 incident memory. Connections and credentials belong to the shared store."""
from dataclasses import asdict, dataclass
from functools import lru_cache

import numpy as np
from shared import store as shared_store
from .embed import Embedder, tokens


@dataclass
class MemoryDoc:
    doc_id: str
    kind: str
    agent_id: str | None
    pattern: str | None
    text: str
    fix: str | None
    outcome: str | None
    created_at: str


@dataclass
class MemoryMatch:
    doc: MemoryDoc
    score: float
    vector_score: float
    keyword_score: float


def _match(row: dict, vector: float, keyword: float) -> MemoryMatch:
    doc = MemoryDoc(**{name: row[name] for name in MemoryDoc.__dataclass_fields__})
    return MemoryMatch(doc, (max(0., vector) + keyword) / 2, vector, keyword)


class SqliteMemoryStore:
    def __init__(self, store: shared_store.LocalStore, embedder: Embedder):
        self.embedder = embedder
        self.db, self.lock = store._conn, store._lock
        with self.lock, self.db:
            self.db.execute("""CREATE TABLE IF NOT EXISTS memory_docs (
                doc_id TEXT PRIMARY KEY, kind TEXT, agent_id TEXT, pattern TEXT, text TEXT,
                fix TEXT, outcome TEXT, created_at TEXT, embed_provider TEXT,
                embed_model TEXT, dim INTEGER, embedding BLOB)""")
            self.db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(doc_id UNINDEXED, text)")

    def index_doc(self, doc: MemoryDoc) -> None:
        vec = self.embedder.vector(doc.text)
        with self.lock, self.db:
            row = {**asdict(doc), "embed_provider": self.embedder.provider,
                   "embed_model": self.embedder.model, "dim": len(vec), "embedding": vec.tobytes()}
            columns = ", ".join(row)
            placeholders = ", ".join("?" for _ in row)
            self.db.execute(f"INSERT OR REPLACE INTO memory_docs ({columns}) VALUES ({placeholders})",
                            tuple(row.values()))
            self.db.execute("DELETE FROM memory_fts WHERE doc_id=?", (doc.doc_id,))
            self.db.execute("INSERT INTO memory_fts(doc_id,text) VALUES (?,?)", (doc.doc_id, doc.text))

    def search_similar(self, query: str, k: int = 3, *, pattern: str | None = None,
                       exclude_doc_ids: set[str] | None = None) -> list[MemoryMatch]:
        terms = tokens(query)
        if k <= 0 or not terms:
            return []
        vector = self.embedder.vector(query)
        expression = " OR ".join(f'"{word}"' for word in set(terms))
        matches = []
        with self.lock:
            rows = self.db.execute("""SELECT d.*, f.doc_id IS NOT NULL AS keyword_hit
                FROM memory_docs d LEFT JOIN
                (SELECT doc_id FROM memory_fts WHERE memory_fts MATCH ?) f ON f.doc_id=d.doc_id
                WHERE embed_provider=? AND embed_model=? AND (? IS NULL OR pattern=?)""",
                (expression, self.embedder.provider, self.embedder.model, pattern, pattern))
            for row in rows:
                if exclude_doc_ids and row["doc_id"] in exclude_doc_ids:
                    continue
                stored = np.frombuffer(row["embedding"], dtype="<f4")
                if len(vector) != row["dim"] or len(stored) != len(vector):
                    raise ValueError("Embedding dimension mismatch")
                similarity = float(np.clip(stored @ vector, -1., 1.))
                matches.append(_match(row, similarity, float(row["keyword_hit"])))
        return sorted(matches, key=lambda m: (-m.score, m.doc.doc_id))[:k]


class SupabaseMemoryStore:
    def __init__(self, client, embedder: Embedder):
        self.client, self.embedder = client, embedder

    def index_doc(self, doc: MemoryDoc) -> None:
        vector = self.embedder.vector(doc.text)
        row = {**asdict(doc), "embed_provider": self.embedder.provider, "embed_model": self.embedder.model,
               "dim": len(vector), "embedding": vector.tolist()}
        self.client.table("memory_docs").upsert(row, on_conflict="doc_id").execute()

    def search_similar(self, query: str, k: int = 3, *, pattern: str | None = None,
                       exclude_doc_ids: set[str] | None = None) -> list[MemoryMatch]:
        terms = tokens(query)
        if k <= 0 or not terms:
            return []
        vector = self.embedder.vector(query)
        rows = self.client.rpc("search_memory_docs", {
            "q_vec": vector.tolist(), "q_terms": sorted(set(terms)), "q_k": k,
            "q_pattern": pattern, "q_exclude": sorted(exclude_doc_ids or ()),
            "q_provider": self.embedder.provider, "q_model": self.embedder.model,
        }).execute().data
        return [_match(row, row["vector_score"], row["keyword_score"]) for row in rows]


@lru_cache(maxsize=1)
def _adapter(store, embedder: Embedder) -> SqliteMemoryStore | SupabaseMemoryStore:
    if isinstance(store, shared_store.LocalStore):
        return SqliteMemoryStore(store, embedder)
    return SupabaseMemoryStore(store._db, embedder)


def get_store() -> SqliteMemoryStore | SupabaseMemoryStore:
    return _adapter(shared_store.get_store(), Embedder.configured())


def index_doc(doc: MemoryDoc) -> None:
    get_store().index_doc(doc)


def search_similar(query: str, k: int = 3, *, pattern: str | None = None,
                   exclude_doc_ids: set[str] | None = None) -> list[MemoryMatch]:
    return get_store().search_similar(query, k, pattern=pattern, exclude_doc_ids=exclude_doc_ids)

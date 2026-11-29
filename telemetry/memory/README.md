# Incident memory

Call `telemetry.memory.index_doc(doc)` to upsert a C1 document. Call
`search_similar(query, k=3, pattern=None, exclude_doc_ids=None)` for ranked
matches. Both functions reuse the application's shared store. Indexing and
retrieval run only when called. Re-index a document with the same ID to replace
its content and keyword entry.

The default embedder hashes words and adjacent word pairs to 384 float32
dimensions. Search selects the current provider and model and rejects eligible
rows with a different dimension. For FJ-1, the score is the mean of positive
cosine similarity and a binary keyword match. SQLite uses FTS5 and Supabase
uses Postgres full-text search. Equal scores sort by document ID.

## Offline verification

From the repository root with the project dependencies installed, run:

```sh
python -m pytest -q -s telemetry/tests/test_memory_search.py::test_offline_orders_demo
```

This seeds two synthetic incidents in a temporary SQLite database, calls the
public search function and prints the top result. The expected ID is
`incident:42` with pattern `infinite_loop`.

## Providers and staging

The factory reads `embed_provider` and `embed_model` from shared settings when
present and otherwise uses hash. The shared contract owners need to expose
`CS_EMBED_PROVIDER`, `CS_EMBED_MODEL`, `CS_MEMORY_ENABLED` and `CS_MEMORY_K`
for deployment configuration. An explicit `Embedder("ollama", "nomic-embed-text")`
or `Embedder("gemini", "gemini-embedding-001")` can also be injected into either
backend. Ollama needs the selected model installed locally. Gemini uses the
existing Gemini API key. See the [Gemini embeddings API](https://ai.google.dev/api/embeddings).

For staging, enable pgvector, apply `telemetry/db/migrations/0004_memory_docs.sql`
and configure the existing server-side Supabase store. The migration enables
row-level security and restricts the search RPC to the service role. Run the
same index/search calls on staging to verify the migration, extension search
path and service-role permissions. The offline fake-client tests exercise the
RPC contract. They do not execute PostgreSQL.

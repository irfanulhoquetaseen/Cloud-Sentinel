# Incident memory retrieval measurements

Measured on the local Windows development machine with Python 3.12 on
November 30, 2026. The benchmark uses an in-memory SQLite database, 384-dimensional
hash embeddings and synthetic orders incidents. It warms up one query, then
records 30 repetitions. Indexing time is excluded. The command prints CSV.

```powershell
python -m telemetry.memory.benchmark --counts 5000 10000 --repeats 30
```

| Documents | Median milliseconds | p95 milliseconds |
|---|---|---|
| 5,000 | 40.036 | 48.116 |
| 10,000 | 85.979 | 106.345 |

The 10,000-document run meets the 150 ms p95 target on this machine. Taseen's
machine and hosted Supabase need their own measurements. This corpus repeats
one incident family and one query; retrieval accuracy requires the FJ-2
leave-one-out evaluation on labelled incidents.

SQLite uses an IN subquery for keyword membership in one consistent database
snapshot. This avoids the previous FTS join becoming expensive as the corpus grows. It releases the
store lock before matrix scoring and creates result objects only for the selected
top-k documents. The regression suite verifies lock availability from another
thread during matrix construction.

```powershell
python -m pytest -q telemetry/tests/test_memory_search.py telemetry/tests/test_memory_embed.py
```

Follow-up work includes ranked keyword retrieval, stopword filtering, RRF,
contextual chunks, labelled retrieval evaluation and staging SQL/index verification.

## FJ-2 retrieval evaluation

Run `python -m telemetry.memory.eval_retrieval` from the repository root.
On December 1, 2026, the local Windows Python 3.12 run used 70 incidents and
the deterministic `hash-ngram-v2` embedder. Each query excludes the held-out
incident, with results deduplicated by incident. Queries use observed findings,
prompts and tool names/statuses. Family labels are used for scoring and included
in indexed context headers for the contextual variant. MRR is computed over
retrieved candidate incidents, while hit@3 checks the first three.

| Method | hit@1 | hit@3 | MRR |
|---|---:|---:|---:|
| vector | 0.5000 | 0.6857 | 0.6132 |
| keyword | 0.5286 | 0.7857 | 0.6557 |
| hybrid | 0.5000 | 0.7571 | 0.6349 |
| hybrid+context | 0.4857 | 0.7429 | 0.6250 |

These results measure the local SQLite implementation and this dataset. The
hybrid variants did not improve over keyword-only on these metrics. Supabase
staging validation of migration 0005 and retrieval remains pending.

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

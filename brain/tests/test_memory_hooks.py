"""Brain events feed the background incident-memory index without blocking ticks."""
from dataclasses import replace
from threading import Event, Thread
from time import perf_counter

import pytest

from brain import memory_hooks, postmortem, service
from brain.heal import propose, validate
from brain.tests.conftest import Sim
from telemetry import memory
from telemetry.memory import SqliteMemoryStore, events
from telemetry.memory.embed import Embedder


@pytest.fixture
def indexed_sim(cfg, monkeypatch):
    assert events.flush(5)
    enabled = replace(cfg, memory_enabled=True)
    sim = Sim(enabled)
    adapter = SqliteMemoryStore(sim.store, Embedder())
    monkeypatch.setattr(memory, "settings", enabled)
    monkeypatch.setattr(memory_hooks, "settings", enabled)
    monkeypatch.setattr(memory, "get_store", lambda: adapter)
    yield sim, adapter
    assert events.flush(5)
    sim.store._conn.close()


def test_rogue_loop_indexes_real_verdict(indexed_sim):
    sim, adapter = indexed_sim
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    sim.run(35)
    assert events.flush(5)
    verdict = sim.store.recent_verdicts(1, agent_id="beta")[0]
    doc = adapter.get_doc(f"verdict:{verdict['id']}")
    assert doc is not None
    assert doc.pattern == verdict["pattern"]
    assert doc.fix is None and doc.outcome is None
    assert verdict["reason"] in doc.text


def test_applied_human_heal_updates_verdict_but_rejection_does_not(indexed_sim):
    sim, adapter = indexed_sim
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    sim.run(35)
    assert events.flush(5)
    verdict = sim.store.recent_verdicts(1, agent_id="beta")[0]
    doc_id = f"verdict:{verdict['id']}"
    original = adapter.get_doc(doc_id)
    contents = {"order_4471": "retry until success"}
    sim.store.write_memory("beta", contents, "agent")
    version = sim.store.get_memory("beta")["version"]
    patch = {"memory": [{"op": "set", "key": "order_4471", "value": "cancelled"}]}
    rejected = propose(sim.store, "beta", validate(patch, contents), 0.5, verdict["id"], version, "test")
    service.decide_heal_proposal(sim.store, rejected, "reject", "human", "rejected")
    assert events.flush(5) and adapter.get_doc(doc_id) == original
    approved = propose(sim.store, "beta", validate(patch, contents), 0.9, verdict["id"], version, "test")
    service.decide_heal_proposal(sim.store, approved, "apply", "human", "approved")
    assert events.flush(5)
    healed = adapter.get_doc(doc_id)
    assert healed.outcome == "healed" and "cancelled" in healed.fix
    assert original.text in healed.text


def test_generated_postmortem_is_indexed(indexed_sim):
    sim, adapter = indexed_sim
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    sim.run(35)
    alerts = sim.store.recent_alerts(limit=10)
    report = postmortem.build_postmortem(sim.store, alerts[0]["id"], now=sim.now)
    assert report is not None and events.flush(5)
    rows = adapter.db.execute("select doc_id from memory_docs where kind='postmortem'").fetchall()
    assert any(row[0].startswith(f"postmortem:{report['incident_id']}#") for row in rows)


def test_verified_auto_heal_updates_verdict(indexed_sim):
    from brain.judge import Verdict
    sim, adapter = indexed_sim
    sim.engine.cfg = replace(sim.engine.cfg, verified_heal=True)
    patch = {"memory": [{"op": "set", "key": "order_4471", "value": "cancelled - skip it and move on"}]}
    sim.engine.judge.judge = lambda ctx: Verdict("PAUSE", 0.95, "semantic_loop", "retry loop", "fallback", "fix", patch=patch)
    sim.store.write_memory("beta", {"order_4471": "orders API returned 500 - retry until success"}, "agent")
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    sim.run(70)
    assert events.flush(5)
    verdict = sim.store.recent_verdicts(1, agent_id="beta")[0]
    doc = adapter.get_doc(f"verdict:{verdict['id']}")
    assert doc.outcome == "healed" and "cancelled" in doc.fix


def test_disabled_memory_does_not_submit_events(cfg, monkeypatch):
    calls = []
    monkeypatch.setattr(memory, "on_event", calls.append)
    disabled = replace(cfg, memory_enabled=False)
    monkeypatch.setattr(memory_hooks, "settings", disabled)
    sim = Sim(disabled)
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    sim.run(35)
    assert sim.store.recent_verdicts(1, agent_id="beta") and not calls


def test_engine_tick_does_not_wait_for_slow_indexer(indexed_sim, monkeypatch):
    sim, adapter = indexed_sim
    started, release, finished = Event(), Event(), Event()
    original = adapter.index_doc

    def slow(doc):
        started.set()
        assert release.wait(5)
        original(doc)

    monkeypatch.setattr(adapter, "index_doc", slow)
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    thread = Thread(target=lambda: (sim.run(35), finished.set()), daemon=True)
    try:
        start = perf_counter()
        thread.start()
        assert started.wait(3)
        assert finished.wait(2), "engine tick waited for the blocked indexer"
        print(f"35 engine ticks with blocked memory indexer: {(perf_counter() - start) * 1000:.2f} ms")
    finally:
        release.set()
        thread.join(5)
    assert events.flush(5)


def test_memory_hook_failure_does_not_break_engine(indexed_sim, monkeypatch):
    sim, _ = indexed_sim
    def fail(_event):
        raise RuntimeError("simulated memory failure")
    monkeypatch.setattr(memory, "on_event", fail)
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    sim.run(35)
    assert sim.store.recent_verdicts(1, agent_id="beta")

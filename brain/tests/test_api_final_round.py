"""TM-4: the final-round API endpoints (CONTRACTS §12 C2). No network."""
import json
import time
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from brain.api import create_app
from shared.contracts import AlertRow, JUDGE_PROVIDERS
from shared.mocks import mock_api
from telemetry.memory import MemoryDoc, MemoryMatch

SECRETS = {"anthropic_api_key": "FAKEKEY-claude", "gemini_api_key": "FAKEKEY-gemini",
           "openai_compat_api_key": "FAKEKEY-compat", "openai_compat_base_url": "https://llm.test/v1/secret-path",
           "openai_compat_model": "some-model", "ollama_url": "http://ollama.test:1234"}


def match(doc_id, score=0.9, pattern="semantic_loop"):
    doc = MemoryDoc(doc_id, "incident", "beta", pattern, "symptoms", "cancel the order", "healed",
                    "2026-12-01T00:00:00Z")
    return MemoryMatch(doc, score, 0.5, 0.5)


@pytest.fixture
def memory(monkeypatch):
    """Replace the incident memory search; returns the calls and lets a test set the matches."""
    import telemetry.memory

    state = {"calls": [], "matches": [match("postmortem:77"), match("demo:shopbd:a", 0.8),
                                      match("demo:shopbd:b", 0.7), match("demo:shopbd:c", 0.6)]}

    def search(query, k, *, pattern=None, exclude_doc_ids=None):
        state["calls"].append({"query": query, "k": k, "pattern": pattern, "exclude": set(exclude_doc_ids or ())})
        return [m for m in state["matches"] if m.doc.doc_id not in (exclude_doc_ids or ())][:k]

    monkeypatch.setattr(telemetry.memory, "search_similar", search)
    return state


def client(sim, cfg, judge="fallback", **changes):
    return TestClient(create_app(sim.store, sim.policy, replace(cfg, **changes), "fake", judge))


@pytest.fixture
def looping(sim):
    """beta is looping; the brain has raised alerts and judged it. The API reads the last minute
    by the wall clock, like the real brain, so the virtual clock starts just before now."""
    sim.now = time.time() - 30
    sim.fleet.go_rogue("beta", "paraphrase_loop", sim.now)
    sim.run(30)
    return sim


def incident_of(sim, agent="beta") -> int:
    return int(next(a for a in reversed(sim.store.recent_alerts(100)) if a["agent_id"] == agent)["id"])


# ── similar incidents of an agent ───────────────────────────────────────────
def test_similar_incidents_for_an_agent_use_the_judges_search(looping, cfg, memory):
    body = client(looping, cfg, memory_enabled=True).get("/v1/agents/beta/similar-incidents").json()
    assert set(body) == {"agent_id", "enabled", "k", "items"}
    assert (body["agent_id"], body["enabled"], body["k"], len(body["items"])) == ("beta", True, 3, 3)
    assert body["items"][0]["postmortem_url"] == "/v1/incidents/77/postmortem"
    assert body["items"][1]["postmortem_url"] is None
    call = memory["calls"][0]
    assert call["pattern"] in ("infinite_loop", "semantic_loop") and "4471" in call["query"]


def test_a_stopped_agent_with_no_new_spans_uses_its_latest_alert(sim, cfg, memory):
    sim.run(3)
    sim.store.insert_alert(AlertRow("gamma", "critical", "token_rate_hard", "80,816 tokens/min"))
    row = next(a for a in sim.store.list_agents() if a["agent_id"] == "gamma")
    sim.store._exec("delete from spans where agent_id=?", ("gamma",))
    sim.store._exec("update agents set state='killed' where agent_id=?", (row["agent_id"],))
    client(sim, cfg, memory_enabled=True).get("/v1/agents/gamma/similar-incidents")
    assert memory["calls"][0]["pattern"] == "token_spike" and "80,816 tokens/min" in memory["calls"][0]["query"]


@pytest.mark.parametrize("asked, used", [(0, 1), (-3, 1), (1, 1), (10, 10), (500, 10)])
def test_k_is_limited_to_1_to_10(looping, cfg, memory, asked, used):
    c = client(looping, cfg, memory_enabled=True)
    for path in ("/v1/agents/beta/similar-incidents", f"/v1/incidents/{incident_of(looping)}/similar"):
        body = c.get(f"{path}?k={asked}").json()
        assert body["k"] == used and len(body["items"]) <= used, path


def test_k_that_is_not_a_number_is_a_400(looping, cfg, memory):
    assert client(looping, cfg).get("/v1/agents/beta/similar-incidents?k=abc").status_code == 400


def test_memory_off_gives_empty_items_and_never_searches(looping, cfg, memory):
    c = client(looping, cfg, memory_enabled=False)
    for path in ("/v1/agents/beta/similar-incidents", f"/v1/incidents/{incident_of(looping)}/similar"):
        body = c.get(path).json()
        assert body["enabled"] is False and body["items"] == [], path
    assert memory["calls"] == []


def test_no_match_and_a_failing_search_give_empty_items(looping, cfg, memory, monkeypatch):
    memory["matches"] = []
    c = client(looping, cfg, memory_enabled=True)
    assert c.get("/v1/agents/beta/similar-incidents").json()["items"] == []
    import telemetry.memory

    monkeypatch.setattr(telemetry.memory, "search_similar", lambda *a, **k: 1 / 0)
    response = c.get("/v1/agents/beta/similar-incidents")
    assert response.status_code == 200 and response.json()["items"] == []


def test_an_unhealthy_agent_does_not_match_its_own_current_incident(looping, cfg, memory):
    alert = next(a for a in looping.store.recent_alerts(100) if a["agent_id"] == "beta")
    verdict = looping.store.recent_verdicts(limit=1, agent_id="beta")[0]
    own = [f"verdict:{verdict['id']}", f"incident:{alert['id']}", f"postmortem:{alert['id']}#1"]
    memory["matches"] = [match(i) for i in own] + [match("verdict:99999"), match("demo:shopbd:a")]
    body = client(looping, cfg, memory_enabled=True).get("/v1/agents/beta/similar-incidents?k=10").json()
    assert [i["doc"]["doc_id"] for i in body["items"]] == ["verdict:99999", "demo:shopbd:a"]


def test_a_healthy_agent_excludes_nothing(sim, cfg, memory):
    sim.now = time.time() - 5
    sim.run(3)
    client(sim, cfg, memory_enabled=True).get("/v1/agents/alpha/similar-incidents")
    assert memory["calls"][-1]["exclude"] == set()


# ── similar incidents of an incident ────────────────────────────────────────
def test_an_incident_never_matches_itself(looping, cfg, memory):
    incident = incident_of(looping)
    c = client(looping, cfg, memory_enabled=True)
    verdict_ref = next(e["ref"] for e in c.get(f"/v1/incidents/{incident}/postmortem").json()["timeline"]
                       if e["kind"] == "verdict")
    own = [f"postmortem:{incident}", f"postmortem:{incident}#0", f"postmortem:{incident}#7",
           f"incident:{incident}", f"verdict:{verdict_ref}"]
    memory["matches"] = [match(i) for i in own] + [match("demo:shopbd:a")]
    body = c.get(f"/v1/incidents/{incident}/similar?k=10").json()
    assert set(body) == {"incident_id", "enabled", "k", "items"} and body["incident_id"] == incident
    assert [i["doc"]["doc_id"] for i in body["items"]] == ["demo:shopbd:a"]
    assert set(own) <= memory["calls"][-1]["exclude"]
    assert "4471" in memory["calls"][-1]["query"]   # the prompts of the evidence spans


def test_an_unfiltered_store_answer_is_still_filtered(looping, cfg, monkeypatch):
    """Even a search that ignores the exclusions cannot put the incident in its own list."""
    import telemetry.memory

    incident = incident_of(looping)
    monkeypatch.setattr(telemetry.memory, "search_similar",
                        lambda *a, **k: [match(f"incident:{incident}"), match("demo:shopbd:a")])
    body = client(looping, cfg, memory_enabled=True).get(f"/v1/incidents/{incident}/similar").json()
    assert [i["doc"]["doc_id"] for i in body["items"]] == ["demo:shopbd:a"]


def test_unknown_ids_are_404(looping, cfg, memory):
    c = client(looping, cfg, memory_enabled=True)
    assert c.get("/v1/agents/nobody/similar-incidents").status_code == 404
    assert c.get("/v1/incidents/999999/similar").status_code == 404


# ── judge providers ─────────────────────────────────────────────────────────
def test_judge_providers_say_what_is_configured(sim, cfg):
    body = client(sim, cfg).get("/v1/judge/providers").json()
    assert [p["name"] for p in body["providers"]] == list(JUDGE_PROVIDERS) and body["active"] == "fallback"
    configured = {p["name"]: p["configured"] for p in body["providers"]}
    assert configured["fallback"] and not configured["claude"] and not configured["gemini"]


def test_judge_providers_never_show_a_key_or_url(sim, cfg):
    response = client(sim, cfg, judge="openai_compat", **SECRETS).get("/v1/judge/providers")
    text = response.text
    assert "FAKEKEY" not in text and "secret-path" not in text and "ollama.test" not in text
    body = response.json()
    assert all(p["configured"] for p in body["providers"])
    assert [p["name"] for p in body["providers"] if p["active"]] == ["openai_compat"] == [body["active"]]
    assert next(p for p in body["providers"] if p["name"] == "openai_compat")["model"] == "some-model"


def test_openai_compat_needs_all_three_settings(sim, cfg):
    body = client(sim, cfg, **{**SECRETS, "openai_compat_model": ""}).get("/v1/judge/providers").json()
    assert not next(p for p in body["providers"] if p["name"] == "openai_compat")["configured"]


# ── auth and mock parity ────────────────────────────────────────────────────
PATHS = ["/v1/agents/beta/similar-incidents", "/v1/incidents/1/similar", "/v1/judge/providers"]


@pytest.mark.parametrize("path", PATHS)
def test_the_token_is_required(looping, cfg, memory, path):
    c = client(looping, cfg, api_token="right-token")
    assert c.get(path).status_code == 401
    assert c.get(path, headers={"X-CS-Token": "wrong"}).status_code == 401
    assert c.get(path, headers={"X-CS-Token": "right-token"}).status_code in (200, 404)


def test_the_real_and_mock_answers_have_the_same_shapes(looping, cfg, memory):
    mock_api.seed()
    real, mock = client(looping, cfg, memory_enabled=True), TestClient(mock_api.app)
    incident = incident_of(looping)
    for real_path, mock_path in [("/v1/agents/beta/similar-incidents", "/v1/agents/beta/similar-incidents"),
                                 (f"/v1/incidents/{incident}/similar", "/v1/incidents/1/similar"),
                                 ("/v1/judge/providers", "/v1/judge/providers")]:
        r, m = real.get(real_path).json(), mock.get(mock_path).json()
        assert set(r) == set(m), real_path
        for key in ("items", "providers"):
            if r.get(key):
                assert set(r[key][0]) == set(m[key][0]), (real_path, key)
        if r.get("items"):
            assert set(r["items"][0]["doc"]) == set(m["items"][0]["doc"])
    json.dumps(r)

import httpx
import numpy as np
import pytest

from telemetry.memory.embed import Embedder


@pytest.mark.parametrize("provider,model,result", [
    ("ollama", "nomic-embed-text", {"embedding": [3, 4]}),
    ("gemini", "gemini-embedding-001", {"embedding": {"values": [3, 4]}}),
])
def test_provider_request(monkeypatch, provider, model, result):
    def post(url, *, json, timeout, **kwargs):
        assert timeout > 0
        if provider == "ollama":
            assert url.endswith("/api/embeddings")
            assert json == {"model": model, "prompt": "orders"}
        else:
            assert url.endswith(f"/{model}:embedContent")
            assert json["content"]["parts"] == [{"text": "orders"}]
            assert json["outputDimensionality"] == 384
        return httpx.Response(200, json=result, request=httpx.Request("POST", url))
    monkeypatch.setattr(httpx, "post", post)
    assert np.allclose(Embedder(provider, model).vector("orders"), [0.6, 0.8])


def test_hash_stable():
    assert Embedder().vector("Orders API").tobytes() == Embedder().vector("orders api").tobytes()

import pytest

from trovell.adapters import OpenAICompatibleEmbedder
from trovell.embedder_config import build_embedder
from trovell.local_embedder import FastEmbedEmbedder


@pytest.fixture(autouse=True)
def clean_embedding_env(monkeypatch):
    for name in ("EMBED_MODEL", "EMBED_DIM", "EMBED_PROVIDER"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("EMBED_PROVIDER", "fastembed")


@pytest.mark.parametrize("provider", ["fastembed", " FASTEMBED ", "local", "in-process", "inprocess"])
def test_fastembed_defaults(monkeypatch, provider):
    monkeypatch.setenv("EMBED_PROVIDER", provider)
    embedder = build_embedder()
    assert isinstance(embedder, FastEmbedEmbedder)
    assert embedder.model_name == "BAAI/bge-small-en-v1.5"
    assert embedder.dimension == 384


@pytest.mark.parametrize("empty", ["", "   "])
def test_empty_values_use_fastembed_defaults(monkeypatch, empty):
    monkeypatch.setenv("EMBED_MODEL", empty)
    monkeypatch.setenv("EMBED_DIM", empty)
    embedder = build_embedder()
    assert (embedder.model_name, embedder.dimension) == ("BAAI/bge-small-en-v1.5", 384)


@pytest.mark.parametrize(
    "model,dim,expected_model,expected_dim",
    [
        ("BAAI/bge-large-en-v1.5", None, "BAAI/bge-large-en-v1.5", 1024),
        ("BAAI/bge-base-en-v1.5", None, "BAAI/bge-base-en-v1.5", 768),
        (None, "768", "BAAI/bge-small-en-v1.5", 768),
        ("custom-model", "512", "custom-model", 512),
        ("bge-large", "1024", "bge-large", 1024),
    ],
)
def test_explicit_fastembed_settings_win(monkeypatch, model, dim, expected_model, expected_dim):
    if model is not None:
        monkeypatch.setenv("EMBED_MODEL", model)
    if dim is not None:
        monkeypatch.setenv("EMBED_DIM", dim)
    embedder = build_embedder()
    assert (embedder.model_name, embedder.dimension) == (expected_model, expected_dim)


def test_http_defaults_are_unchanged(monkeypatch):
    monkeypatch.setenv("EMBED_PROVIDER", "http")
    embedder = build_embedder(base_url="http://localhost:11434")
    assert isinstance(embedder, OpenAICompatibleEmbedder)
    assert embedder.dimension == 1024

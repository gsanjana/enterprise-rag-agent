"""Smoke tests — no DB required."""
from src.embeddings import embed


def test_embed_returns_384_dims():
    result = embed("hello world")
    assert len(result) == 384
    assert all(isinstance(v, float) for v in result)


def test_embed_is_normalized():
    result = embed("test normalization")
    magnitude = sum(v**2 for v in result) ** 0.5
    assert abs(magnitude - 1.0) < 1e-5

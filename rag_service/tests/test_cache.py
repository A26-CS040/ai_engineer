import json
import sys
from types import SimpleNamespace

import numpy as np
import pytest

from rag_service import app as module


class Index:
    def __init__(self, dimension):
        self.d = dimension
        self.ntotal = 0

    def add(self, vectors):
        self.ntotal = len(vectors)


def test_cache_invalidates_when_model_changes(tmp_path, monkeypatch):
    saved = {}
    faiss = SimpleNamespace(
        IndexFlatL2=Index,
        read_index=lambda path: saved[path],
        write_index=lambda index, path: saved.update({path: index}),
    )
    monkeypatch.setitem(sys.modules, 'faiss', faiss)
    monkeypatch.setattr(module, 'CACHE_DIR', tmp_path)
    monkeypatch.setattr(module, 'EMBEDDING_MODEL', 'model-one')
    calls = []

    def embed_content(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(embeddings=[SimpleNamespace(values=[1., 2.]) for _ in kwargs['contents']])

    service = module.RagService()
    service.client = SimpleNamespace(models=SimpleNamespace(embed_content=embed_content))
    service.chunks = ['first', 'second']
    service.load_index()
    service.load_index()
    assert len(calls) == 1
    monkeypatch.setattr(module, 'EMBEDDING_MODEL', 'model-two')
    service.load_index()
    assert len(calls) == 2
    service.chunks[0] = 'changed'
    service.load_index()
    assert len(calls) == 3


def test_missing_shared_secret_fails_closed(monkeypatch):
    from fastapi.testclient import TestClient
    monkeypatch.delenv('RAG_API_KEY', raising=False)
    response = TestClient(module.create_app()).post('/chat', headers={'X-API-Key': 'anything'}, json={'question': 'tes'})
    assert response.status_code == 401

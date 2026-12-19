from types import SimpleNamespace

from rag_service import app as module


class Index:
    d = 2

    def search(self, vector, count):
        return None, [[0]]


def test_answer_uses_configured_generation_model(monkeypatch):
    monkeypatch.setattr(module, 'GENERATION_MODEL', 'gemini-3.5-flash-lite')
    calls = {}

    def embed_content(**kwargs):
        return SimpleNamespace(embeddings=[SimpleNamespace(values=[1.0, 2.0])])

    def generate_content(**kwargs):
        calls.update(kwargs)
        return SimpleNamespace(text='Jawaban berbasis data.')

    service = module.RagService()
    service.ready = True
    service.chunks = ['chunk data']
    service.index = Index()
    service.client = SimpleNamespace(
        models=SimpleNamespace(
            embed_content=embed_content,
            generate_content=generate_content,
        )
    )

    answer, sources = service.answer('Pertanyaan')

    assert answer == 'Jawaban berbasis data.'
    assert sources == ['chunk data']
    assert calls['model'] == 'gemini-3.5-flash-lite'

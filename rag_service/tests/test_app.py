from fastapi.testclient import TestClient

from rag_service.app import OUT_OF_CONTEXT_FALLBACK, create_app


class FakeService:
    ready = True
    gemini_ready = True
    total_chunks = 59

    def answer(self, question):
        if question == 'fail':
            raise RuntimeError('Gemini timeout')
        return 'Jawaban berbasis data.', ['chunk satu']


def client():
    return TestClient(create_app(FakeService(), api_key='shared-secret'))


def test_health_is_public():
    response = client().get('/')

    assert response.status_code == 200
    assert response.json() == {
        'status': 'ok',
        'service': 'GoldTrack RAG Assistant',
        'totalChunks': 59,
        'indexSiap': True,
        'geminiSiap': True,
    }


def test_chat_requires_shared_secret():
    response = client().post('/chat', json={'question': 'Data cincin?'})

    assert response.status_code == 401


def test_chat_returns_answer_and_sources_for_valid_key():
    response = client().post(
        '/chat', headers={'X-API-Key': 'shared-secret'}, json={'question': 'Data cincin?'}
    )

    assert response.status_code == 200
    assert response.json() == {'answer': 'Jawaban berbasis data.', 'sources': ['chunk satu']}


def test_chat_rejects_blank_question():
    response = client().post(
        '/chat', headers={'X-API-Key': 'shared-secret'}, json={'question': '   '}
    )

    assert response.status_code == 422


def test_chat_rejects_question_over_2000_characters():
    response = client().post(
        '/chat', headers={'X-API-Key': 'shared-secret'}, json={'question': 'x' * 2001}
    )

    assert response.status_code == 422


def test_chat_returns_safe_fallback_for_gemini_failure(caplog):
    response = client().post(
        '/chat', headers={'X-API-Key': 'shared-secret'}, json={'question': 'fail'}
    )

    assert response.status_code == 200
    assert response.json() == {'answer': OUT_OF_CONTEXT_FALLBACK, 'sources': []}
    assert 'RAG chat failed: RuntimeError: Gemini timeout' in caplog.text

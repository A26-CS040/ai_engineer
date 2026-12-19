import os
from pathlib import Path

from rag_service import app as module


def test_env_file_is_in_service_directory():
    assert module.ENV_FILE == Path(module.__file__).resolve().with_name('.env')


def test_env_file_loads_without_overriding_process_environment(tmp_path, monkeypatch):
    env_file = tmp_path / '.env'
    env_file.write_text('GEMINI_API_KEY=file-key\nRAG_API_KEY=rag-key\n', encoding='utf-8')
    monkeypatch.setenv('GEMINI_API_KEY', 'process-key')
    monkeypatch.delenv('RAG_API_KEY', raising=False)

    module.load_environment(env_file)

    assert os.environ['GEMINI_API_KEY'] == 'process-key'
    assert os.environ['RAG_API_KEY'] == 'rag-key'

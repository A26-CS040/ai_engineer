import os
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ['AI_API_KEY'] = 'kunci-pengujian-minimal-16-karakter'

from fastapi.testclient import TestClient
import config
import gemini_client
from app import app
from schemas_ringkasan import RingkasanHarianRequest

PAYLOAD = {
    'tanggalLaporan': '2026-12-05',
    'rekapKas': {'totalPemasukan': 1234567, 'totalPengeluaran': 1000, 'saldoAkhir': -123456},
    'rekapPenjualan': {'totalBerat': 12.34, 'totalPendapatan': 1234567, 'jumlahTransaksi': 3, 'kategoriTerlaris': 'cincin, gelang'},
    'prediksi': {'horizonHari': 3, 'totalPrediksiBerat': 4.56, 'rentangTotalBerat': {'min': 2.34, 'max': 6.78}, 'totalEstimasiOmzet': 1234567},
    'catatanAnomali': 'cek nota, lalu konfirmasi',
}
HEADERS = {'X-API-Key': os.environ['AI_API_KEY']}


def test_prompt_and_fallback_formatting():
    req = RingkasanHarianRequest(**PAYLOAD)
    prompt = gemini_client._susun_prompt(req)
    assert 'Rp1.234.567' in prompt
    assert '4.56 gram (rentang 2.34 - 6.78 gram), estimasi omzet' in prompt
    assert 'cek nota, lalu konfirmasi' in prompt
    assert 'cincin, gelang' in prompt
    fallback = gemini_client._ringkasan_fallback(req)
    assert 'Pada 2026-12-05, toko' in fallback
    assert 'Rp123.456' in fallback


def test_endpoint_fallback_not_cached_then_success_cached(monkeypatch):
    monkeypatch.setattr(gemini_client.config, 'GEMINI_API_KEY', 'kunci-gemini-uji')
    gemini_client._cache.clear()
    calls = []
    def generate_content(**kwargs):
        calls.append(kwargs)
        if len(calls) == 1:
            raise TimeoutError('timeout')
        return SimpleNamespace(text=' Ringkasan AI. ')
    monkeypatch.setattr(gemini_client, '_get_client', lambda: SimpleNamespace(models=SimpleNamespace(generate_content=generate_content)))
    with TestClient(app) as client:
        first = client.post('/ringkasan/harian', headers=HEADERS, json=PAYLOAD).json()
        second = client.post('/ringkasan/harian', headers=HEADERS, json=PAYLOAD).json()
        third = client.post('/ringkasan/harian', headers=HEADERS, json=PAYLOAD).json()
    assert first['sumberRingkasan'] == 'fallback_template' and not first['dariCache']
    assert second['sumberRingkasan'] == 'gemini' and not second['dariCache']
    assert second['ringkasan'] == 'Ringkasan AI.'
    assert third['dariCache'] and third['ringkasan'] == second['ringkasan']
    assert len(calls) == 2


def test_endpoint_missing_gemini_key_has_safe_error(monkeypatch):
    monkeypatch.setattr(gemini_client.config, 'GEMINI_API_KEY', '')
    gemini_client._cache.clear()
    with TestClient(app) as client:
        data = client.post('/ringkasan/harian', headers=HEADERS, json=PAYLOAD).json()
    assert data['sumberRingkasan'] == 'fallback_template'
    assert data['modelDipakai'] is None
    assert 'GEMINI_API_KEY belum disiapkan' in data['pesanKesalahan']


def test_summary_auth_and_validation():
    with TestClient(app) as client:
        assert client.post('/ringkasan/harian', json=PAYLOAD).status_code == 401
        assert client.post('/ringkasan/harian', headers=HEADERS, json={}).status_code == 422


def test_client_timeout_is_bounded(monkeypatch):
    captured = {}
    def client(**kwargs):
        captured.update(kwargs)
        return object()
    monkeypatch.setattr(gemini_client, '_client', None)
    monkeypatch.setattr(gemini_client.genai, 'Client', client)
    gemini_client._get_client()
    options = captured['http_options']
    timeout = options['timeout'] if isinstance(options, dict) else options.timeout
    assert 0 < timeout < 12000

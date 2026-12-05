"""Pengujian otomatis endpoint Forecasting FastAPI, rentang error (± MAE), & transformasi 20 fitur."""
import os
import sys
from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SERVICE_DIR))

os.environ["AI_API_KEY"] = "kunci-pengujian-minimal-16-karakter"

from fastapi.testclient import TestClient  # noqa: E402
import forecasting_router  # noqa: E402
from app import app  # noqa: E402
from fitur_forecasting import FITUR_MODEL  # noqa: E402

HEADERS = {"X-API-Key": os.environ["AI_API_KEY"]}


def _sample_riwayat():
    return [
        {"tanggal": "2026-12-03", "totalBerat": 16.9, "totalPendapatan": 34200000, "jumlahTransaksi": 8, "hargaEmas": 2150000},
        {"tanggal": "2026-11-28", "totalBerat": 19.5, "totalPendapatan": 38500000, "jumlahTransaksi": 11, "hargaEmas": 2140000},
        {"tanggal": "2026-11-29", "totalBerat": 22.1, "totalPendapatan": 44200000, "jumlahTransaksi": 13, "hargaEmas": 2140000},
        {"tanggal": "2026-11-30", "totalBerat": 17.8, "totalPendapatan": 35600000, "jumlahTransaksi": 9, "hargaEmas": 2145000},
        {"tanggal": "2026-12-01", "totalBerat": 18.4, "totalPendapatan": 37100000, "jumlahTransaksi": 10, "hargaEmas": 2145000},
        {"tanggal": "2026-12-02", "totalBerat": 20.0, "totalPendapatan": 41000000, "jumlahTransaksi": 12, "hargaEmas": 2150000},
        {"tanggal": "2026-12-04", "totalBerat": 21.3, "totalPendapatan": 43800000, "jumlahTransaksi": 12, "hargaEmas": 2150000},
    ]


def test_kesehatan_model_siap():
    with TestClient(app) as client:
        res = client.get("/kesehatan")
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "ok"
        assert body["modelSiap"] is True
        assert body["versiModel"] == "rf-log1p-v1"
        assert body["geminiSiap"] is False


def test_prediksi_auth_ditolak():
    with TestClient(app) as client:
        res = client.post("/prediksi/berat", json={
            "tanggalTarget": "2026-12-05",
            "hargaEmasAcuan": 2150000,
            "riwayatHarian": _sample_riwayat(),
        })
        assert res.status_code == 401


def test_prediksi_satu_hari_dan_rentang_error():
    with TestClient(app) as client:
        res = client.post("/prediksi/berat", headers=HEADERS, json={
            "tanggalTarget": "2026-12-05",
            "horizonHari": 1,
            "hargaEmasAcuan": 2150000,
            "estimasiOngkosPerGram": 150000,
            "rasioBarangBaru": 0.3,
            "riwayatHarian": _sample_riwayat(),
        })
        assert res.status_code == 200
        data = res.json()
        assert data["sumberPrediksi"] == "ml_model"
        assert data["versiModel"] == "rf-log1p-v1"
        assert data["marginErrorGram"] == 2.88
        assert len(data["prediksi"]) == 1

        item = data["prediksi"][0]
        assert item["tanggal"] == "2026-12-05"
        assert item["prediksiBerat"] > 0
        assert item["rentangBerat"]["min"] == round(max(0.0, item["prediksiBerat"] - 2.88), 2)
        assert item["rentangBerat"]["max"] == round(item["prediksiBerat"] + 2.88, 2)
        assert item["rentangOmzet"]["min"] < item["estimasiOmzet"] < item["rentangOmzet"]["max"]

        expected_emas = round(item["prediksiBerat"] * 2150000)
        expected_ongkos = round(item["prediksiBerat"] * 0.3 * 150000)
        assert item["rincianOmzet"]["nilaiEmas"] == expected_emas
        assert item["rincianOmzet"]["estimasiOngkos"] == expected_ongkos
        assert item["estimasiOmzet"] == expected_emas + expected_ongkos


def test_prediksi_multi_hari_7_hari():
    with TestClient(app) as client:
        res = client.post("/prediksi/berat", headers=HEADERS, json={
            "tanggalTarget": "2026-12-05",
            "horizonHari": 7,
            "hargaEmasAcuan": 2150000,
            "riwayatHarian": _sample_riwayat(),
        })
        assert res.status_code == 200
        data = res.json()
        assert len(data["prediksi"]) == 7
        assert data["prediksi"][0]["tanggal"] == "2026-12-05"
        assert data["prediksi"][6]["tanggal"] == "2026-12-11"
        rh = data["ringkasanHorizon"]
        assert rh["totalPrediksiBerat"] > 0
        assert rh["rentangTotalBerat"]["min"] < rh["totalPrediksiBerat"] < rh["rentangTotalBerat"]["max"]
        assert rh["rentangTotalOmzet"]["min"] < rh["totalEstimasiOmzet"] < rh["rentangTotalOmzet"]["max"]
        assert len(FITUR_MODEL) == 20


def test_prediksi_input_kurang_7_hari_ditolak():
    with TestClient(app) as client:
        res = client.post("/prediksi/berat", headers=HEADERS, json={
            "tanggalTarget": "2026-12-05",
            "hargaEmasAcuan": 2150000,
            "riwayatHarian": _sample_riwayat()[:3],
        })
        assert res.status_code == 422


def test_fallback_naive_jika_model_kosong():
    with TestClient(app) as client:
        asli = forecasting_router._state["paket"]
        forecasting_router._state["paket"] = None
        try:
            res = client.post("/prediksi/berat", headers=HEADERS, json={
                "tanggalTarget": "2026-12-05",
                "hargaEmasAcuan": 2150000,
                "riwayatHarian": _sample_riwayat(),
            })
            assert res.status_code == 200
            data = res.json()
            assert data["sumberPrediksi"] == "fallback_rata7"
            assert data["versiModel"] is None
            assert data["marginErrorGram"] == 2.88
            assert data["prediksi"][0]["prediksiBerat"] == 19.43
            assert data["prediksi"][0]["rentangBerat"] == {"min": 16.55, "max": 22.31}
        finally:
            forecasting_router._state["paket"] = asli


if __name__ == "__main__":
    tests = [
        test_kesehatan_model_siap,
        test_prediksi_auth_ditolak,
        test_prediksi_satu_hari_dan_rentang_error,
        test_prediksi_multi_hari_7_hari,
        test_prediksi_input_kurang_7_hari_ditolak,
        test_fallback_naive_jika_model_kosong,
    ]
    for fn in tests:
        fn()
        print(f"LULUS: {fn.__name__}")
    print(f"Semua {len(tests)} pengujian LULUS.")

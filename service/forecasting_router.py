"""APIRouter modular untuk prediksi berat emas (gram) beserta rentang error & omzet bottom-up.
Dapat dijalankan langsung lewat service/app.py atau digabung ke fullstack/ai/app.py."""
import hmac
import math
import os
from typing import Any

import joblib
from fastapi import APIRouter, Header, HTTPException

import config
from fitur_forecasting import (
    FITUR_MODEL,
    bangun_vektor_fitur,
    buat_item_sintetis_berikutnya,
    ke_dataframe,
    tanggal_berikutnya,
)
from schemas_forecasting import (
    PrediksiBeratRequest,
    PrediksiBeratResponse,
    PrediksiHarianItem,
    RentangBerat,
    RentangOmzet,
    RincianOmzet,
    RingkasanHorizon,
)

DEFAULT_MAE_GRAM = 2.875

router = APIRouter(tags=["Forecasting"])

_state: dict[str, Any] = {
    "paket": None,
    "pesan": "Model forecasting belum dimuat.",
}


def load_forecasting_model() -> dict[str, Any]:
    path = config.resolve_model_path()
    if path.exists():
        paket = joblib.load(path)
        if paket.get("fitur") == FITUR_MODEL:
            _state["paket"] = paket
            _state["pesan"] = "Model forecasting siap."
        else:
            _state["paket"] = None
            _state["pesan"] = "Fitur model .joblib tidak cocok dengan fitur_forecasting.py."
    else:
        _state["paket"] = None
        _state["pesan"] = f"File model tidak ditemukan di {path}. Menggunakan fallback rata7."
    return _state


def get_forecasting_status() -> dict[str, Any]:
    paket = _state["paket"]
    return {
        "modelSiap": paket is not None,
        "versiModel": paket.get("versi") if paket else None,
        "pesan": _state["pesan"],
    }


def periksa_kunci(x_api_key: str | None) -> None:
    kunci = os.environ.get("AI_API_KEY", config.AI_API_KEY)
    if len(kunci) < 16:
        raise HTTPException(status_code=500, detail="AI_API_KEY belum dikonfigurasi (minimal 16 karakter).")
    if not x_api_key or not hmac.compare_digest(x_api_key.encode(), kunci.encode()):
        raise HTTPException(status_code=401, detail="Kunci API tidak valid.")


def _hitung_omzet(berat: float, harga_emas: float, rasio_baru: float, ongkos_per_gram: float) -> tuple[int, int, int]:
    nilai_emas = round(berat * harga_emas)
    estimasi_ongkos = round(berat * rasio_baru * ongkos_per_gram)
    return nilai_emas + estimasi_ongkos, nilai_emas, estimasi_ongkos


@router.post("/prediksi/berat", response_model=PrediksiBeratResponse, summary="Prediksi Berat Emas (Rentang ± MAE) & Omzet Bottom-Up")
def prediksi_berat(req: PrediksiBeratRequest, x_api_key: str | None = Header(default=None)):
    periksa_kunci(x_api_key)

    paket = _state["paket"]
    model = paket["model"] if paket else None
    versi_model = paket.get("versi") if paket else None
    sumber = "ml_model" if model is not None else "fallback_rata7"

    metrik = (paket or {}).get("metrik_test_2026") or {}
    mae_gram = float(metrik.get("mae_gram", DEFAULT_MAE_GRAM))
    margin_bulat = round(mae_gram, 2)

    buffer_riwayat = list(req.riwayatHarian)
    hasil_prediksi: list[PrediksiHarianItem] = []

    for offset in range(req.horizonHari):
        tgl = tanggal_berikutnya(req.tanggalTarget, offset)
        vektor = bangun_vektor_fitur(
            tgl_target=tgl,
            riwayat_terurut=buffer_riwayat,
            harga_emas_acuan=req.hargaEmasAcuan,
            penanda=req.penandaMusiman,
        )

        if model is not None:
            df_in = ke_dataframe(vektor, paket.get("fitur", FITUR_MODEL))
            pred_berat = max(0.0, float(model.predict(df_in)[0]))
        else:
            pred_berat = max(0.0, float(vektor["total_berat_rata7"]))

        pred_berat_bulat = round(pred_berat, 2)
        berat_min = round(max(0.0, pred_berat_bulat - margin_bulat), 2)
        berat_max = round(pred_berat_bulat + margin_bulat, 2)

        estimasi_omzet, nilai_emas, estimasi_ongkos = _hitung_omzet(
            pred_berat_bulat, req.hargaEmasAcuan, req.rasioBarangBaru, req.estimasiOngkosPerGram
        )
        omzet_min, _, _ = _hitung_omzet(
            berat_min, req.hargaEmasAcuan, req.rasioBarangBaru, req.estimasiOngkosPerGram
        )
        omzet_max, _, _ = _hitung_omzet(
            berat_max, req.hargaEmasAcuan, req.rasioBarangBaru, req.estimasiOngkosPerGram
        )

        hasil_prediksi.append(
            PrediksiHarianItem(
                tanggal=tgl.isoformat(),
                prediksiBerat=pred_berat_bulat,
                rentangBerat=RentangBerat(min=berat_min, max=berat_max),
                estimasiOmzet=estimasi_omzet,
                rentangOmzet=RentangOmzet(min=omzet_min, max=omzet_max),
                rincianOmzet=RincianOmzet(
                    nilaiEmas=nilai_emas,
                    estimasiOngkos=estimasi_ongkos,
                ),
            )
        )

        buffer_riwayat.append(
            buat_item_sintetis_berikutnya(
                tgl=tgl,
                pred_berat=pred_berat_bulat,
                riwayat_terurut=buffer_riwayat,
                harga_emas_acuan=req.hargaEmasAcuan,
            )
        )

    total_berat = round(sum(p.prediksiBerat for p in hasil_prediksi), 2)
    margin_horizon = round(math.sqrt(len(hasil_prediksi)) * mae_gram, 2)
    total_berat_min = round(max(0.0, total_berat - margin_horizon), 2)
    total_berat_max = round(total_berat + margin_horizon, 2)

    total_omzet = sum(p.estimasiOmzet for p in hasil_prediksi)
    total_omzet_min, _, _ = _hitung_omzet(
        total_berat_min, req.hargaEmasAcuan, req.rasioBarangBaru, req.estimasiOngkosPerGram
    )
    total_omzet_max, _, _ = _hitung_omzet(
        total_berat_max, req.hargaEmasAcuan, req.rasioBarangBaru, req.estimasiOngkosPerGram
    )
    rata_berat = round(total_berat / len(hasil_prediksi), 2)

    return PrediksiBeratResponse(
        versiModel=versi_model,
        sumberPrediksi=sumber,
        satuanBerat="gram",
        marginErrorGram=margin_bulat,
        prediksi=hasil_prediksi,
        ringkasanHorizon=RingkasanHorizon(
            totalPrediksiBerat=total_berat,
            rentangTotalBerat=RentangBerat(min=total_berat_min, max=total_berat_max),
            totalEstimasiOmzet=total_omzet,
            rentangTotalOmzet=RentangOmzet(min=total_omzet_min, max=total_omzet_max),
            rataRataBeratHarian=rata_berat,
        ),
    )

"""APIRouter modular untuk prediksi berat emas (gram) & omzet bottom-up.
Dapat dijalankan langsung lewat service/app.py atau digabung ke fullstack/ai/app.py."""
import hmac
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
    RincianOmzet,
    RingkasanHorizon,
)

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


@router.post("/prediksi/berat", response_model=PrediksiBeratResponse, summary="Prediksi Berat Emas & Omzet Bottom-Up")
def prediksi_berat(req: PrediksiBeratRequest, x_api_key: str | None = Header(default=None)):
    periksa_kunci(x_api_key)

    paket = _state["paket"]
    model = paket["model"] if paket else None
    versi_model = paket.get("versi") if paket else None
    sumber = "ml_model" if model is not None else "fallback_rata7"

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
        nilai_emas = round(pred_berat_bulat * req.hargaEmasAcuan)
        estimasi_ongkos = round(pred_berat_bulat * req.rasioBarangBaru * req.estimasiOngkosPerGram)
        estimasi_omzet = nilai_emas + estimasi_ongkos

        hasil_prediksi.append(
            PrediksiHarianItem(
                tanggal=tgl.isoformat(),
                prediksiBerat=pred_berat_bulat,
                estimasiOmzet=estimasi_omzet,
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
    total_omzet = sum(p.estimasiOmzet for p in hasil_prediksi)
    rata_berat = round(total_berat / len(hasil_prediksi), 2)

    return PrediksiBeratResponse(
        versiModel=versi_model,
        sumberPrediksi=sumber,
        satuanBerat="gram",
        prediksi=hasil_prediksi,
        ringkasanHorizon=RingkasanHorizon(
            totalPrediksiBerat=total_berat,
            totalEstimasiOmzet=total_omzet,
            rataRataBeratHarian=rata_berat,
        ),
    )

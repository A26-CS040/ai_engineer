"""APIRouter modular untuk ringkasan harian berbasis Gemini AI Summary.
Dapat dijalankan langsung lewat service/app.py atau digabung ke fullstack/ai/app.py."""
from fastapi import APIRouter, Header

from forecasting_router import periksa_kunci
from gemini_client import dapatkan_ringkasan
from schemas_ringkasan import RingkasanHarianRequest, RingkasanHarianResponse

router = APIRouter(tags=["Ringkasan AI"])


@router.post("/ringkasan/harian", response_model=RingkasanHarianResponse, summary="Ringkasan Naratif Harian (Gemini AI Summary)")
def ringkasan_harian(req: RingkasanHarianRequest, x_api_key: str | None = Header(default=None)):
    periksa_kunci(x_api_key)

    hasil = dapatkan_ringkasan(req)

    return RingkasanHarianResponse(
        tanggalLaporan=req.tanggalLaporan,
        ringkasan=hasil["ringkasan"],
        sumberRingkasan=hasil["sumberRingkasan"],
        modelDipakai=hasil["modelDipakai"],
        dariCache=hasil["dariCache"],
        dibuatPada=hasil["dibuatPada"],
        pesanKesalahan=hasil.get("pesanKesalahan"),
    )
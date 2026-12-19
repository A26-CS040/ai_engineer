"""Entrypoint FastAPI Layanan Forecasting Toko Emas Cahaya Alam (Main Quest).
Jalankan lokal: uvicorn app:app --host 127.0.0.1 --port 8001"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from forecasting_router import get_forecasting_status, load_forecasting_model, router as forecasting_router
from gemini_client import get_gemini_status
from ringkasan_router import router as ringkasan_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_forecasting_model()
    yield


app = FastAPI(
    title="Layanan AI Forecasting Toko Emas Cahaya Alam",
    description="REST API untuk prediksi total berat emas terjual (gram), estimasi omzet bottom-up, dan ringkasan AI Summary (A26-CS040).",
    version="1.1.0",
    lifespan=lifespan,
)

app.include_router(forecasting_router)
app.include_router(ringkasan_router)


@app.get("/kesehatan", tags=["Health"])
def kesehatan():
    st = get_forecasting_status()
    gemini_st = get_gemini_status()
    return {
        "status": "ok",
        "modelSiap": st["modelSiap"],
        "versiModel": st["versiModel"],
        "geminiSiap": gemini_st["geminiSiap"],
        "modelGemini": gemini_st["model"],
        "pesan": st["pesan"],
        "pesanGemini": gemini_st["pesan"],
    }

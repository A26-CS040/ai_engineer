"""Entrypoint FastAPI Layanan Forecasting Toko Emas Cahaya Alam (Main Quest).
Jalankan lokal: uvicorn app:app --host 127.0.0.1 --port 8001"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from forecasting_router import get_forecasting_status, load_forecasting_model, router as forecasting_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_forecasting_model()
    yield


app = FastAPI(
    title="Layanan AI Forecasting Toko Emas Cahaya Alam",
    description="REST API untuk prediksi total berat emas terjual (gram) dan estimasi omzet bottom-up (A26-CS040).",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(forecasting_router)


@app.get("/kesehatan", tags=["Health"])
def kesehatan():
    st = get_forecasting_status()
    return {
        "status": "ok",
        "modelSiap": st["modelSiap"],
        "versiModel": st["versiModel"],
        "geminiSiap": False,
        "pesan": st["pesan"],
    }

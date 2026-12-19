"""Skema Pydantic request/response untuk endpoint ringkasan harian (Gemini AI Summary)."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class RekapKasHarian(BaseModel):
    totalPemasukan: int = Field(..., ge=0, description="Total kas masuk pada hari tersebut (Rp)")
    totalPengeluaran: int = Field(..., ge=0, description="Total kas keluar pada hari tersebut (Rp)")
    saldoAkhir: int = Field(..., description="Saldo kas akhir pada hari tersebut (Rp), boleh negatif jika defisit")


class RekapPenjualanHarian(BaseModel):
    totalBerat: float = Field(..., ge=0, description="Total berat emas terjual pada hari tersebut (gram)")
    totalPendapatan: int = Field(..., ge=0, description="Total pendapatan penjualan pada hari tersebut (Rp)")
    jumlahTransaksi: int = Field(..., ge=0, description="Jumlah transaksi penjualan pada hari tersebut")
    kategoriTerlaris: str | None = Field(default=None, description="Kategori perhiasan terlaris pada hari tersebut, jika ada")


class RentangBeratRingkasan(BaseModel):
    min: float
    max: float


class PrediksiUntukRingkasan(BaseModel):
    """Potongan hasil dari /prediksi/berat yang relevan untuk narasi, bukan skema penuh."""
    horizonHari: int = Field(..., ge=1, le=7)
    totalPrediksiBerat: float
    rentangTotalBerat: RentangBeratRingkasan
    totalEstimasiOmzet: int


class RingkasanHarianRequest(BaseModel):
    tanggalLaporan: date = Field(..., description="Tanggal laporan yang dirangkum (YYYY-MM-DD)")
    rekapKas: RekapKasHarian
    rekapPenjualan: RekapPenjualanHarian
    prediksi: PrediksiUntukRingkasan | None = Field(
        default=None,
        description="Hasil /prediksi/berat jika ingin disertakan dalam narasi. Jika None, ringkasan tetap dibuat tanpa membahas proyeksi.",
    )
    catatanAnomali: str | None = Field(
        default=None,
        description="Catatan tambahan, misal jumlah transaksi yang perlu diperiksa dari endpoint /analisis/transaksi",
    )


class RingkasanHarianResponse(BaseModel):
    tanggalLaporan: date
    ringkasan: str = Field(..., description="Narasi ringkasan dalam Bahasa Indonesia")
    sumberRingkasan: Literal["gemini", "fallback_template"]
    modelDipakai: str | None = Field(default=None, description="Nama model Gemini yang dipakai, None jika fallback_template")
    dariCache: bool = Field(..., description="True jika hasil ini diambil dari cache, bukan panggilan baru ke Gemini")
    dibuatPada: datetime = Field(..., description="Timestamp kapan ringkasan ini dibuat/di-cache (UTC)")
    pesanKesalahan: str | None = Field(default=None, description="Alasan fallback/template dipakai, tanpa menampilkan rahasia")
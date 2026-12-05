"""Skema Pydantic request/response untuk endpoint forecasting (sesuai spec/api-spec.md v1.1)."""
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class RiwayatHarianItem(BaseModel):
    tanggal: date = Field(..., description="Tanggal agregat harian (YYYY-MM-DD)")
    totalBerat: float = Field(..., ge=0, description="Total berat emas terjual pada hari tersebut (gram)")
    totalPendapatan: float = Field(default=0, ge=0, description="Total pendapatan penjualan pada hari tersebut (Rp)")
    jumlahTransaksi: float = Field(..., ge=0, description="Jumlah transaksi penjualan pada hari tersebut")
    hargaEmas: float | None = Field(default=None, gt=0, description="Harga acuan emas pada hari tersebut (Rp/gram)")


class PenandaMusiman(BaseModel):
    isRamadan: int = Field(default=0, ge=0, le=1)
    isPraLebaran: int = Field(default=0, ge=0, le=1)
    isHariLebaran: int = Field(default=0, ge=0, le=1)
    isAkhirTahun: int | None = Field(default=None, ge=0, le=1)


class PrediksiBeratRequest(BaseModel):
    tanggalTarget: date = Field(..., description="Tanggal pertama yang ingin diprediksi (YYYY-MM-DD)")
    horizonHari: int = Field(default=1, ge=1, le=7, description="Jumlah hari prediksi ke depan (1-7)")
    hargaEmasAcuan: float = Field(..., gt=0, description="Harga emas per gram acuan saat ini (Rp/gram)")
    estimasiOngkosPerGram: float = Field(default=0, ge=0, description="Ongkos pembuatan per gram untuk barang baru (Rp)")
    rasioBarangBaru: float = Field(default=0.25, ge=0.0, le=1.0, description="Proporsi barang baru yang dikenai ongkos")
    penandaMusiman: PenandaMusiman | None = Field(default=None)
    riwayatHarian: list[RiwayatHarianItem] = Field(
        ...,
        min_length=7,
        description="Data agregat harian minimal 7 hari terakhir (H-7 s.d. H-1)",
    )

    @field_validator("riwayatHarian")
    @classmethod
    def validasi_riwayat_urut(cls, items: list[RiwayatHarianItem]) -> list[RiwayatHarianItem]:
        return sorted(items, key=lambda x: x.tanggal)


class RentangBerat(BaseModel):
    min: float
    max: float


class RentangOmzet(BaseModel):
    min: int
    max: int


class RincianOmzet(BaseModel):
    nilaiEmas: int
    estimasiOngkos: int


class PrediksiHarianItem(BaseModel):
    tanggal: str
    prediksiBerat: float
    rentangBerat: RentangBerat
    estimasiOmzet: int
    rentangOmzet: RentangOmzet
    rincianOmzet: RincianOmzet


class RingkasanHorizon(BaseModel):
    totalPrediksiBerat: float
    rentangTotalBerat: RentangBerat
    totalEstimasiOmzet: int
    rentangTotalOmzet: RentangOmzet
    rataRataBeratHarian: float


class PrediksiBeratResponse(BaseModel):
    versiModel: str | None
    sumberPrediksi: Literal["ml_model", "fallback_rata7"]
    satuanBerat: Literal["gram"] = "gram"
    marginErrorGram: float
    prediksi: list[PrediksiHarianItem]
    ringkasanHorizon: RingkasanHorizon

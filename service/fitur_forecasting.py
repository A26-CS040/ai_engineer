"""Transformasi input mentah dari frontend/backend menjadi 20 fitur model Phase 4."""
from datetime import date, timedelta

import pandas as pd

from schemas_forecasting import PenandaMusiman, RiwayatHarianItem

FITUR_MODEL = [
    "is_akhir_pekan",
    "bulan",
    "hari_dalam_bulan",
    "minggu_ke",
    "is_akhir_tahun",
    "harga_emas_lag1",
    "jumlah_transaksi_lag1",
    "jumlah_transaksi_lag7",
    "jumlah_transaksi_rata7",
    "total_berat_lag1",
    "total_berat_lag7",
    "total_berat_rata7",
    "jarak_ke_lebaran",
    "hari_0",
    "hari_1",
    "hari_2",
    "hari_3",
    "hari_4",
    "hari_5",
    "hari_6",
]

# Tanggal Idul Fitri (perkiraan kalender Hijriah untuk cakupan 2024-2030)
TANGGAL_LEBARAN = [
    date(2024, 4, 10),
    date(2025, 3, 31),
    date(2026, 3, 20),
    date(2027, 3, 10),
    date(2028, 2, 27),
    date(2029, 2, 14),
    date(2030, 2, 4),
]


def hitung_jarak_lebaran(tgl: date) -> int:
    return min(abs((tgl - leb).days) for leb in TANGGAL_LEBARAN)


def bangun_vektor_fitur(
    tgl_target: date,
    riwayat_terurut: list[RiwayatHarianItem],
    harga_emas_acuan: float,
    penanda: PenandaMusiman | None = None,
) -> dict[str, float | int]:
    """Mengubah riwayat harian (minimal 7 item terakhir) + tanggal target menjadi dict 20 fitur."""
    tujuh_terakhir = riwayat_terurut[-7:]
    kemarin = tujuh_terakhir[-1]
    seminggu_lalu = tujuh_terakhir[0]

    hari_idx = tgl_target.weekday()  # 0=Senin .. 6=Minggu
    is_akhir_pekan = 1 if hari_idx >= 5 else 0
    bulan = tgl_target.month
    hari_dalam_bulan = tgl_target.day
    minggu_ke = int(tgl_target.isocalendar().week)

    if penanda is not None and penanda.isAkhirTahun is not None:
        is_akhir_tahun = penanda.isAkhirTahun
    else:
        is_akhir_tahun = 1 if bulan in (11, 12) else 0

    harga_emas_lag1 = kemarin.hargaEmas if kemarin.hargaEmas is not None else harga_emas_acuan
    jumlah_transaksi_lag1 = float(kemarin.jumlahTransaksi)
    jumlah_transaksi_lag7 = float(seminggu_lalu.jumlahTransaksi)
    jumlah_transaksi_rata7 = sum(float(x.jumlahTransaksi) for x in tujuh_terakhir) / 7.0

    total_berat_lag1 = float(kemarin.totalBerat)
    total_berat_lag7 = float(seminggu_lalu.totalBerat)
    total_berat_rata7 = sum(float(x.totalBerat) for x in tujuh_terakhir) / 7.0

    row: dict[str, float | int] = {
        "is_akhir_pekan": is_akhir_pekan,
        "bulan": bulan,
        "hari_dalam_bulan": hari_dalam_bulan,
        "minggu_ke": minggu_ke,
        "is_akhir_tahun": is_akhir_tahun,
        "harga_emas_lag1": float(harga_emas_lag1),
        "jumlah_transaksi_lag1": jumlah_transaksi_lag1,
        "jumlah_transaksi_lag7": jumlah_transaksi_lag7,
        "jumlah_transaksi_rata7": jumlah_transaksi_rata7,
        "total_berat_lag1": total_berat_lag1,
        "total_berat_lag7": total_berat_lag7,
        "total_berat_rata7": total_berat_rata7,
        "jarak_ke_lebaran": hitung_jarak_lebaran(tgl_target),
    }
    for i in range(7):
        row[f"hari_{i}"] = 1 if hari_idx == i else 0

    return row


def ke_dataframe(fitur_dict: dict[str, float | int], urutan_kolom: list[str] | None = None) -> pd.DataFrame:
    kolom = urutan_kolom or FITUR_MODEL
    return pd.DataFrame([[fitur_dict[k] for k in kolom]], columns=kolom)


def buat_item_sintetis_berikutnya(
    tgl: date,
    pred_berat: float,
    riwayat_terurut: list[RiwayatHarianItem],
    harga_emas_acuan: float,
) -> RiwayatHarianItem:
    """Membuat entri riwayat harian untuk langkah prediksi rekursif (horizonHari > 1)."""
    tujuh_terakhir = riwayat_terurut[-7:]
    est_trx = sum(float(x.jumlahTransaksi) for x in tujuh_terakhir) / 7.0
    return RiwayatHarianItem(
        tanggal=tgl,
        totalBerat=pred_berat,
        totalPendapatan=pred_berat * harga_emas_acuan,
        jumlahTransaksi=round(est_trx, 2),
        hargaEmas=harga_emas_acuan,
    )


def tanggal_berikutnya(tgl: date, offset: int) -> date:
    return tgl + timedelta(days=offset)

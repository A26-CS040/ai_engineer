"""Wrapper pemanggilan Gemini API untuk AI Summary, dengan caching in-memory dan fallback template."""
import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from google import genai

import config
from schemas_ringkasan import RingkasanHarianRequest

MAX_UKURAN_CACHE = 50

_cache: dict[str, dict[str, Any]] = {}
_client: genai.Client | None = None


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=config.GEMINI_API_KEY)
    return _client


def _buat_kunci_cache(req: RingkasanHarianRequest) -> str:
    """Hash seluruh isi request, supaya cache otomatis invalid kalau datanya berubah."""
    payload = req.model_dump(mode="json")
    teks = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(teks.encode()).hexdigest()


def _evict_jika_penuh() -> None:
    if len(_cache) >= MAX_UKURAN_CACHE:
        kunci_tertua = min(_cache, key=lambda k: _cache[k]["dibuatPada"])
        del _cache[kunci_tertua]


def _susun_prompt(req: RingkasanHarianRequest) -> str:
    bagian_prediksi = "Tidak ada data proyeksi untuk laporan ini."
    if req.prediksi:
        p = req.prediksi
        bagian_prediksi = (
            f"Proyeksi {p.horizonHari} hari ke depan: perkiraan total berat terjual "
            f"{p.totalPrediksiBerat:.2f} gram (rentang {p.rentangTotalBerat.min:.2f} - {p.rentangTotalBerat.max:.2f} gram), "
            f"estimasi omzet Rp{p.totalEstimasiOmzet:,}".replace(",", ".")
        )

    bagian_anomali = req.catatanAnomali or "Tidak ada catatan khusus."

    return f"""Anda adalah asisten pencatatan keuangan untuk sebuah toko emas bernama Toko Emas Cahaya Alam.
Buatkan ringkasan singkat (maksimal 4 kalimat, Bahasa Indonesia, nada profesional namun mudah dipahami pemilik toko yang tidak terbiasa membaca data mentah) dari data berikut untuk tanggal {req.tanggalLaporan.isoformat()}:

Rekap Kas:
- Pemasukan: Rp{req.rekapKas.totalPemasukan:,}
- Pengeluaran: Rp{req.rekapKas.totalPengeluaran:,}
- Saldo akhir: Rp{req.rekapKas.saldoAkhir:,}

Rekap Penjualan:
- Total berat terjual: {req.rekapPenjualan.totalBerat:.2f} gram
- Total pendapatan: Rp{req.rekapPenjualan.totalPendapatan:,}
- Jumlah transaksi: {req.rekapPenjualan.jumlahTransaksi}
- Kategori terlaris: {req.rekapPenjualan.kategoriTerlaris or "tidak tercatat"}

Proyeksi: {bagian_prediksi}

Catatan tambahan: {bagian_anomali}

Jangan mengulang semua angka di atas secara verbatim, cukup soroti poin yang paling penting bagi pemilik toko.""".replace(",", ".")


def _ringkasan_fallback(req: RingkasanHarianRequest) -> str:
    """Dipakai jika Gemini API gagal/timeout - ringkasan sederhana dari template, bukan AI."""
    saldo_kata = "surplus" if req.rekapKas.saldoAkhir >= 0 else "defisit"
    teks = (
        f"Pada {req.tanggalLaporan.isoformat()}, toko mencatat {req.rekapPenjualan.jumlahTransaksi} transaksi "
        f"dengan total berat terjual {req.rekapPenjualan.totalBerat:.2f} gram dan pendapatan "
        f"Rp{req.rekapPenjualan.totalPendapatan:,}. Saldo kas berada pada kondisi {saldo_kata} "
        f"sebesar Rp{abs(req.rekapKas.saldoAkhir):,}."
    )
    return teks.replace(",", ".")


def dapatkan_ringkasan(req: RingkasanHarianRequest) -> dict[str, Any]:
    kunci = _buat_kunci_cache(req)

    if kunci in _cache:
        hasil = _cache[kunci].copy()
        hasil["dariCache"] = True
        return hasil

    try:
        client = _get_client()
        prompt = _susun_prompt(req)
        resp = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt,
        )
        teks_ringkasan = resp.text.strip()
        hasil = {
            "ringkasan": teks_ringkasan,
            "sumberRingkasan": "gemini",
            "modelDipakai": config.GEMINI_MODEL,
            "dibuatPada": datetime.now(timezone.utc),
        }
    except Exception:
        hasil = {
            "ringkasan": _ringkasan_fallback(req),
            "sumberRingkasan": "fallback_template",
            "modelDipakai": None,
            "dibuatPada": datetime.now(timezone.utc),
        }

    _evict_jika_penuh()
    _cache[kunci] = hasil.copy()

    hasil["dariCache"] = False
    return hasil

def get_gemini_status() -> dict[str, Any]:
    siap = bool(config.GEMINI_API_KEY)
    return {
        "geminiSiap": siap,
        "model": config.GEMINI_MODEL if siap else None,
        "pesan": "Gemini API siap." if siap else "GEMINI_API_KEY belum dikonfigurasi, ringkasan akan memakai fallback_template.",
    }
    
    
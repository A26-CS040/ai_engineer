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
        _client = genai.Client(api_key=config.GEMINI_API_KEY, http_options={"timeout": 11000, "retry_options": {"attempts": 1}})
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
            f"estimasi omzet Rp{format(p.totalEstimasiOmzet, ',').replace(',', '.')}"
        )

    bagian_anomali = req.catatanAnomali or "Tidak ada catatan khusus."

    return f"""Anda adalah asisten pencatatan keuangan untuk sebuah toko emas bernama Toko Emas Cahaya Alam.
Buatkan ringkasan singkat (maksimal 4 kalimat, Bahasa Indonesia, nada profesional namun mudah dipahami pemilik toko yang tidak terbiasa membaca data mentah) dari data berikut untuk tanggal {req.tanggalLaporan.isoformat()}:

Rekap Kas:
- Pemasukan: Rp{format(req.rekapKas.totalPemasukan, ',').replace(',', '.')}
- Pengeluaran: Rp{format(req.rekapKas.totalPengeluaran, ',').replace(',', '.')}
- Saldo akhir: Rp{format(req.rekapKas.saldoAkhir, ',').replace(',', '.')}

Rekap Penjualan:
- Total berat terjual: {req.rekapPenjualan.totalBerat:.2f} gram
- Total pendapatan: Rp{format(req.rekapPenjualan.totalPendapatan, ',').replace(',', '.')}
- Jumlah transaksi: {req.rekapPenjualan.jumlahTransaksi}
- Kategori terlaris: {req.rekapPenjualan.kategoriTerlaris or "tidak tercatat"}

Proyeksi: {bagian_prediksi}

Catatan tambahan: {bagian_anomali}

Jangan mengulang semua angka di atas secara verbatim, cukup soroti poin yang paling penting bagi pemilik toko."""


def _ringkasan_fallback(req: RingkasanHarianRequest) -> str:
    """Dipakai jika Gemini API gagal/timeout - ringkasan sederhana dari template, bukan AI."""
    saldo_kata = "surplus" if req.rekapKas.saldoAkhir >= 0 else "defisit"
    teks = (
        f"Pada {req.tanggalLaporan.isoformat()}, toko mencatat {req.rekapPenjualan.jumlahTransaksi} transaksi "
        f"dengan total berat terjual {req.rekapPenjualan.totalBerat:.2f} gram dan pendapatan "
        f"Rp{format(req.rekapPenjualan.totalPendapatan, ',').replace(',', '.')}. Saldo kas berada pada kondisi {saldo_kata} "
        f"sebesar Rp{format(abs(req.rekapKas.saldoAkhir), ',').replace(',', '.')}."
    )
    return teks


def _ringkas_error(error: Exception) -> str:
    if isinstance(error, TimeoutError):
        return "Gemini kehabisan waktu saat merespons (timeout)."

    teks = str(error).strip()
    status = getattr(error, "status", None) or getattr(error, "status_code", None)
    if status == 401 or status == 403:
        return "GEMINI_API_KEY tidak valid atau tidak memiliki akses ke model ini."
    if status == 429 or "quota" in teks.lower() or "resource_exhausted" in teks.lower():
        return "Kuota atau batas penggunaan Gemini API telah habis."
    if status == 404 or "404" in teks:
        return f"Model Gemini {config.GEMINI_MODEL} tidak ditemukan atau tidak tersedia untuk kunci API ini."
    if "api_key" in teks.lower() or "api key" in teks.lower() or "credential" in teks.lower():
        return "GEMINI_API_KEY tidak valid atau kredensial Gemini ditolak."

    jenis = error.__class__.__name__
    if teks:
        teks = teks.replace(config.GEMINI_API_KEY, "[dirahasiakan]")
        return f"{jenis}: {teks[:240]}"
    return f"Gemini gagal dipanggil ({jenis})."


def dapatkan_ringkasan(req: RingkasanHarianRequest) -> dict[str, Any]:
    kunci = _buat_kunci_cache(req)

    if kunci in _cache:
        hasil = _cache[kunci].copy()
        hasil["dariCache"] = True
        return hasil

    if not config.GEMINI_API_KEY:
        return {
            "ringkasan": _ringkasan_fallback(req),
            "sumberRingkasan": "fallback_template",
            "modelDipakai": None,
            "dibuatPada": datetime.now(timezone.utc),
            "dariCache": False,
            "pesanKesalahan": "GEMINI_API_KEY belum disiapkan di .env layanan AI.",
        }

    try:
        client = _get_client()
        prompt = _susun_prompt(req)
        resp = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt,
        )
        teks_ringkasan = getattr(resp, "text", "") or ""
        teks_ringkasan = teks_ringkasan.strip()
        if not teks_ringkasan:
            raise ValueError("Gemini mengembalikan respons kosong")
        hasil = {
            "ringkasan": teks_ringkasan,
            "sumberRingkasan": "gemini",
            "modelDipakai": config.GEMINI_MODEL,
            "dibuatPada": datetime.now(timezone.utc),
            "pesanKesalahan": None,
        }
    except Exception as error:
        hasil = {
            "ringkasan": _ringkasan_fallback(req),
            "sumberRingkasan": "fallback_template",
            "modelDipakai": None,
            "dibuatPada": datetime.now(timezone.utc),
            "pesanKesalahan": _ringkas_error(error),
        }

    if hasil["sumberRingkasan"] == "gemini":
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
    
    
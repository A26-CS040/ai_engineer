# Rencana Implementasi Generative AI — Generated Summary Dashboard (A26-CS040)

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan UMKM Toko Emas Cahaya Alam  
**Lingkup:** Penyelesaian Poin Terakhir Main Quest — Fitur Generative AI (`POST /ringkasan/harian`)  
**Status:** Sudah Diimplementasikan di `service/` (Selaras dengan `schemas_ringkasan.py`, `gemini_client.py`, `ringkasan_router.py`)

---

## 1. Tujuan & Konteks Integrasi

Menambahkan fitur **AI Generated Summary** pada halaman **Dashboard** untuk merangkum kondisi kas harian, penjualan aktual, catatan anomali, dan proyeksi *forecasting* ke dalam **narasi Bahasa Indonesia yang ringkas (maksimal 4 kalimat) dan mudah dipahami oleh *owner***.

Implementasi sudah ditambahkan di `service/` (`app.py` versi `1.1.0`) mengikuti arsitektur modular yang sama dengan `POST /prediksi/berat` (port `8001`, header `X-API-Key`).

---

## 2. Arsitektur Aliran Data (Dashboard → Backend → Gemini API)

```mermaid
flowchart LR
    FE["Frontend Dashboard.jsx
    (Panel Ringkasan AI)"] -->|"GET /api/analitik/ringkasan
    (JWT Owner)"| BE["Backend Express.js
    (analitik.js)"]
    BE -->|"Query Rekap Kas, Penjualan,
    Prediksi & Anomali"| DB[("PostgreSQL 16")]
    BE -->|"POST /ringkasan/harian
    (X-API-Key, Timeout 12s)"| AI["FastAPI service/
    (ringkasan_router.py)"]
    AI -->|"Cek SHA-256 Cache
    (Max 50 entri)"| CACHE["In-Memory Cache"]
    AI -->|"Structured Prompt
    (Tanpa PII)"| GEMINI["Google Gemini API"]
    AI -.->|"Jika gagal / timeout /
    key kosong"| TPL["Template Fallback
    (fallback_template)"]
```

---

## 3. Desain Implementasi di `service/`

1. **`service/schemas_ringkasan.py`:**
   - Memisahkan input menjadi `rekapKas` (`totalPemasukan`, `totalPengeluaran`, `saldoAkhir`), `rekapPenjualan` (`totalBerat`, `totalPendapatan`, `jumlahTransaksi`, `kategoriTerlaris`), `prediksi` (opsional: `horizonHari`, `totalPrediksiBerat`, `rentangTotalBerat`, `totalEstimasiOmzet`), dan `catatanAnomali` (opsional string).
   - Output mengembalikan `tanggalLaporan`, `ringkasan` (narasi Bahasa Indonesia), `sumberRingkasan` (`"gemini"` atau `"fallback_template"`), `modelDipakai`, `dariCache`, dan `dibuatPada` (UTC).
2. **`service/gemini_client.py`:**
   - **Caching In-Memory (SHA-256):** Hash seluruh isi request (`MAX_UKURAN_CACHE = 50`). Jika request identik, hasil langsung diambil dari cache (`dariCache: true`) untuk menghemat kuota Gemini API.
   - **Prompt Terstruktur:** Meminta ringkasan maksimal 4 kalimat Bahasa Indonesia dengan nada profesional namun mudah dipahami pemilik toko, menyoroti poin penting tanpa mengulang semua angka secara verbatim, dan tanpa data PII.
   - **Graceful Fallback (`_ringkasan_fallback`):** Jika pemanggilan Gemini gagal/timeout atau API key bermasalah, mengembalikan ringkasan deterministik berbahasa Indonesia dengan `sumberRingkasan: "fallback_template"`.
3. **`service/ringkasan_router.py`:**
   - Menyediakan `POST /ringkasan/harian` menggunakan `periksa_kunci(x_api_key)` yang sama dengan `forecasting_router.py`.
4. **`service/app.py`:**
   - Mendaftarkan `ringkasan_router` dan mengisi `geminiSiap` secara dinamis dari `get_gemini_status()` pada `GET /kesehatan`.

---

## 4. Catatan Penyelarasan Teknis yang Perlu Diperhatikan

Sebelum diuji bersama backend Fullstack (`dev-ray`), pastikan 4 hal kecil berikut di `service/` diperhatikan/diperbaiki:
1. **Nama Model Default di `service/config.py`:** Pastikan `GEMINI_MODEL` menggunakan nama model Gemini yang valid (misal `gemini-2.5-flash` atau `gemini-2.0-flash`), bukan `gemini-3.5-flash-lite` yang berisiko error `404` sehingga selalu jatuh ke fallback.
2. **Dependensi & `.env.example`:** Tambahkan `google-genai` ke `service/requirements.txt` serta `GEMINI_API_KEY` dan `GEMINI_MODEL` ke `service/.env.example`.
3. **Formatting Angka di `_susun_prompt()`:** Hindari `.replace(",", ".")` pada seluruh string prompt karena mengubah tanda koma kalimat Bahasa Indonesia menjadi titik; format hanya pada angka Rupiah.
4. **Pengujian Otomatis:** Tambahkan test case `POST /ringkasan/harian` (mock Gemini, cache hit `dariCache=True`, `fallback_template`, `401`, `422`) di `service/tests/test_api.py`.

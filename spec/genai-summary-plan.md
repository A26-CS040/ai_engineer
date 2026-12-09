# Rencana Implementasi Generative AI — Generated Summary Dashboard (A26-CS040)

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan UMKM Toko Emas Cahaya Alam  
**Lingkup:** Penyelesaian Poin Terakhir Main Quest — Fitur Generative AI (`POST /ringkasan/harian`)  
**Status:** Draft untuk Review (Belum Di-build)

---

## 1. Tujuan & Konteks Integrasi

Menambahkan fitur **AI Generated Summary** pada halaman **Dashboard** untuk merangkum kondisi penjualan aktual, arus kas, peringatan stok/anomali, dan proyeksi *forecasting* ke dalam **narasi Bahasa Indonesia yang ringkas dan mudah dipahami oleh *owner***.

Rancangan ini diselaraskan dengan:
1. **Arsitektur `ai_engineer/service/` saat ini:** Menambahkan router baru ke FastAPI port `8001` dengan autentikasi header `X-API-Key` yang sama.
2. **Integrasi `fullstack` (`dev-ray`):** Mengikuti pola `backend/src/routes/analitik.js` (`GET /api/analitik/prediksi`) dan komponen `Forecast.jsx` di `Dashboard.jsx`.
3. **Checklist `brief/tech-stack-genAI.md`:** Memenuhi Main Quest (*API model proprietary Gemini*) sekaligus poin nilai tambah (*structured prompt*, *error/quota fallback*, dan Swagger `/docs`).

---

## 2. Arsitektur Aliran Data (Dashboard → Backend → Gemini API)

```mermaid
flowchart LR
    FE["Frontend Dashboard.jsx
    (Panel Ringkasan AI)"] -->|"GET /api/analitik/ringkasan
    (JWT Owner)"| BE["Backend Express.js
    (analitik.js)"]
    BE -->|"Query Rekap Aktual
    + Hasil Prediksi"| DB[("PostgreSQL 16")]
    BE -->|"POST /ringkasan/harian
    (X-API-Key, Timeout 12s)"| AI["FastAPI service/
    (summary_router.py)"]
    AI -->|"Structured Prompt
    (Tanpa PII)"| GEMINI["Google Gemini API
    (gemini-2.5-flash)"]
    AI -.->|"Jika kuota habis /
    timeout / key kosong"| TPL["Template Fallback
    (Deterministik)"]
```

---

## 3. Desain Prompt Terstruktur & Guardrail Anti-Halusinasi

Untuk memenuhi standar kualitas *Generative AI* dan menjaga akurasi finansial toko emas:
1. **System Instruction:**
   * Peran: Asisten analis bisnis internal untuk pemilik *Toko Emas Cahaya Alam*.
   * Gaya bahasa: Bahasa Indonesia profesional, singkat (3–4 kalimat ringkasan + 3 poin aksi), mudah dibaca *owner* non-teknis.
   * **Aturan Ketat (Anti-Halusinasi):** Hanya gunakan angka yang ada pada data input JSON. Dilarang mengarang angka, persentase, atau fakta di luar konteks input.
   * **Privasi (No PII):** Payload tidak pernah mengirim nama pelanggan, nama karyawan, atau nomor surat emas.
2. **Few-Shot / Format Output Terstruktur (JSON Mode):**
   * Meminta Gemini mengembalikan JSON valid dengan kunci: `ringkasan` (paragraf singkat), `poinUtama` (array 3 string), dan `rekomendasiSingkat` (1 kalimat saran stok/kas).

---

## 4. Kontrak API `POST /ringkasan/harian`

### Autentikasi & Endpoint
* **Method & Path:** `POST /ringkasan/harian`
* **Header Wajib:** `X-API-Key: <AI_API_KEY>`
* **Update `GET /kesehatan`:** Field `geminiSiap` berubah menjadi `true` apabila `GEMINI_API_KEY` terkonfigurasi.

### Request Body (Dari Backend Express)
Backend mengirimkan angka rekap harian aktual + opsional hasil prediksi dari `/prediksi/berat`:

```json
{
  "tanggal": "2026-12-09",
  "rekapAktual": {
    "totalPenjualanRupiah": 43800000,
    "totalBeratTerjual": 21.3,
    "jumlahTransaksiPenjualan": 12,
    "totalBuybackRupiah": 12500000,
    "totalBeratBuyback": 6.4,
    "jumlahTransaksiBuyback": 3,
    "saldoKasAkhir": 56300000,
    "kategoriTerlaris": "cincin",
    "selisihKas": 0,
    "selisihStokGram": 0.0,
    "jumlahAnomali": 1
  },
  "prediksiBerikutnya": {
    "horizonHari": 7,
    "totalPrediksiBerat": 132.44,
    "rentangTotalBerat": { "min": 124.82, "max": 140.06 },
    "totalEstimasiOmzet": 290705800,
    "rentangTotalOmzet": { "min": 273979900, "max": 307431700 }
  }
}
```
*(Field `prediksiBerikutnya` bersifat **opsional** — jika layanan prediksi atau riwayat 7 hari belum mencukupi, ringkasan tetap dihasilkan dari `rekapAktual` saja.)*

### Response `200 OK`
```json
{
  "tanggal": "2026-12-09",
  "sumberRingkasan": "gemini_api",
  "modelLlm": "gemini-2.5-flash",
  "ringkasan": "Penjualan hari ini mencapai 21,30 gram (Rp43,80 juta) dari 12 transaksi dengan kategori cincin paling diminati, sedangkan buyback tercatat 6,40 gram (Rp12,50 juta). Posisi saldo kas akhir berada di Rp56,30 juta tanpa selisih kas maupun stok fisik, namun terdapat 1 transaksi yang ditandai perlu diperiksa. Untuk 7 hari ke depan, proyeksi penjualan berada di kisaran 124,82–140,06 gram (estimasi omzet Rp273,98–307,43 juta).",
  "poinUtama": [
    "Penjualan 21,30 gram (Rp43,80 juta) dan buyback 6,40 gram (Rp12,50 juta).",
    "Audit fisik kas dan stok seimbang (selisih 0), terdapat 1 transaksi perlu diperiksa.",
    "Proyeksi 7 hari: 124,82–140,06 gram (estimasi Rp273,98–307,43 juta)."
  ],
  "rekomendasiSingkat": "Tinjau 1 transaksi berflag anomali dan pastikan stok kategori cincin mencukupi untuk proyeksi minggu depan."
}
```

---

## 5. Penanganan Error & Fallback (Resiliensi)

| Kondisi | Perilaku Layanan FastAPI |
| :--- | :--- |
| `GEMINI_API_KEY` kosong / belum diatur | Tidak error; otomatis memakai **`template_fallback`** (`sumberRingkasan: "template_fallback"`, `modelLlm: null`). |
| Gemini API timeout (> 8 detik) atau kuota habis (`429`) | Menangkap exception secara aman dan mengembalikan **`template_fallback`** dengan HTTP `200 OK` agar Dashboard tetap menampilkan ringkasan terstruktur. |
| Header `X-API-Key` salah / kosong | Mengembalikan HTTP `401 Unauthorized`. |
| Input angka negatif / format tanggal salah | Mengembalikan HTTP `422 Unprocessable Entity`. |

---

## 6. Rencana File yang Akan Ditambahkan/Diubah (Saat Build Disetujui)

1. **`service/schemas_summary.py`** — Skema Pydantic untuk `RingkasanHarianRequest` & `RingkasanHarianResponse`.
2. **`service/summarizer.py`** — Integrasi `google-genai` SDK (`gemini-2.5-flash`), *structured prompt*, parser JSON, dan fungsi `buat_ringkasan_fallback()`.
3. **`service/summary_router.py`** — `APIRouter` dengan `POST /ringkasan/harian` + `get_gemini_status()`.
4. **`service/app.py`, `service/config.py`, `service/.env.example`, `service/requirements.txt`** — Daftarkan `summary_router`, `GEMINI_API_KEY`, `GEMINI_MODEL`, dan `google-genai`.
5. **`service/tests/test_api.py`** — Tambah pengujian unit untuk `POST /ringkasan/harian` (mock Gemini API, `template_fallback`, `401`, dan `422`).
6. **Panduan Integrasi untuk Fullstack:** Penambahan contoh endpoint `GET /api/analitik/ringkasan` di Express.js (`timeout: 12000ms`) dan komponen kartu `RingkasanAI.jsx` di `Dashboard.jsx`.

---

## 7. Poin Review Sebelum Build

Silakan periksa sebelum kita masuk ke tahap implementasi:
1. **Isi Ringkasan:** Apakah struktur `rekapAktual` + `prediksiBerikutnya` (1–7 hari) sudah mencakup seluruh metrik yang ingin ditampilkan di kartu **AI Summary** halaman Dashboard?
2. **Model Gemini:** Apakah setuju menggunakan `gemini-2.5-flash` (cepat & hemat kuota) sebagai default yang bisa diganti lewat variabel `.env` (`GEMINI_MODEL`)?
3. **Integrasi Fullstack:** Apakah kita bangun dulu endpoint + unit test di `ai_engineer/service/`, lalu kita siapkan prompt integrasinya untuk tim Fullstack (`dev-ray`)?

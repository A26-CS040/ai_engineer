# Rencana Arsitektur Layanan AI — Forecasting & AI Summary (A26-CS040)

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan UMKM Toko Emas Cahaya Alam  
**Lingkup:** Layanan AI Engineer (Forecasting `total_berat` + Kalkulasi *Bottom-Up* Omzet + Gemini AI Summary)  
**Status:** Draft untuk Review (Belum Di-build)

---

## 1. Tujuan Arsitektur

Membangun layanan mikro (*microservice*) berbasis **FastAPI** yang terintegrasi dengan backend **Express.js + PostgreSQL** milik tim Fullstack (`A26-CS040/fullstack`), dengan prinsip desain:

1. **Model-Agnostic Serving:** Layanan API tidak terikat pada satu algoritma tertentu. Baik model linear (`Ridge`/`Lasso` + `StandardScaler` dari Phase 2) maupun *tree-based* (`GradientBoosting` / `LightGBM` dari Phase 1) dibungkus dalam `sklearn.pipeline.Pipeline` atau paket `.joblib` standar, sehingga pembaruan/tuning model cukup mengganti file `.joblib` tanpa mengubah kode API.
2. **Selaras dengan Konvensi Fullstack:** Mengikuti pola yang sudah dipakai tim Fullstack pada `fullstack/ai/app.py` dan `fullstack/backend/src/routes/analitik.js`:
   * Autentikasi menggunakan header `X-API-Key` (`hmac.compare_digest`).
   * Endpoint kesehatan `GET /kesehatan`.
   * *Graceful fallback*: jika layanan AI tidak aktif atau timeout, aplikasi web tetap berjalan normal.
3. **Prioritas Bisnis (Berat Dahulu, Baru Omzet):**
   * Model ML memprediksi **`total_berat` (gram)** terlebih dahulu.
   * **`estimasi_omzet` (Rupiah)** dihitung secara *bottom-up* menggunakan formula:
     `estimasi_omzet = (prediksi_berat_gram * harga_emas_acuan) + estimasi_ongkos`

---

## 2. Diagram Arsitektur Sistem

```mermaid
flowchart LR
    FE["Frontend React
    (Dashboard & Laporan)"] -->|"HTTP / JWT"| BE["Backend Express.js
    (Port 3000)"]
    BE -->|"SQL Query
    (Transaksi, Stok, Pengaturan)"| DB[("PostgreSQL 16
    (Port 5433)")]

    BE -->|"1. POST /analisis/transaksi
    (Timeout 4s, X-API-Key)"| AI_ANOM["AI Anomaly Service
    (Isolation Forest - Sudah Ada)"]
    BE -->|"2. POST /prediksi/berat
    (Timeout 4s, X-API-Key)"| AI_FC["AI Forecasting & Summary Service
    (FastAPI - Akan Dibangun)"]
    BE -->|"3. POST /ringkasan/harian
    (Timeout 12s, X-API-Key)"| AI_FC

    AI_FC -->|"Load saat startup"| MODEL["Artifact Model
    (.joblib: Pipeline + FITUR + Metadata)"]
    AI_FC -->|"Fallback jika model gagal"| NAIVE["Naive Baseline
    (Rata-rata 7 hari / rata7)"]
    AI_FC -->|"HTTPS Prompt"| GEMINI["Google Gemini API
    (gemini-2.5-flash / gemini-2.0-flash)"]
```

### Opsi Penempatan Service FastAPI
Terdapat dua opsi integrasi dengan repositori `fullstack/ai/`:
* **Opsi A (Direkomendasikan — Modular Terpisah di Repo AI Engineer, lalu digabung/di-proxy):** Dikembangkan di repo `ai_engineer` pada port tersendiri (misal `8001` saat lokal, atau digabung ke satu FastAPI `app.py` via `APIRouter` saat deployment final). Memudahkan AI Engineer iterasi tanpa konflik merge dengan Fullstack.
* **Opsi B (Langsung Gabung ke `fullstack/ai/`):** Menambahkan router `/prediksi/*` dan `/ringkasan/*` langsung ke `fullstack/ai/app.py` (port `8000`).

---

## 3. Alur Data & Pemetaan Fitur (19 Fitur Model)

Berdasarkan `notebooks/phase2_lasso_ridge_regression_baseline.ipynb`, model membutuhkan **19 fitur** berurutan (`FITUR`):

| Kelompok | Nama Fitur | Sumber Data di Backend / PostgreSQL |
| :--- | :--- | :--- |
| **Kalender (5)** | `hari_dalam_minggu`, `is_akhir_pekan`, `bulan`, `hari_dalam_bulan`, `minggu_ke` | Dihitung otomatis oleh layanan AI dari `tanggal_target` (`YYYY-MM-DD`), sehingga backend tidak perlu menghitung manual. |
| **Musiman (4)** | `is_ramadan`, `is_pra_lebaran`, `is_hari_lebaran`, `is_akhir_tahun` | Opsional dari request backend; jika tidak dikirim, layanan AI dapat mengisi default berdasarkan kalender/bulan (`is_akhir_tahun = 1` jika bulan 11/12, lainnya `0`). |
| **Harga Emas (1)** | `harga_emas_lag1` | Diambil dari tabel `pengaturan` (`harga_baru` / `harga_lama`) atau histori harga hari H-1. |
| **Historis Pendapatan (3)** | `total_pendapatan_lag1`, `total_pendapatan_lag7`, `total_pendapatan_rata7` | Agregasi tabel `transaksi` (`jenis = 'penjualan'`) untuk H-1, H-7, dan rata-rata H-7 s.d. H-1. |
| **Historis Transaksi (3)** | `jumlah_transaksi_lag1`, `jumlah_transaksi_lag7`, `jumlah_transaksi_rata7` | Jumlah transaksi penjualan pada H-1, H-7, dan rata-rata 7 hari terakhir. |
| **Historis Berat (3)** | `total_berat_lag1`, `total_berat_lag7`, `total_berat_rata7` | Total `berat` penjualan pada H-1, H-7, dan rata-rata 7 hari terakhir. |

> [!TIP]
> **Penyederhanaan untuk Backend Fullstack:**  
> Backend Express.js cukup mengirimkan **riwayat agregat harian (minimal 7 hari terakhir)** atau **ringkasan nilai lag** + `harga_emas_hari_ini`. Layanan FastAPI yang akan menghitung fitur kalender (`hari_dalam_minggu`, `minggu_ke`, dll.) serta merakit vektor 19 fitur secara konsisten.

---

## 4. Strategi Fallback & Keandalan

1. **Model ML Tidak Tersedia / Belum Dilatih:**
   * Jika file `.joblib` belum ada atau gagal dimuat, endpoint `/prediksi/berat` tetap mengembalikan prediksi menggunakan **Naive Fallback** (`total_berat_rata7` dari input historis) dengan flag `sumberPrediksi: "fallback_rata7"` agar UI tidak kosong.
2. **Validasi Output Non-Negatif:**
   * Berat emas terjual tidak mungkin bernilai negatif (`max(0.0, float(prediksi))`).
3. **Gemini API Timeout / Kuota Habis (`POST /ringkasan/harian`):**
   * Jika Gemini API gagal dihubungi atau melebihi batas waktu, layanan AI mengembalikan **ringkasan template deterministik** berbasis angka rekap (tanpa error 500) dengan flag `sumberRingkasan: "template_fallback"`.
4. **Keamanan:**
   * Autentikasi `X-API-Key` wajib di semua endpoint selain `/kesehatan`.
   * Tidak mengirim PII (nama pelanggan/karyawan atau nomor surat emas) ke Gemini API — hanya mengirim angka agregat dan kategori produk.

---

## 5. Rencana Struktur Folder Implementasi (Saat Build Disetujui)

```text
ai_engineer/
├── spec/                          # Dokumen arsitektur & kontrak API (fase review)
├── notebooks/                     # Eksperimen & training model
├── models/                        # Artifact model terlatih (.joblib)
│   └── forecasting_berat.joblib   # Pipeline (Scaler + Model) + FITUR + metadata evaluasi
└── service/                       # Kode layanan FastAPI (akan dibuat setelah spec disetujui)
    ├── .env.example               # AI_API_KEY, GEMINI_API_KEY, MODEL_PATH
    ├── requirements.txt           # fastapi, uvicorn, pydantic, scikit-learn, joblib, google-genai, python-dotenv
    ├── app.py                     # Entrypoint FastAPI & routing
    ├── config.py                  # Load env & validasi API key
    ├── schemas.py                 # Pydantic request/response models
    ├── fitur.py                   # Builder 19 fitur kalender + lag + rolling
    ├── predictor.py               # Loader .joblib, inferensi, & naive fallback
    ├── summarizer.py              # Integrasi Gemini API + template fallback
    └── tests/
        └── test_api.py            # Pengujian otomatis endpoint (pytest / TestClient)
```

# Rencana Arsitektur Layanan AI — Forecasting & AI Summary (A26-CS040)

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan UMKM Toko Emas Cahaya Alam  
**Lingkup:** Layanan AI Engineer (Forecasting `total_berat` + Rentang Error + Kalkulasi *Bottom-Up* Omzet + Gemini AI Summary)  
**Status:** Terimplementasi (Main Quest Forecasting) & Siap Integrasi Fullstack

---

## 1. Tujuan Arsitektur

Membangun layanan mikro (*microservice*) berbasis **FastAPI** yang dapat **digabungkan langsung** ke layanan `ai/` di repositori Fullstack (`A26-CS040/fullstack`) tanpa perlu hosting terpisah, dengan prinsip desain:

1. **Model-Agnostic Serving:** Model terbaik Phase 4 (`RandomForestRegressor` + `TransformedTargetRegressor(log1p/expm1)`) disimpan dalam paket `.joblib` standar (`models/forecasting_berat.joblib`) bersama metadata `fitur` dan `metrik_test_2026`. Pembaruan/tuning model cukup mengganti file `.joblib` tanpa mengubah kode API.
2. **Integrasi Langsung ke `fullstack/ai/` (Tanpa Hosting Terpisah):**
   * Endpoint forecasting dibungkus sebagai `APIRouter` (`service/forecasting_router.py`) sehingga dapat langsung di-`include_router` ke `fullstack/ai/app.py` (port `8000`) bersama endpoint deteksi anomali (`POST /analisis/transaksi`).
   * Autentikasi menggunakan header `X-API-Key` (`hmac.compare_digest`), selaras dengan `fullstack/backend/src/routes/analitik.js`.
3. **Prioritas Bisnis (Berat Dahulu, Rentang Error, Baru Omzet):**
   * Model ML memprediksi **`total_berat` (gram)** terlebih dahulu.
   * **Rentang Prediksi Berbasis Error (`± MAE`):** Karena setiap model prediksi memiliki ketidakpastian, hasil prediksi ditampilkan sebagai **rentang estimasi** menggunakan nilai **MAE** dari metadata `.joblib` (`mae_gram = 2.875 gram`):
     * **Harian:** `[max(0, prediksiBerat - MAE), prediksiBerat + MAE]`
     * **Akumulasi Multi-Hari ($N$ hari):** `[max(0, totalPrediksi - √N × MAE), totalPrediksi + √N × MAE]`
   * **`estimasiOmzet` & `rentangOmzet` (Rupiah)** dihitung secara *bottom-up* dari batas bawah, titik tengah, dan batas atas berat tersebut dikalikan `hargaEmasAcuan` + estimasi ongkos bikin.

---

## 2. Diagram Arsitektur Sistem & Integrasi Fullstack

```mermaid
flowchart LR
    FE["Frontend React
    (Dashboard & Laporan)"] -->|"HTTP / JWT"| BE["Backend Express.js
    (Port 3000)"]
    BE -->|"SQL Query
    (Transaksi, Stok, Pengaturan)"| DB[("PostgreSQL 16
    (Port 5433)")]

    subgraph AI_SVC ["Satu Layanan FastAPI (fullstack/ai - Port 8000)"]
        direction TB
        AI_ANOM["POST /analisis/transaksi
        (Isolation Forest - Sudah Ada)"]
        AI_FC["POST /prediksi/berat
        (forecasting_router.py - Baru)"]
        MODEL["models/forecasting_berat.joblib
        (RF log1p + 20 FITUR + MAE 2.875g)"]
        NAIVE["Naive Fallback
        (rata7 jika model kosong)"]
        AI_FC --> MODEL
        AI_FC -.-> NAIVE
    end

    BE -->|"Timeout 4s, X-API-Key"| AI_ANOM
    BE -->|"Timeout 4s, X-API-Key"| AI_FC
```

---

## 3. Alur Transformasi Input Frontend/Backend → 20 Fitur Model

Backend Express.js **tidak perlu** menghitung fitur kalender atau *one-hot encoding* secara manual. Backend cukup mengirimkan `riwayatHarian` (minimal 7 hari terakhir dari tabel `transaksi`), `tanggalTarget`, dan `hargaEmasAcuan` (dari tabel `pengaturan`), lalu `service/fitur_forecasting.py` otomatis membentuk **20 fitur** sesuai model Phase 4:

| Kelompok | Nama Fitur (20) | Sumber Transformasi Otomatis |
| :--- | :--- | :--- |
| **Kalender (5)** | `is_akhir_pekan`, `bulan`, `hari_dalam_bulan`, `minggu_ke`, `is_akhir_tahun` | Dihitung otomatis dari `tanggalTarget` (`YYYY-MM-DD`). |
| **One-Hot Hari (7)** | `hari_0` s.d. `hari_6` | Dihitung otomatis dari `tanggalTarget.weekday()` (`0=Senin .. 6=Minggu`). |
| **Musiman (1)** | `jarak_ke_lebaran` | Jarak hari absolut terdekat ke kalender Idul Fitri (2024–2030). |
| **Harga Emas (1)** | `harga_emas_lag1` | Diambil dari `hargaEmas` hari H-1 pada `riwayatHarian` (fallback ke `hargaEmasAcuan`). |
| **Historis Transaksi (3)** | `jumlah_transaksi_lag1`, `jumlah_transaksi_lag7`, `jumlah_transaksi_rata7` | Dihitung otomatis dari `riwayatHarian` setelah diurutkan berdasarkan `tanggal`. |
| **Historis Berat (3)** | `total_berat_lag1`, `total_berat_lag7`, `total_berat_rata7` | Dihitung otomatis dari `riwayatHarian` setelah diurutkan berdasarkan `tanggal`. |

---

## 4. Strategi Fallback & Keandalan

1. **Model ML Tidak Tersedia:** Jika `.joblib` gagal dimuat, endpoint `/prediksi/berat` otomatis memakai **Naive Fallback** (`total_berat_rata7`) dengan `sumberPrediksi: "fallback_rata7"`, serta tetap menghitung rentang error menggunakan MAE default (`2.875 gram`).
2. **Batas Bawah Non-Negatif:** Baik titik prediksi maupun batas bawah `rentangBerat.min` di-clamp minimal `0.0`.
3. **Keamanan:** Wajib header `X-API-Key` pada `/prediksi/berat`; tanpa mengirim data PII pelanggan/nomor surat.

---

## 5. Struktur Folder Implementasi

```text
ai_engineer/
├── spec/                          # Dokumen arsitektur & kontrak API + panduan integrasi FS
├── notebooks/                     # Eksperimen & training (Phase 0 s.d. Phase 4)
├── models/
│   └── forecasting_berat.joblib   # Model terbaik Phase 4 (RF log1p + 20 FITUR + MAE 2.875g)
└── service/                       # Layanan FastAPI modular (siap gabung ke fullstack/ai/)
    ├── .env.example
    ├── requirements.txt
    ├── app.py                     # Entrypoint mandiri (port 8001)
    ├── config.py                  # Config & resolver path .joblib
    ├── schemas_forecasting.py     # Pydantic schemas + rentangBerat/rentangOmzet
    ├── fitur_forecasting.py       # Transformasi payload FS/BE -> 20 fitur model
    ├── forecasting_router.py      # APIRouter POST /prediksi/berat (drop-in ke fullstack/ai)
    ├── latih_forecasting.py       # Skrip reproduksi training & export .joblib
    └── tests/
        └── test_api.py            # Pengujian otomatis endpoint & transformasi fitur
```

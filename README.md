# AI Engineer — Forecasting Penjualan Emas (A26-CS040)

Repositori komponen **Next-Gen AI Engineer** untuk proyek Capstone **Asah 2026** (led by Dicoding, supported by GoTo), Tim **A26-CS040** — **Digitalisasi Sistem Pencatatan Keuangan Berbasis Web pada UMKM Toko Emas Cahaya Alam**.

---

## 1. Permasalahan yang Diselesaikan oleh Model

Toko Emas Cahaya Alam sebelumnya mencatat seluruh transaksi penjualan, *buyback*, arus kas, dan stok barang secara manual di buku catatan. Sistem manual ini menimbulkan kendala kritis:
- Risiko ketidaksesuaian catatan buku dengan berat fisik emas di brankas, hingga pernah terjadi kehilangan perhiasan berukuran kecil yang sulit dilacak.
- Pemilik toko (*owner*) kesulitan memperkirakan kebutuhan stok harian (*restock*) maupun proyeksi omzet jangka pendek karena harga emas berfluktuasi setiap hari.

**Solusi AI Engineer (Prioritas Bisnis: Berat Dahulu, Baru Omzet):**
1. **Memprediksi Total Berat Emas Terjual Harian (`total_berat`, satuan gram):** Berat fisik mencerminkan permintaan riil pelanggan (*real consumer demand*) tanpa terdistorsi naik-turunnya harga emas dunia, serta langsung menjawab kebutuhan audit & *restock* brankas toko.
2. **Menghitung Estimasi Omzet (*Bottom-Up*):** Hasil prediksi berat dikalikan harga acuan emas harian toko ditambah estimasi ongkos pembuatan:
   $$\text{Estimasi Omzet} = (\text{Prediksi Berat (gram)} \times \text{Harga Emas Acuan}) + (\text{Prediksi Berat} \times \text{Rasio Barang Baru} \times \text{Ongkos Bikin/gram})$$

---

## 2. Sumber Data, Library, dan Teknologi

| Komponen | Sumber / Versi | Keterangan |
| :--- | :--- | :--- |
| **Dataset Sintetis** | Tim Data Science `A26-CS040/data_science` | Data transaksi sintetis 3 tahun (1 Jan 2024 – 31 Des 2026, 8.339 transaksi bersih / 1.096 hari) dengan struktur mengacu pada surat emas UMKM mitra. |
| **Dataset Hasil FE** | `dataset/dummy_3y_ae_feature_engineering/` | Train: 724 hari (2024–2025) \| Test: 365 hari (2026), 20 fitur. |
| **Machine Learning** | `scikit-learn`, `lightgbm`, `xgboost`, `joblib` | Pelatihan, transformasi target, evaluasi, dan serialisasi model. |
| **Data & Visualisasi** | `numpy`, `pandas`, `matplotlib`, `seaborn` | Pengolahan fitur tabular/deret waktu dan analisis notebook. |
| **REST API Serving** | `fastapi`, `uvicorn`, `pydantic`, `python-dotenv` | Serving endpoint `/kesehatan` & `/prediksi/berat` beserta dokumentasi OpenAPI (`/docs`). |

---

## 3. Tahapan Preprocessing & Peningkatan Kinerja Model

1. **Time-Based Split (Tanpa Kebocoran Waktu):** Data dibagi berurutan waktu — latih **2024–2025 (724 hari)** dan uji *hold-out* **2026 (365 hari)**.
2. **Feature Engineering (Phase 3 — `notebooks/phase3_feature_engineering.ipynb`):**
   - Menambahkan fitur kontinu **`jarak_ke_lebaran`** (menggantikan 3 flag biner Ramadan/Lebaran).
   - Mengubah `hari_dalam_minggu` menjadi **one-hot encoding** (`hari_0` s.d. `hari_6`).
   - Menghapus fitur multikolinearitas tinggi (`total_pendapatan_lag1`, `_lag7`, `_rata7` yang berkorelasi ~0,99 dengan `total_berat_*`).
   - Mempertahankan fitur historis bebas bocor data (`total_berat_lag1`, `_lag7`, `_rata7`, `jumlah_transaksi_lag1`, `_lag7`, `_rata7`, `harga_emas_lag1`).
3. **Transformasi Target & Penyetelan Regularisasi (Phase 4 — `notebooks/phase4_model_comparison_fe.ipynb`):**
   - Menerapkan transformasi **`log1p` → `expm1`** (`TransformedTargetRegressor`) sesuai temuan Phase 3 untuk meredam pengaruh lonjakan hari ekstrem.
   - Membatasi kedalaman pohon dan menambahkan regularisasi L1/L2 agar model tahan *noise* pada 724 baris data latih.
   - **Pengaruh:** WAPE **XGBoost** turun dari `26,49%` → `24,74%`, **LightGBM** turun dari `25,29%` → `24,78%`, dan **Random Forest** turun dari `24,78%` → **`24,64%`**.

---

## 4. Perbandingan Model & Pemilihan Model Terbaik (Test Set 2026)

Evaluasi dilakukan pada **365 hari data uji (tahun 2026)** dengan metrik seragam (**MAE, RMSE, MAPE, WAPE, $R^2$**) terhadap **Baseline DS (`24,91%` WAPE)**:

| Peringkat | Model | Kategori | MAE (gram) | RMSE (gram) | MAPE (%) | WAPE (%) | $R^2$ |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | **Random Forest (`log1p`)** | List 2 (Bagging) | **2.875** | 3.594 | 25.87 | **24.64** | -0.0092 |
| **2** | **XGBoost (`log1p`)** | List 1 (Boosting) | 2.887 | 3.633 | **25.65** | **24.74** | -0.0309 |
| **3** | **LightGBM (`log1p`)** | List 1 (Boosting) | 2.891 | 3.630 | 25.95 | **24.78** | -0.0293 |
| 4 | Naive Rata-rata Train *(Baseline DS)* | List 3 (Baseline) | 2.906 | **3.586** | 27.39 | 24.91 | **-0.0045** |
| 5 | Lasso Regression (`log1p`, `alpha=0.01`) | List 2 (Linear) | 2.926 | 3.695 | 25.96 | 25.08 | -0.0669 |
| 6 | Moving Average 7 Hari (`rata7`) | List 3 (Baseline) | 3.067 | 3.763 | 29.07 | 26.28 | -0.1063 |
| 7 | Ridge Regression (`log1p`, `alpha=1.0`) | List 2 (Linear) | 3.127 | 3.971 | 26.84 | 26.80 | -0.2322 |
| 8 | Naive Lag-1 (kemarin) | List 3 (Baseline) | 4.043 | 4.955 | 37.88 | 34.65 | -0.9184 |

**Alasan Pemilihan Model Terbaik:**
- **`RandomForestRegressor` (`log1p`)** dipilih dan disimpan ke `models/forecasting_berat.joblib` karena memperoleh **MAE terendah (`2,875 gram`)** dan **WAPE terendah (`24,64%`)**, mengalahkan Baseline DS (`24,91%`) serta unggul pada *sanity check* **Bottom-Up Omzet** (MAE `Rp 5.592.083`, WAPE `24,75%`).
- Secara arsitektural, *bagging* pada 300 pohon independen terbukti paling stabil terhadap variabilitas transaksi harian toko emas pada ukuran dataset 724 baris.

---

## 5. Cara Menjalankan REST API & Integrasi dengan Fullstack

### Struktur Folder
```text
├── brief/          # Dokumen project plan & checklist requirement
├── dataset/        # Dataset sintetis 1y, 3y, dan hasil feature engineering
├── models/         # Artifact model terlatih (forecasting_berat.joblib)
├── notebooks/      # Eksperimen Phase 0 s.d. Phase 4
├── notes/          # Catatan teknis & sinkronisasi tim FS/DS
├── spec/           # Rencana arsitektur & kontrak API (spec/api-spec.md)
└── service/        # Layanan FastAPI modular (app.py, forecasting_router.py, fitur_forecasting.py)
```

### Menjalankan Secara Lokal (Mandiri)
```bash
cd service
pip install -r requirements.txt
copy .env.example .env   # isi AI_API_KEY minimal 16 karakter
uvicorn app:app --host 127.0.0.1 --port 8001
```
- **Dokumentasi Interaktif (Swagger / OpenAPI):** `http://127.0.0.1:8001/docs`
- **Health Check:** `GET /kesehatan`
- **Prediksi Berat & Omzet (1–7 hari):** `POST /prediksi/berat` (header `X-API-Key`)

### Pengujian Otomatis
```bash
python service/tests/test_api.py
```

### Integrasi Langsung ke `A26-CS040/fullstack` (Tanpa Hosting Terpisah)
Salin `service/config.py`, `service/schemas_forecasting.py`, `service/fitur_forecasting.py`, `service/forecasting_router.py`, dan `models/forecasting_berat.joblib` ke folder `ai/` pada repositori Fullstack, lalu daftarkan `app.include_router(forecasting_router)` di `ai/app.py`.

# Ringkasan Progres & Handoff AI Engineer (A26-CS040)

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan Berbasis Web pada UMKM Toko Emas Cahaya Alam  
**Repositori:** `https://github.com/A26-CS040/ai_engineer` (Branch: `main`, Commit terakhir: `c30a4fb`)  
**Tanggal Pembaruan:** 9 Desember 2026  
**Tujuan Dokumen:** Ringkasan lengkap pekerjaan yang sudah diselesaikan, keputusan arsitektur, hasil metrik, dan langkah selanjutnya sebagai *handoff* untuk mengantisipasi *weekly limit*.

---

## 1. Ringkasan Pekerjaan yang Sudah Selesai

### A. Setup Repositori & Dokumentasi Proyek
* **Inisialisasi Repo Lokal & Remote:** Workspace dihubungkan ke `https://github.com/A26-CS040/ai_engineer.git` (`origin/main`).
* **Perapian Dokumen Project Plan:** [brief/project-plan-A26-CS040.md](project-plan-A26-CS040.md) dibersihkan dari indeks sitasi `[...]` yang tidak diperlukan.
* **Checklist Requirement (`tech-stack-genAI.md`):** [brief/tech-stack-genAI.md](tech-stack-genAI.md) diubah ke format *checkbox bullets* (`6/7` item Main Quest sudah `[x]`, tersisa 1 item Generative AI).
* **Dokumentasi Utama (`README.md`):** [README.md](../README.md) sudah ditulis lengkap mencakup masalah bisnis, sumber dataset/library/API, tahapan preprocessing & *feature engineering*, tabel perbandingan 8 model, alasan pemilihan model terbaik, serta panduan menjalankan dan mengintegrasikan layanan FastAPI.

### B. Keputusan Strategi & Sinkronisasi Tim (Folder `notes/`)
* **Prioritas Pemodelan ([notes/ai-engineering-notes.md](../notes/ai-engineering-notes.md)):**
  * Disepakati bahwa **prediksi berat fisik (`total_berat`, gram)** adalah prioritas utama (menjawab masalah kehilangan/selisih stok fisik & menghindari distorsi harga emas dunia).
  * Omzet dihitung secara **bottom-up**: `(prediksi_berat * harga_emas_acuan) + (prediksi_berat * rasio_barang_baru * ongkos_bikin_per_gram)`.
* **Pemantauan Repo Tim Fullstack & Data Science ([notes/team-progress-fs-ds.md](../notes/team-progress-fs-ds.md)):**
  * **Tim DS (`A26-CS040/data_science`, per 5 Des 2026):** Dataset diperluas menjadi 3 tahun (2024–2026, 1.096 hari / 8.339 transaksi bersih), split 724 hari train (2024–2025) & 365 hari test (2026), WAPE baseline acuan `total_berat` = **24,91%**, serta menambahkan dashboard Streamlit `GoldTrack` dengan tab `Prediksi` 7 hari ke depan.
  * **Tim FS (`A26-CS040/fullstack`, per 2 Des 2026):** MVP React 19 + Express 5 + PostgreSQL 16 sudah berjalan, serta memiliki kerangka `ai/app.py` (FastAPI + Isolation Forest untuk deteksi anomali `POST /analisis/transaksi` pada port `8000` dengan `X-API-Key`).

### C. Eksperimen, Pemodelan & Model Terbaik (Folder `notebooks/` & `models/`)
* **Phase 4 Notebook ([notebooks/phase4_model_comparison_fe.ipynb](../notebooks/phase4_model_comparison_fe.ipynb)):**
  * Dilatih pada dataset hasil *feature engineering* Phase 3 ([dataset/dummy_3y_ae_feature_engineering/](../dataset/dummy_3y_ae_feature_engineering/)) yang berisi **20 fitur** (`jarak_ke_lebaran`, *one-hot* `hari_0..hari_6`, penghapusan multikolinearitas `total_pendapatan_lag*`).
  * Menerapkan parameter kunci Phase 3: **transformasi target `log1p` → `expm1`** (`TransformedTargetRegressor`) + regularisasi ringan.
  * **Hasil Perbandingan pada Test Set 2026 (365 hari):**
    1. **Random Forest (`log1p`)** — **MAE: `2.875 gram` | WAPE: `24.64%` | MAPE: `25.87%`** *(Terbaik, mengalahkan Baseline DS 24.91%)*
    2. **XGBoost (`log1p`)** — MAE: `2.887 gram` | WAPE: `24.74%` | MAPE: `25.65%`
    3. **LightGBM (`log1p`)** — MAE: `2.891 gram` | WAPE: `24.78%` | MAPE: `25.95%`
    4. Naive Rata-rata Train *(Baseline DS)* — MAE: `2.906 gram` | WAPE: `24.91%`
    5. Lasso (`log1p`, `alpha=0.01`), Moving Average 7 Hari (`rata7`), Ridge (`log1p`, `alpha=1.0`), Naive Lag-1.
  * **Sanity Check Bottom-Up Omzet:** MAE `Rp 5.592.083`, WAPE `24.75%`.
* **Artifact Model Tersimpan:** [models/forecasting_berat.joblib](../models/forecasting_berat.joblib) (dibuat oleh [service/latih_forecasting.py](../service/latih_forecasting.py), versi `rf-log1p-v1`).

### D. Spesifikasi Arsitektur, Kontrak API & Layanan FastAPI (Folder `spec/` & `service/`)
* **Dokumen Arsitektur & Kontrak API:**
  * [spec/architecture-plan.md](../spec/architecture-plan.md) & [spec/api-spec.md](../spec/api-spec.md) (`v1.1`) sudah disusun, mencakup **prediksi rentang berbasis error (`± MAE` = `± 2.88 gram`, skala $\sqrt{N} \times \text{MAE}$ untuk akumulasi multi-hari)** dan **Panduan + Prompt Siap Pakai untuk Integrasi Tim Fullstack**.
* **Layanan FastAPI Modular (`service/`):**
  * [service/app.py](../service/app.py) — Entrypoint FastAPI + Swagger `/docs` + `GET /kesehatan`.
  * [service/forecasting_router.py](../service/forecasting_router.py) — `APIRouter` siap *drop-in* ke `fullstack/ai/app.py` (tanpa hosting terpisah) untuk `POST /prediksi/berat` (auth `X-API-Key`, *multi-day* 1–7 hari, `rentangBerat`, `rentangOmzet`, *fallback* ke `fallback_rata7`).
  * [service/fitur_forecasting.py](../service/fitur_forecasting.py) — Transformasi otomatis payload `riwayatHarian` (minimal 7 hari) + `tanggalTarget` + `hargaEmasAcuan` menjadi **20 fitur model**.
  * [service/schemas_forecasting.py](../service/schemas_forecasting.py) — Skema Pydantic v2 + pengurutan otomatis `riwayatHarian`.
  * [service/tests/test_api.py](../service/tests/test_api.py) — **6/6 pengujian otomatis LULUS** (`test_kesehatan_model_siap`, `test_prediksi_auth_ditolak`, `test_prediksi_satu_hari_dan_bottom_up`, `test_prediksi_multi_hari_7_hari`, `test_prediksi_input_kurang_7_hari_ditolak`, `test_fallback_naive_jika_model_kosong`).

---

## 2. Status Main Quest & Pekerjaan yang Tersisa (Next Steps)

Berdasarkan [brief/tech-stack-genAI.md](tech-stack-genAI.md), **seluruh komponen non-GenAI pada Main Quest sudah selesai dan terverifikasi**. Pekerjaan berikutnya untuk sesi selanjutnya:

1. **Implementasi Fitur Generative AI (1 poin tersisa di Main Quest):**
   * Bangun modul `summarizer.py` + endpoint `POST /ringkasan/harian` menggunakan **Google Gemini API** (dengan *structured prompt template* berbahasa Indonesia untuk *owner* dan *template fallback* jika kuota/jaringan bermasalah).
   * Update `GET /kesehatan` agar `geminiSiap` bernilai `true` saat `GEMINI_API_KEY` aktif.
   * Tambahkan unit test untuk endpoint `/ringkasan/harian` (mock Gemini + fallback test).
2. **Integrasi End-to-End ke Repositori `A26-CS040/fullstack`:**
   * Koordinasikan dengan tim Fullstack menggunakan panduan & prompt di bagian akhir [spec/api-spec.md](../spec/api-spec.md) agar `service/` dan `models/forecasting_berat.joblib` digabung ke `fullstack/ai/` (port `8000`).
3. **Finalisasi Checklist & README:**
   * Centang sisa item Generative AI pada [brief/tech-stack-genAI.md](tech-stack-genAI.md) dan perbarui [README.md](../README.md) setelah endpoint Gemini AI Summary selesai dibangun.

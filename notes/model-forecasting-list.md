# Pemilihan Model — Forecasting Total Berat Emas Terjual (Gram)

**Proyek:** A26-CS040 — Digitalisasi Sistem Pencatatan Keuangan UMKM Toko Emas Cahaya Alam
**Fokus model:** Prediksi `total_berat` (gram terjual harian)

---

## 1. Referensi Data

Berikut karakteristik data latih (`fitur_harian_train.csv`) dan data uji (`fitur_harian_test.csv`) yang sudah diserahkan tim DS.

### 1.1 Ukuran & Rentang Data

| Dataset | Jumlah Baris | Rentang Tanggal | Jumlah Kolom |
| :--- | :---: | :--- | :---: |
| Train | 285 | 2026-01-08 → 2026-10-19 (~9,5 bulan) | 27 |
| Test | 73 | 2026-10-20 → 2026-12-31 (~2,5 bulan) | 27 |

**Catatan:**
- Data **hanya mencakup satu periode ~1 tahun** (Januari–Desember 2026), bukan multi-tahun. Artinya pola *yearly seasonality* (misal "setiap Januari selalu naik") **tidak bisa dipelajari dari data berulang**, karena tidak ada histori tahun sebelumnya untuk dibandingkan.
- Sebagai gantinya, pola musiman bisnis (Ramadan, pra-lebaran, hari lebaran, panen, tahun ajaran baru, akhir tahun) **sudah di-encode eksplisit** sebagai kolom biner (`is_ramadan`, `is_pra_lebaran`, dll). 
- Tidak ada missing value pada data train .

### 1.2 Contoh Baris Data (Train)

| tanggal | jumlah_transaksi | total_pendapatan | total_berat | harga_emas | jumlah_barang_baru | total_ongkos | kategori_terlaris | hari_dalam_minggu | is_akhir_pekan | bulan | hari_dalam_bulan | minggu_ke | is_awal_tahun | is_ramadan | is_pra_lebaran | is_hari_lebaran | is_panen | is_tahun_ajaran_baru | is_akhir_tahun | total_pendapatan_lag1 | total_pendapatan_lag7 | total_pendapatan_rata7 | jumlah_transaksi_lag1 | jumlah_transaksi_lag7 | jumlah_transaksi_rata7 | harga_emas_lag1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-01-08 | 11 | 42973500 | 22.75 | 1874000.0 | 5 | 340000 | anting | 3 | 0 | 1 | 8 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 30979050.0 | 33830250.0 | 33715207.14285714 | 12.0 | 12.0 | 11.857142857142858 | 1877000.0 |
| 2026-01-09 | 13 | 38932900 | 20.7 | 1872000.0 | 5 | 182500 | cincin | 4 | 0 | 1 | 9 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 42973500.0 | 23308950.0 | 35021385.71428572 | 11.0 | 10.0 | 11.714285714285714 | 1874000.0 |
| 2026-01-10 | 13 | 39054300 | 20.7 | 1874000.0 | 6 | 262500 | cincin | 5 | 1 | 1 | 10 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 38932900.0 | 50135000.0 | 37253378.571428575 | 13.0 | 17.0 | 12.142857142857142 | 1872000.0 |

### 1.3 Statistik Target (`total_berat`, satuan gram)

| Statistik | Nilai |
| :--- | :---: |
| Rata-rata | 18,99 gram/hari |
| Std. Deviasi | 5,00 gram |
| Min | 6,00 gram |
| Max | 35,05 gram |

Variasi harian cukup moderat (CV ≈ 26%), tidak terlalu liar — cocok untuk pendekatan regresi berbasis fitur lag/rolling tanpa perlu model yang sangat kompleks.

### 1.4 Distribusi Kategori Terlaris (fitur kategorikal)

| Kategori | Jumlah Hari Terlaris |
| :--- | :---: |
| Cincin | 85 |
| Gelang | 60 |
| Liontin | 53 |
| Anting | 50 |
| Kalung | 37 |

### 1.5 Implikasi Data terhadap Pemilihan Model

1. **285 baris train adalah dataset kecil-menengah** → model yang membutuhkan data besar (deep learning, model attention berat) berisiko overfit atau tidak stabil.
2. **Fitur lag & rolling sudah di-engineer manual** (`_lag1`, `_lag7`, `_rata7`) → ini adalah sinyal kuat bahwa pendekatan **tabular regression** (bukan time-series native seperti ARIMA/Prophet) adalah arah yang paling selaras dengan struktur data yang sudah disiapkan tim DS.
3. **Tidak ada seasonality tahunan untuk dipelajari**, hanya seasonality musiman yang sudah di-flag manual → mengurangi keunggulan utama Prophet (auto-detect seasonality), karena informasi itu sudah tersedia sebagai fitur eksplisit.
4. **Split train/test sudah berbasis waktu (time-based split)**, bukan random split → evaluasi harus tetap menghormati urutan waktu ini (tidak boleh di-shuffle ulang).

---

## 2. Prioritas Model

Berikut urutan prioritas model yang direkomendasikan untuk prediksi `total_berat`, beserta alasan di tiap level.

### 🥇 Prioritas 1: Gradient Boosting Tree — LightGBM / XGBoost

**Mengapa jadi prioritas utama:**
- **Selaras langsung dengan struktur data.** Fitur `_lag1`, `_lag7`, `_rata7` dirancang persis untuk dikonsumsi model tabular seperti ini — model tree tidak perlu belajar pola temporal sendiri karena sudah "disuapi" lewat fitur.
- **Robust untuk data 285 baris.** Tree-based boosting dikenal tetap memberi hasil kompetitif di dataset kecil-menengah, tanpa butuh ribuan baris seperti kebanyakan model neural.
- **Menangani fitur campuran dengan baik**: numerik (`harga_emas`, lag/rolling), biner (`is_ramadan`, `is_akhir_pekan`), dan kategorikal (`kategori_terlaris`) bisa digabung dalam satu model tanpa preprocessing rumit (LightGBM/CatBoost bahkan mendukung kategorikal native).
- **Cepat dilatih di CPU lokal/Colab**, tidak membutuhkan biaya komputasi yang besar.
- **Mudah diserialisasi** (`.joblib`/`.pkl`) dan di-serve lewat FastAPI sesuai rencana arsitektur proyek.
- **Interpretability tersedia** lewat feature importance — berguna untuk menjelaskan ke owner toko fitur apa yang paling memengaruhi prediksi gram terjual (misal: apakah `is_ramadan` atau `harga_emas_lag1` lebih dominan).

**Catatan teknis:**
- Karena split train/test berbasis waktu, gunakan validasi dengan skema **time-series split** (bukan k-fold acak) saat tuning hyperparameter di dalam train set.
- LightGBM umumnya lebih cepat dan sedikit lebih baik untuk dataset kecil dibanding XGBoost versi default; CatBoost jadi alternatif kuat kalau ingin memanfaatkan `kategori_terlaris` tanpa one-hot encoding manual.

---

### 🥈 Prioritas 2: Model Linear/Regresi sebagai Pembanding — Ridge/Lasso Regression atau Random Forest

**Mengapa jadi prioritas kedua (pembanding, bukan model utama):**
- Requirement proyek meminta **minimal 2 model dibandingkan** pada metrik evaluasi yang sama (MAE, RMSE, MAPE) — jadi ini wajib ada sebagai pembanding terhadap model Prioritas 1.
- **Random Forest** adalah pilihan pembanding yang masuk akal: sama-sama tree-based tapi dengan mekanisme ensembling berbeda (bagging vs boosting), sehingga perbandingan punya makna ("apakah boosting benar-benar lebih baik dari bagging di data ini?").
- **Ridge/Lasso Regression** sebagai alternatif jika ingin pembanding yang lebih sederhana dan cepat — berguna untuk mengecek apakah hubungan fitur-target cukup linear, atau memang perlu model non-linear seperti boosting tree.
- Baik dipakai juga sebagai **sanity check**: jika LightGBM tidak jauh lebih baik dari Random Forest/Ridge, berarti mungkin fitur yang ada sudah cukup informatif tanpa perlu kompleksitas tambahan.

---

### 🥉 Prioritas 3 (Opsional/Fallback): Baseline Naif — Moving Average / Lag-based

**Mengapa tetap perlu meski bukan model "utama":**
- Disebutkan di catatan sebagai **rencana cadangan** jika model kompleks tidak stabil performanya saat demo.
- Berfungsi sebagai **lower bound** — model manapun yang dipilih harus mengalahkan baseline ini (misal prediksi = `total_berat` hari sebelumnya, atau rata-rata 7 hari terakhir) untuk membuktikan model ML benar-benar memberi nilai tambah.
- Implementasinya sangat ringan (tidak perlu training), jadi tidak menambah beban waktu signifikan.

---

### Prioritas Rendah: Prophet, NeuralProphet, Model Deep Learning (LSTM/TFT/N-BEATS)

**Mengapa prioritasnya rendah:**
- **Prophet/NeuralProphet**: keunggulan utamanya (auto-detect seasonality & holiday effect) kurang relevan di sini karena seasonality bisnis sudah di-flag manual sebagai fitur (`is_ramadan`, dst). Prophet juga didesain untuk satu series univariat — memanfaatkan banyak fitur eksogen seperti `harga_emas`, lag, dan kategori kurang natural dibanding pendekatan tabular.
- **Model deep learning (LSTM, N-BEATS, TFT)**: dengan hanya 285 baris data, risiko overfitting tinggi dan hasil cenderung tidak stabil dibanding tree-based model. 

---

## 3. Ringkasan Prioritas

| Prioritas | Model | Peran |
| :---: | :--- | :--- |
| 1 | LightGBM / XGBoost | Model utama |
| 2 | Random Forest (atau Ridge/Lasso) | Pembanding wajib (requirement: min. 2 model) |
| 3 | Moving Average / Naive Lag | Baseline & fallback demo |
| Prioritas Rendah | Prophet, NeuralProphet, LSTM/TFT/N-BEATS | Dipertimbangkan, tidak dipilih — didokumentasikan sebagai alasan keputusan |

---

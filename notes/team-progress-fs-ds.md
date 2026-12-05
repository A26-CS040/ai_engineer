# Catatan Perkembangan Tim Fullstack & Data Science (A26-CS040)

**Sumber Referensi (Dibaca Langsung dari GitHub tanpa menyalin repo):**
* **Fullstack:** `https://github.com/A26-CS040/fullstack` (commit terakhir: `0c9e661`, 2 Desember 2026)
* **Data Science:** `https://github.com/A26-CS040/data_science` (commit terakhir: `9c9e5f6`, 5 Desember 2026)

**Tanggal Pencatatan:** 5 Desember 2026 *(Pembaruan dari catatan 3 Desember 2026)*

---

## 1. Ringkasan Aktivitas Tim Data Science (`A26-CS040/data_science`)

Tim Data Science (Muhammad Rafi Danendra Putra & Arsila Ainun Fadilah) telah menyelesaikan tahap **Data Wrangling, EDA, Data Preparation**, serta baru saja menambahkan **Dashboard Interaktif Streamlit (`GoldTrack`)** per **5 Desember 2026**.

### A. Pembaruan Terbaru (Update 5 Des 2026): Dashboard Streamlit `GoldTrack`
Tim DS menambahkan aplikasi dashboard berbasis **Streamlit + Plotly** di folder `dashboard/app.py` (dilengkapi `.streamlit/config.toml`, `requirements.txt`, dan `.devcontainer/devcontainer.json`):
* **6 Tab Utama di `GoldTrack` (`dashboard/app.py`):**
  1. `Ringkasan` — Tren pendapatan, komposisi jenis emas (lama vs baru), distribusi nilai transaksi, ringkasan periode.
  2. `Pola Penjualan` — Pola penjualan berdasarkan waktu (harian/mingguan/bulanan).
  3. `Produk` — Kontribusi kategori barang, 10 produk dengan transaksi terbanyak, perbandingan barang lama dan baru.
  4. `Harga Emas` — Pergerakan harga emas dan korelasinya dengan aktivitas penjualan.
  5. `Prediksi` — Menampilkan **Prediksi 7 Hari ke Depan** (`2027-01-01` s.d. `2027-01-07`) yang dibaca dari file statis `dashboard/data/prediksi_7_hari.csv` (kolom: `tanggal`, `total_pendapatan`, `jumlah_transaksi`, `total_berat`).
  6. `Data` — Ringkasan dataset, pemeriksaan data mentah & bersih, informasi fitur model, dan pratinjau data transaksi.

> [!NOTE]
> `dashboard/data/prediksi_7_hari.csv` di repo DS saat ini masih berupa **file CSV statis** (`2027-01-01` s.d. `2027-01-07`) untuk keperluan tampilan tab `Prediksi` di dashboard Streamlit, bukan dari endpoint FastAPI live.

### B. Ringkasan Dataset (Update 30 Nov 2026 — Tetap Berlaku)
* **Rentang Periode:** 1 Januari 2024 – 31 Desember 2026 (**1.096 hari**).
* **Data Transaksi:** 8.362 transaksi mentah → **8.339 transaksi bersih** (`transaksi_bersih.csv`, 10 kolom) setelah menghapus 23 duplikat.
* **Rincian Data:**
  * Rata-rata 7,6 transaksi/hari.
  * 21 nama barang dalam 5 kategori (`cincin`, `gelang`, `kalung`, `anting`, `liontin`).
  * 6.223 transaksi `barang lama` dan 2.116 transaksi `barang baru`.
* **Pembagian Train/Test Berbasis Waktu:**
  * **Train (`fitur_harian_train.csv`):** 724 hari (8 Jan 2024 – 31 Des 2025).
  * **Test (`fitur_harian_test.csv`):** 365 hari (1 Jan 2026 – 31 Des 2026).

### C. Fitur Forecasting & Baseline Acuan (Metrik WAPE % pada Test Set 2026)
* **Target Harian:** `total_berat`, `total_pendapatan`, `jumlah_transaksi`.
* **19 Kolom Fitur:** Kalender (`hari_dalam_minggu`, `is_akhir_pekan`, `bulan`, `hari_dalam_bulan`, `minggu_ke`), penanda musiman (`is_ramadan`, `is_pra_lebaran`, `is_hari_lebaran`, `is_akhir_tahun`), `harga_emas_lag1`, serta `lag1`, `lag7`, `rata7` untuk ketiga target.

| Target | Rata-rata Data Latih | Rata-rata 7 Hari Terakhir | Rata-rata per Hari dalam Seminggu |
| :--- | :---: | :---: | :---: |
| **`total_berat`** | **24,91%** | 26,28% | 25,63% |
| `total_pendapatan` | **25,99%** | 26,33% | 26,67% |
| `jumlah_transaksi` | 16,25% | **15,64%** | 16,30% |

---

## 2. Ringkasan Aktivitas Tim Fullstack (`A26-CS040/fullstack`)

*(Tidak ada commit baru sejak 2 Desember 2026 `0c9e661`.)*

Tim Fullstack (Hazim Alfaris & Ray Edison Salvator Sihombing) telah membangun **MVP aplikasi web pembukuan digital** yang sudah berjalan end-to-end dengan arsitektur *client-server*, database PostgreSQL, fitur cek fisik harian, serta integrasi awal ke layanan AI deteksi anomali.

### A. Tech Stack & Struktur Aplikasi
* **Frontend (`frontend/`):** React 19, Vite 8, Tailwind CSS v4, React Router v7, Recharts, Lucide React.
  * Halaman tersedia: `Landing`, `Masuk` (login), `Dashboard`, `Transaksi`, `CatatTransaksi`, `Stok`, `CekFisik`, `Riwayat`, `Laporan`, `Pengaturan`.
  * Mendukung peran `owner` (akses penuh) dan `karyawan` (input transaksi & lihat laporan), serta mode terang/malam.
* **Backend (`backend/`):** Node.js, Express 5, PostgreSQL 16 (via Docker port `5433`), autentikasi JWT + `bcryptjs`.
  * **Skema Database (`schema.sql` & migrasi):**
    * `pengguna`, `pengaturan` (harga baru/lama, potongan buyback, ongkos bikin, saldo awal), `stok` (kode otomatis `CA-0001`, status `tersedia`/`terjual`, sumber `pabrik`/`buyback`), `transaksi`, `log_aktivitas`, dan `cek_fisik` (rekonsiliasi kas & stok fisik harian dalam item dan gram).
  * **Endpoint API (`/api/*`):**
    * `/kesehatan`, `/auth/masuk`, `/auth/saya`
    * `/pengaturan`, `/stok`, `/transaksi` (`/penjualan`, `/buyback`, `/kas`)
    * `/rekap` (`/arus-kas`), `/cek-fisik`, `/log`, `/demo`
    * `/analitik/transaksi` (khusus `owner`)

### B. Integrasi AI yang Sudah Ada di Repo Fullstack (`ai/` & `analitik.js`)
Tim Fullstack sudah menyiapkan **kerangka layanan FastAPI + Isolation Forest** untuk **deteksi anomali transaksi** di folder `ai/`:
* **Endpoint FastAPI (`ai/app.py`):**
  * `GET /kesehatan` → status kesiapan model.
  * `POST /analisis/transaksi` (dilindungi header `X-API-Key`) → menerima `{ pengaturan, transaksi[] }` dan mengembalikan `skor` serta flag `anomali` (`IsolationForest`).
* **7 Fitur Anomali (`ai/fitur.py`):** `is_buyback`, `rasio_harga`, `rasio_potongan`, `rasio_potongan_tambahan`, `rasio_selisih_berat`, `log_berat`, `log_total`.
* **Integrasi di Backend (`backend/src/routes/analitik.js`):**
  * Backend memanggil `AI_URL/analisis/transaksi` dengan **timeout 4 detik**.
  * **Graceful Fallback:** Jika layanan AI mati/belum dikonfigurasi, sistem tidak crash dan tetap menjalankan deteksi anomali berbasis aturan (`utils/aturanAnomali.js`: cek deviasi harga >5% dan selisih berat timbang vs surat >0,05 gram).

---

## 3. Implikasi & Tindak Lanjut untuk Tim AI Engineer

1. **Sinkronkan Format Output Forecasting dengan Kebutuhan Dashboard (`prediksi_7_hari.csv`):**
   * Tim DS sudah mendefinisikan format prediksi 7 hari ke depan pada `dashboard/data/prediksi_7_hari.csv` (`tanggal`, `total_pendapatan`, `jumlah_transaksi`, `total_berat`).
   * Rancangan endpoint `POST /prediksi/berat` (`horizonHari: 1..7`) pada `spec/api-spec.md` sudah selaras dengan kebutuhan prediksi 7 hari tersebut dan dapat menyuplai data dinamis ke Fullstack maupun Streamlit DS.
2. **Target Benchmark yang Harus Dikalahkan:**
   * Model forecasting `total_berat` harus mengalahkan WAPE baseline terbaik dari tim DS yaitu **24,91%** pada data uji 2026 (`dataset/dummy_3y/`).
3. **Koordinasi Layanan FastAPI (`ai/`):**
   * Repo Fullstack saat ini masih baru memiliki layanan AI untuk **deteksi anomali transaksi** (`POST /analisis/transaksi`), **belum memiliki endpoint untuk Forecasting (`total_berat` / `revenue`) maupun Gemini AI Summary**.
   * Setelah `spec/architecture-plan.md` dan `spec/api-spec.md` disetujui, implementasi FastAPI dapat langsung mengikuti konvensi `X-API-Key` dan *fallback handling* yang sudah diterapkan di Fullstack.

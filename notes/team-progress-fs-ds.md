# Catatan Perkembangan Tim Fullstack & Data Science (A26-CS040)

**Sumber Referensi (Dibaca Langsung dari GitHub tanpa menyalin repo):**
* **Fullstack (`dev-ray`):** `https://github.com/A26-CS040/fullstack/tree/dev-ray` (commit terakhir: `c969645`, 8 Desember 2026) *(branch `main` masih di `0c9e661`, 2 Desember 2026)*
* **Data Science (`main`):** `https://github.com/A26-CS040/data_science` (commit terakhir: `9c9e5f6`, 5 Desember 2026)

**Tanggal Pencatatan:** 9 Desember 2026 *(Pembaruan dari catatan 5 Desember 2026)*

---

## 1. Ringkasan Aktivitas Tim Fullstack (`A26-CS040/fullstack`, branch `dev-ray`)

Tim Fullstack (Ray Edison Salvator Sihombing) **sudah mengintegrasikan layanan forecasting `ai_engineer` (`POST /prediksi/berat`) ke dalam aplikasi Fullstack** pada branch `dev-ray` melalui beberapa pembaruan bertahap:

### A. Integrasi Layanan AI Forecasting (Commit `c969645`, 8 Des 2026)
* **Integrasi Repo `ai_engineer`:**
  * Menambahkan `ai_engineer` sebagai *gitlink* pada commit `c30a4fb` (versi terbaru dengan fitur rentang error `± MAE`).
  * Memindahkan folder layanan deteksi anomali lama dari `ai/` ke `ai_old/` (sehingga layanan AI aktif kini diarahkan ke `ai_engineer/service/` di port `8001`).
* **Backend (`backend/src/routes/analitik.js` & `backend/PREDIKSI.md`):**
  * Menambahkan endpoint **`GET /api/analitik/prediksi?hari=1..7`** (khusus peran `owner`).
  * Mengambil data penjualan **7 hari WIB yang sudah selesai** (`H-7` s.d. `H-1`, hari tanpa penjualan diisi `0`) dari PostgreSQL tabel `transaksi`, menghitung `rasioBarangBaru`, serta mengambil `harga_baru` dan `ongkos_bikin_per_gram` dari tabel `pengaturan`.
  * Memanggil `POST ${AI_URL}/prediksi/berat` (`http://127.0.0.1:8001`) dengan header `X-API-Key`, timeout `4 detik`, dan `redirect: 'error'`.
  * Mengembalikan seluruh field respons AI (`versiModel`, `sumberPrediksi`, `satuanBerat`, `marginErrorGram`, `prediksi`, `ringkasanHorizon`) ditambah `info` (`tanggalTarget`, `horizonHari`, `riwayatHarian`, `rasioBarangBaru`).
  * Penanganan error terstandarisasi: `400` parameter `hari` tidak valid, `401` belum login, `403` bukan `owner`, dan `503` jika riwayat `< 7` hari, tidak ada penjualan, atau layanan AI gagal/offline/timeout.
  * Menambahkan pengujian mock non-destruktif di `backend/scripts/uji-prediksi.js`.
* **Frontend (`frontend/src/components/Forecast.jsx` & `Dashboard.jsx`):**
  * Menambahkan komponen **`Forecast`** & **`ForecastResult`** pada `Dashboard.jsx` dengan pemilih horizon **1–7 hari** (default `7`).
  * Menampilkan `sumberPrediksi`, `versiModel`, `marginErrorGram`, total & rentang berat (`rentangTotalBerat`), total & rentang omzet (`rentangTotalOmzet`), serta tabel prediksi harian (`tanggal`, `prediksiBerat`, `rentangBerat`, `estimasiOmzet`, `rentangOmzet`).
  * Menambahkan unit test `frontend/forecast.test.js` dan `frontend/dashboard-integration.test.js`.

### B. Pembaruan Lain di Branch `dev-ray` (3–8 Des 2026)
* **Dashboard DS & Dump Data (`db87f9d`, 8 Des 2026):** Menambahkan route `backend/src/routes/dashboard.js`, pengujian `uji-dashboard.js`, serta integrasi tampilan dashboard DS pada `Dashboard.jsx` dan `Stok.jsx`.
* **POS Kasir & Upload Foto Stok (`1d3d261`, 3 Des 2026):** Menambahkan fitur kasir POS, pembayaran tunai, dan unggah foto perhiasan (`migrasi-005-kasir.sql` s.d. `migrasi-007-foto-stok.sql`, `KasirPenjualan.jsx`, `Pembayaran.jsx`, `FotoPerhiasan.jsx`).

> [!NOTE]
> Berdasarkan catatan di `backend/PREDIKSI.md`, pengujian dengan PostgreSQL nyata sudah memverifikasi endpoint `/kesehatan` AI dan login `owner`, **namun pengujian prediksi *end-to-end* dengan DB PostgreSQL nyata & service AI menyala bersamaan belum diverifikasi** (baru diverifikasi via mock di `uji-prediksi.js`).

---

## 2. Ringkasan Aktivitas Tim Data Science (`A26-CS040/data_science`)

*(Tidak ada commit baru sejak 5 Desember 2026 `9c9e5f6`.)*

Tim Data Science (Muhammad Rafi Danendra Putra & Arsila Ainun Fadilah) telah menyelesaikan tahap **Data Wrangling, EDA, Data Preparation**, serta menambahkan **Dashboard Interaktif Streamlit (`GoldTrack`)** per **5 Desember 2026**:
* **Dashboard `GoldTrack` (`dashboard/app.py`):** Memiliki 6 tab (`Ringkasan`, `Pola Penjualan`, `Produk`, `Harga Emas`, `Prediksi`, `Data`). Tab `Prediksi` masih membaca file statis `dashboard/data/prediksi_7_hari.csv` (`2027-01-01` s.d. `2027-01-07`).
* **Dataset 3 Tahun (Update 30 Nov 2026):** 1.096 hari (1 Jan 2024 – 31 Des 2026, 8.339 transaksi bersih), split **724 hari train (2024–2025)** dan **365 hari test (2026)** dengan 19 fitur dan WAPE baseline `total_berat` = **24,91%**.

---

## 3. Implikasi & Tindak Lanjut untuk Tim AI Engineer

1. **Verifikasi End-to-End dengan Branch `dev-ray`:**
   * Kontrak `POST /prediksi/berat` (`marginErrorGram`, `rentangBerat`, `rentangOmzet`, `ringkasanHorizon`) sudah **100% selaras** antara `service/` dan implementasi Ray di `dev-ray` (`analitik.js` & `Forecast.jsx`).
   * Langkah verifikasi yang tersisa: uji *end-to-end* langsung dengan `service/app.py` menyala di port `8001` bersama backend Express + PostgreSQL nyata (memastikan `AI_URL=http://127.0.0.1:8001` dan `AI_API_KEY` sama di kedua `.env`).
2. **Perhatikan Perubahan `ai/` → `ai_old/` di Fullstack:**
   * Di branch `dev-ray`, Ray menautkan `ai_engineer` via *gitlink* pada port `8001` dan memindahkan service anomali lama ke `ai_old/`. Pastikan jika nanti digabung ke `main`, tim sepakat apakah tetap memakai pola *gitlink* di port `8001` atau menggabungkan router ke satu service FastAPI.
3. **Sisa Main Quest AI Engineer (Generative AI):**
   * Fokus pengembangan berikutnya di `ai_engineer` tinggal menambahkan endpoint **`POST /ringkasan/harian`** (Gemini API + *template fallback*) agar 7/7 checklist Main Quest terpenuhi.

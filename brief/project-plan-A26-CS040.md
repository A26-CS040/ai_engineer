# Dokumen Project Plan - Asah 2026 led by Dicoding supported by GoTo

---

### Meta Data Proyek
* **ID Tim Capstone Project:** A26-CS040
* **Nama UMKM:** Toko Emas Cahaya Alam
* **Bidang UMKM:** Perdagangan Perhiasan Emas
* **Judul Use Case:** Digitalisasi Sistem Pencatatan Keuangan Berbasis Web pada UMKM Toko Emas


---

## 1. Daftar Anggota Tim Capstone

| ID Peserta | Nama Lengkap | Peran / Spesialisasi | Status |
| :--- | :--- | :--- | :--- |
| **DS009B6Y1228** | Muhammad Rafi Danendra Putra | Data Science Specialist | Aktif |
| **DS012B6X1849** | Arsila Ainun Fadilah | Data Science Specialist | Aktif |
| **AE009B6Y1772** | Wicaksono Hanif Supriyanto | Next-Gen AI Engineer | Aktif |
| **AE009B6Y0133** | Alexandro Kalindra Enggarinoputra | Next-Gen AI Engineer | Aktif |
| **FS012B6Y0728** | Hazim Alfaris | AI Full-Stack Developer | Aktif |
| **FS009B6Y1513** | Ray Edison Salvator Sihombing | AI Full-Stack Developer | Aktif |

---

## 2. Ringkasan Eksekutif & Solusi Sistem

### A. Latar Belakang & Permasalahan Bisnis
Toko Emas Cahaya Alam merupakan UMKM perdagangan perhiasan emas yang telah beroperasi selama 15 tahun dan mengalami pertumbuhan pesat dalam 4 tahun terakhir. Toko ini melayani dua jenis transaksi utama:
1. **Penjualan Perhiasan Emas** kepada pelanggan.
2. **Buyback (Pembelian Kembali)** emas dari pelanggan.

Kedua jenis transaksi ini berdampak langsung pada arus kas (*cash flow*) dan posisi stok emas toko setiap harinya. Saat ini, seluruh pencatatan transaksi, rekapitulasi stok, dan pembukuan aset dilakukan secara manual pada buku catatan. Sistem manual ini menimbulkan beberapa kendala kritis:
* Rentan terhadap *human error* akibat perhitungan fisik ulang barang harian.
* Risiko ketidaksesuaian catatan buku dengan jumlah fisik emas.
* Pernah terjadi kasus hilangnya perhiasan emas berukuran kecil yang sulit dilacak akibat pencatatan manual yang tidak terintegrasi.
* Menimbulkan kekhawatiran finansial bagi pemilik toko (*owner*).

### B. Solusi Aplikasi Web Berbasis AI
Untuk mengatasi permasalahan tersebut, dibangun solusi aplikasi web pencatatan keuangan dan aset berbasis *client-server* yang diperuntukkan bagi internal toko (*owner* dan karyawan). Arsitektur dan *tech stack* yang digunakan meliputi:
* **Frontend:** React.js dan Tailwind CSS.
* **Backend:** Node.js dengan framework Express.js.
* **Database:** PostgreSQL untuk menyimpan data transaksi, stok per karat, dan pengguna.
* **AI Machine Learning Service:** Model prediksi *revenue* dan total volume penjualan berbasis Python yang disajikan melalui REST API FastAPI.
* **Generative AI (AI Summary):** Gemini API untuk mengonversi rekapitulasi data dan angka prediksi menjadi ringkasan naratif harian yang mudah dipahami.

### C. Alur Penggunaan Utama (User Workflow)
1. *Owner* / Karyawan *login* ke aplikasi web berbasis React.
2. Pengguna memasukkan transaksi harian (penjualan, *buyback*, atau kas masuk/keluar).
3. Server Node.js memvalidasi *input*, menyimpan data transaksi ke PostgreSQL, dan memperbarui saldo kas serta stok emas berdasarkan karat.
4. Sistem secara otomatis mengidentifikasi adanya selisih kas atau stok yang tidak wajar.
5. Saat halaman rekap harian dibuka, server mengirimkan ringkasan rekap ke layanan model FastAPI.
6. Model FastAPI mengembalikan estimasi prediksi penjualan dan *revenue*. Gemini API menghasilkan *AI Summary* naratif.
7. *Dashboard* web menampilkan rekapitulasi lengkap, grafik tren, indikator stok, dan catatan selisih secara *real-time*.
8. *Fallback Handling:* Jika layanan model AI/FastAPI tidak dapat diakses, halaman rekap harian tetap berjalan normal menampilkan data keuangan tanpa penanda anomali/prediksi.

### D. Manfaat Solusi
* Akurasi pencatatan keuangan dan aset yang lebih tinggi sehingga meminimalisir *human error*.
* Efisiensi waktu dalam rekapitulasi dan proses audit harian.
* Pemantauan arus kas dan estimasi nilai aset perhiasan emas secara *real-time* untuk mendukung pengambilan keputusan bisnis yang tepat.

### E. Penyesuaian Perubahan Use Case
Terjadi penyesuaian pada rumusan *use case* dari proposal awal:
* Ditambahkan fitur **pencatatan stok perhiasan**, mengingat akar masalah utama toko adalah kehilangan stok akibat pencatatan manual.
* Indikator keberhasilan proyek diperluas mencakup **akurasi data stok perhiasan**, tidak hanya akurasi saldo kas.

---

## 3. Cakupan Proyek & Hasil Kerja

### A. Daftar Fitur & Indikator Keberhasilan

| Fitur / Hasil Kerja | Kategori | Indikator Keberhasilan | Penanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Arsitektur Base Client & Server** (Setup repo, boilerplate React.js/Vite, Express.js/Node.js, PostgreSQL schema) | Wajib | Repository siap pakai, struktur folder terstandarisasi, koneksi DB sukses, server berjalan lokal tanpa error. | Ray Edison Salvator Sihombing (FS) |
| **UI Dashboard & Responsive Layout** (Sidebar, header status, tema toko, komponen responsif) | Wajib | UI rapi, interaktif, responsif di desktop & tablet, bebas *layout overflow*. | Hazim Alfaris (FS) |
| **RESTful API Core Transaksi Toko Emas** (CRUD Penjualan, Buyback, Master Karat & Harga Emas Harian) | Wajib | Seluruh endpoint REST API lulus uji dengan status code HTTP 200, 201, 400, 401. | Ray Edison S. (BE) & Hazim Alfaris (FE) |
| **Perumusan Masalah & Pertanyaan Bisnis** (Selisih kas, pola penjualan vs buyback, pergerakan stok) | Wajib | Minimal 3 pertanyaan bisnis tertulis dan disepakati tim. | Muhammad Rafi Danendra Putra (DS) |
| **Data Dummy & Data Wrangling** (Gathering, assessing, cleaning) | Wajib | Dataset dummy berlabel jelas dengan sumber & keterbatasan terdokumentasi; 3 tahap wrangling tercatat di notebook. | Arsila Ainun Fadilah (DS) |
| **EDA, Analisis & Rekomendasi Bisnis** | Wajib | Setiap pertanyaan bisnis terjawab dengan visualisasi & rekomendasi fitur aplikasi yang relevan. | Muhammad Rafi Danendra Putra (DS) |
| **Validasi & Penyerahan Data** (Data bersih, data dictionary, guide) | Wajib | Saldo kas & stok lolos uji konsistensi, file diserahkan ke FS & AI paling lambat akhir Minggu 1. | Arsila Ainun Fadilah (DS) |
| **Prediksi Revenue Toko** | Wajib | Model *forecasting* mampu memprediksi estimasi pendapatan berdasarkan transaksi historis; tampil di dashboard. | Alexandro Kalindra Enggarinoputra (AE) |
| **Prediksi Total Penjualan (Volume Emas)** | Wajib | Model *forecasting* memprediksi jumlah transaksi / total berat emas terjual; membandingkan minimal 2 model; hasil terbaik di aplikasi & tabel di README. | Wicaksono Hanif Supriyanto (AE) |
| **Ringkasan Otomatis (AI Summary) Laporan Keuangan** | Tambahan | Generatif Gemini API membuat ringkasan naratif rekap kas, penjualan, dan prediksi revenue untuk *owner*. | Wicaksono Hanif Supriyanto (AE) |
| **Fitur Export PDF/CSV Laporan Kas** | Tambahan | Pengguna dapat mengunduh rekap transaksi harian/bulanan dalam format PDF/CSV dengan rapi. | Ray Edison Salvator Sihombing (FS) |
| **Dashboard Interaktif & Integrasi Web** (Omzet, saldo kas, stok per karat, selisih) | Tambahan | Dashboard berjalan dengan filter berfungsi dan terintegrasi penuh di aplikasi web. | Muhammad Rafi Danendra Putra (DS) |
| **Model Prediksi Restock Emas** | Tambahan | Diuji pada data *testing* dengan metrik sesuai, hasilnya tampil di aplikasi. | Arsila Ainun Fadilah (DS) |

### B. Pekerjaan di Luar Cakupan (Out of Scope)
Proyek ini secara tegas membatasi dan **tidak mengerjakan** beberapa fitur berikut:
* **Fullstack:** Integrasi ke *hardware* fisik cetak struk / Mesin POS kasir *offline*.
* **Fullstack:** Integrasi *Payment Gateway* otomatis.
* **AI Engineer:** Fitur OCR untuk *scan* foto surat emas otomatis.

### C. Hasil Akhir (Deliverables)
Deliverables yang dikumpulkan pada akhir proyek mencakup:
1. Aplikasi Web MVP yang dapat diakses melalui URL publik.
2. Repositori kode sumber (*source code*).
3. Dataset *dummy* dan *notebook* analisis data.
4. Model AI terlatih beserta layanan API model (FastAPI).
5. *Wireframe* / *Prototype* UI (Figma).
6. Panduan Penggunaan (*User Manual*).
7. Catatan hasil pengujian dan dokumen UAT bersama UMKM.

---

## 4. Jadwal Pengerjaan Proyek (4 Minggu)

| No | Pekerjaan / Activity | Mg 1 | Mg 2 | Mg 3 | Mg 4 | Hasil yang Ditargetkan | Penanggung Jawab |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **1** | Perencanaan, Mockup, dan Setup Inisial (Frontend) | X | | | | App mockup selesai, repo GitHub & setup React/Express disetup | Hazim Alfaris (FS) |
| **2** | Inisiasi Proyek, Data Wrangling & EDA | X | | | | Data bersih terdokumentasi, hasil EDA & dataset dummy siap | Muhammad Rafi Danendra P. (DS) |
| **3** | Research Model AI | X | | | | Daftar kandidat model (min. 2), metrik evaluasi & rencana eksperimen | Wicaksono Hanif Supriyanto (AE) |
| **4** | Penyusunan Kontrak API & Setup Backend Awal | X | | | | Kontrak API disepakati (endpoint, request/response, error code) | Ray Edison Salvator Sihombing (FS) |
| **5** | Analisis Data, Insight, & Rekomendasi | | X | | | Pertanyaan bisnis terjawab, temuan & rekomendasi tersaji | Arsila Ainun Fadilah (DS) |
| **6** | Pengembangan Model & Eksperimen Awal | | X | | | Preprocessing selesai & baseline model berjalan pada data DS | Alexandro Kalindra E. (AE) |
| **7** | Pengembangan RESTful API Core (Backend) | | X | | | Endpoint inti berfungsi, validasi data, persistensi PostgreSQL | Ray Edison Salvator Sihombing (FS) |
| **8** | Frontend Development & Networking | | X | X | | Halaman utama sesuai mockup, terhubung API via Axios/Fetch | Hazim Alfaris (FS) |
| **9** | Pemodelan, Training, & Evaluasi AI | | | X | | Model final terlatih, perbandingan 2 model dalam tabel README | Wicaksono Hanif Supriyanto (AE) |
| **10** | Dashboard Development & Integrasi Web | | | X | | Dashboard interaktif dengan indikator & filter tampil di web | Muhammad Rafi Danendra P. (DS) |
| **11** | Serving Model (REST API) & Deployment Model | | | X | | Model disajikan via FastAPI/Flask online dengan dokumen API | Ray Edison Salvator Sihombing (FS) |
| **12** | Integrasi Kemampuan AI ke Aplikasi | | | | X | Fitur AI tampil & berfungsi di aplikasi web dengan error handling | FS dan AE |
| **13** | Testing, Optimization, & Deployment | | | | X | Aplikasi production-ready tanpa error kritis | FS, AE, dan DS |
| **14** | Dokumentasi, Project Brief, & Persiapan Demo UMKM | | | | X | README lengkap, Project Brief terisi, skenario demo siap | FS, AE, dan DS |

---

## 5. Sumber Daya Proyek

| Sumber Daya / Fungsi | Ketersediaan / Izin | Batas Pemakaian | Pilihan Pengganti / Plan B |
| :--- | :--- | :--- | :--- |
| **Data Dummy Transaksi** (Tanggal, nominal, jenis, gram, kadar) | Dibuat tim pada Minggu 1 & divalidasi PIC. | Data fiktif, tanpa identitas asli pelanggan. | Contoh surat emas tanpa identitas dari UMKM. |
| **Surat Emas** (Referensi struktur data) | Tersedia dari hasil wawancara UMKM. | Hanya referensi format kolom. | Tidak ada. |
| **React & Tailwind CSS** | Tersedia (*Open Source*). | Tidak ada. | Framework Frontend alternatif. |
| **Node.js (Express.js)** | Tersedia (*Open Source*). | Tidak ada. | Framework Backend alternatif. |
| **PostgreSQL** | Tersedia (*Open Source*). | Kapasitas paket gratis. | MySQL atau SQLite untuk demo lokal. |
| **Python Ecosystem** (pandas, scikit-learn, Colab) | Tersedia Gratis. | Sesi Colab terbatas. | Jupyter Notebook lokal. |
| **FastAPI** (Layanan AI Model) | Tersedia (*Open Source*). | Batas kuota gratis. | Dipanggil sebagai modul backend Node.js / lokal. |
| **Cloud Hosting** (Vercel, Render, Railway) | Disiapkan akun tim. | Kuota & *cold start* paket gratis. | Docker Compose lokal saat demo. |
| **Design & Tools** (Figma, GitHub, Discord, WhatsApp) | Tersedia (Akun gratis). | Batas fitur gratis. | Penpot, GitLab, Trello. |
| **Waktu PIC UMKM** (Bpk. Ilham Yasir) | Tersedia untuk validasi & UAT. | Mengikuti jadwal PIC (daring). | Rekaman demo & formulir *feedback*. |

---

## 6. Analisis Risiko & Mitigasi

| Kendala & Dampak | Cara Menangani | Rencana Cadangan (Plan B) | Penanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Data Dummy Kurang Realistis:** Data dummy membuat hasil analisis AI tidak merepresentasikan kondisi toko asli. | Menyusun struktur dummy mengacu pada surat emas asli dan memvalidasi kisaran harga/karat wajar ke PIC toko. | Menggunakan data harga emas publik sebagai acuan sekunder dengan label terpisah. | Muhammad Rafi Danendra Putra (DS) |
| **Perubahan Field Transaksi Emas:** Penambahan kolom karat/ongkos di tengah jalan merusak query & API backend. | Menggunakan skema PostgreSQL relasional fleksibel dengan migration tool (Prisma/Sequelize). | Menyediakan *seeding script* data dummy yang dapat diperbarui otomatis saat migrasi skema. | Hazim Alfaris (FS) |
| **Gagal Deployment Cloud:** Masalah CORS, beda versi Node.js, atau error di Render/Railway saat deploy. | Memastikan versi Node.js seragam di container/lokal serta set variabel `.env` & CORS sejak awal. | Memindahkan hosting ke Supabase/Vercel atau menggunakan *tunneling* saat demo. | Ray Edison Salvator Sihombing (FS) |
| **Akurasi Model AI Rendah:** Prediksi revenue/penjualan kurang presisi akibat pola musiman bisnis. | Membangun model bertahap dari baseline moving average ke regresi dengan *feature engineering*. | Menggunakan model *baseline (moving average)* sebagai *fallback* saat demo. | Wicaksono Hanif Supriyanto (AE) |

---

## 7. Rencana Pengujian & Skenario UAT

### A. Pengujian Fitur Utamanya

| Fitur yang Diuji | Cara Menguji | Hasil yang Diharapkan | Penanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Input Penjualan Emas** | Input transaksi Rp5.000.000 & simpan. Ulangi dengan nominal kosong. | Berhasil disimpan sebagai pemasukan. Sistem menolak nominal kosong dengan pesan validasi. | Alexandro Kalindra Enggarinoputra |
| **Input Buyback Emas** | Input transaksi buyback Rp3.000.000 & simpan. | Berhasil disimpan sebagai pengeluaran kas. | Hazim Alfaris |
| **Tambah Stok Perhiasan** | Tambah stok perhiasan +5 gram. | Jumlah stok perhiasan bertambah 5 gram. | Muhammad Rafi Danendra Putra |
| **Pengurangan Stok Otomatis** | Lakukan transaksi penjualan emas 2 gram. | Stok perhiasan otomatis berkurang 2 gram. | Muhammad Rafi Danendra Putra |
| **Validasi Stok Tidak Cukup** | Lakukan penjualan emas melebih sisa stok yang ada. | Sistem menolak transaksi & memberi peringatan stok tidak mencukupi. | Ray Edison Salvator Sihombing |
| **Rekap Laporan Keuangan** | Filter rentang periode tanggal pada laporan. | Sistem menampilkan total pemasukan, pengeluaran, dan saldo kas yang sesuai. | Arsila Ainun Fadilah |
| **Rekap Laporan Aset** | Filter rentang periode tanggal pada laporan aset. | Informasi posisi stok per karat & nilai aset diperbarui sesuai transaksi. | Wicaksono Hanif Supriyanto |

### B. Skenario Pengujian Edge Cases (Kondisi Khusus)

| Kondisi Pengujian | Hasil yang Diharapkan |
| :--- | :--- |
| **Nominal transaksi dikosongkan** | Sistem menolak penyimpanan dan menampilkan pesan validasi. |
| **Nominal transaksi diisi huruf / karakter** | Sistem menolak *input* karena nominal wajib berupa angka. |
| **Jumlah stok dikosongkan** | Sistem menolak penyimpanan data stok. |
| **Jumlah penjualan melebihi stok tersedia** | Sistem menolak transaksi karena stok tidak mencukupi. |
| **Tidak ada transaksi dicatat pada periode tersebut** | Sistem menampilkan laporan kosong / nilai 0, bukan menghasilkan angka acak. |

*Pencatatan hasil pengujian dilakukan secara transparan menggunakan Spreadsheet bersama yang diakses seluruh tim untuk mencatat status sukses, kendala, dan re-testing.*

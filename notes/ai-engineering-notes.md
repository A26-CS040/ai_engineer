# Catatan Diskusi AI Engineering - Capstone A26-CS040

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan Berbasis Web pada UMKM Toko Emas (Toko Emas Cahaya Alam)  
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Role:** Next-Gen AI Engineer (Wicaksono Hanif Supriyanto & Alexandro Kalindra Enggarinoputra)  
**Tanggal Update:** 22 November 2026  

---

## 1. Ringkasan & Kesimpulan Kelayakan

Berdasarkan analisis terhadap dokumen [project-plan-A26-CS040.md](../brief/project-plan-A26-CS040.md), use case AI yang direncanakan **SANGAT LAYAK dan REALISTIS (FEASIBLE)** untuk diimplementasikan dalam siklus proyek 4 minggu.

### Alasan Utama:
1. **Beban Komputasi Terukur:** Data transaksi emas agregasi harian/mingguan memiliki dimensi tabular/deret waktu yang kompak, sehingga pelatihan model tidak membutuhkan GPU besar dan dapat diselesaikan dalam hitungan menit di CPU lokal atau Google Colab.
2. **Kesesuaian Algoritma:** Tugas forecasting volume emas dan omzet dapat diselesaikan dengan pendekatan *machine learning* standar (Time-Series & Regression) yang matang dan stabil.
3. **Pemanfaatan Foundation Model:** Fitur narasi laporan (AI Summary) memanfaatkan LLM API (Gemini API) yang siap pakai via prompt engineering tanpa kebutuhan pelatihan ulang (*fine-tuning*).
4. **Arsitektur Standar & Modular:** Model disajikan secara terpisah menggunakan REST API FastAPI, sehingga tim Full-Stack (Express.js) mudah melakukan integrasi secara non-blocking.

---

## 2. Strategi Prioritas Pemodelan: Berat (Gram) Dahulu, Baru Omzet

### A. Rasional Bisnis & Teknis
Dalam bisnis toko perhiasan emas, terdapat banyak kategori kadar (kadar muda seperti 8K/16K hingga kadar tua seperti 17K/24K) yang masing-masing memiliki harga per gram berbeda serta berfluktuasi setiap hari mengikuti pasar emas global.

Oleh karena itu, disepakati bahwa **PRIORITAS UTAMA pemodelan adalah memprediksi BERAT FISIK (GRAM), baru kemudian menghitung atau memvalidasi nilai OMZET PENJUALAN (RUPIAH)**:

1. **Menjawab Akar Masalah UMKM:**
   * Masalah terbesar Toko Emas Cahaya Alam adalah **kehilangan barang kecil dan ketidaksesuaian stok fisik brankas dengan buku catatan manual**.
   * Stok emas di brankas toko selalu dihitung, diaudit, dan diisi ulang (*restock*) dalam satuan **gram**, bukan rupiah.
2. **Menghindari Distorsi Harga Emas (*Price Distortion*):**
   * Jika model langsung memprediksi nominal omzet secara mentah, kenaikan omzet bisa terjadi semata-mata karena lonjakan harga emas dunia, padahal jumlah perhiasan/gramatur yang terjual sebenarnya menurun.
   * Berat fisik (gram) merepresentasikan **permintaan riil pelanggan (*real consumer demand*)** yang polanya jauh lebih stabil untuk dipelajari oleh model *time-series*.
3. **Pendekatan Hirarki (*Bottom-Up Calculation*):**
   * Model AI berfokus menghasilkan prediksi **Volume Berat (Gram)** yang akurat.
   * Estimasi omzet kemudian dapat dihitung secara deterministik dan logis menggunakan formula bisnis:
     $$\text{Estimasi Omzet} = (\text{Prediksi Berat (Gram)} \times \text{Harga Emas Harian}) + \text{Estimasi Ongkos Pembuatan}$$

```mermaid
flowchart TD
    A["Model AI (Prioritas Utama):
    Prediksi Total Berat Terjual (Gram)"] --> B["Harga Acuan Emas Harian
    (Master Data Toko / Karat)"]
    A --> C["Manajemen Stok & Restock
    (Audit Brankas Emas)"]
    B --> D["Perhitungan Estimasi Omzet
    (Gram x Harga Emas + Ongkos)"]
    D --> E["Model Forecasting Revenue Langsung
    (Validasi Silang / Cross-Check)"]
    D --> F["Dashboard & AI Summary (Gemini API)"]
    E --> F
```

---

## 3. Pemetaan & Sinergi Use Case AI

| Use Case AI | Penanggung Jawab | Prioritas | Peran & Pendekatan Teknis |
| :--- | :--- | :---: | :--- |
| **Prediksi Total Penjualan (Volume / Berat Emas)** | **Wicaksono Hanif** | **Utama (Prioritas 1)** | • Memprediksi total berat fisik emas (gram) terjual harian/mingguan.<br>• Komparasi min. 2 model (misal: Prophet vs LightGBM/XGBoost).<br>• Fitur input: *lag features* (H-1, H-7), *rolling mean*, harga acuan emas hari berjalan, hari/musim.<br>• Metrik evaluasi: MAE, RMSE, MAPE. |
| **Prediksi Revenue Toko (Omzet Rupiah)** | Alexandro Kalindra | **Sekunder (Prioritas 2)** | • Menghasilkan proyeksi nominal omzet keuangan harian.<br>• Memanfaatkan hasil prediksi berat emas dan data harga harian sebagai fitur pendukung.<br>• Berfungsi sebagai validasi silang terhadap formula estimasi omzet. |
| **Ringkasan Otomatis (AI Summary) Laporan Keuangan** | **Wicaksono Hanif** | Tambahan | • Menggunakan Google Gemini API (`gemini-1.5-flash` / `gemini-2.0-flash`).<br>• Menerima input: rekap kas, gramatur stok terjual, dan angka prediksi (berat & omzet).<br>• Menghasilkan ringkasan naratif Bahasa Indonesia untuk *owner*. |
| **Serving Model (FastAPI REST API)** | AI Engineer & Backend | Infrastruktur | • Serialisasi model terbaik (`.joblib` / `.pkl`).<br>• Endpoint: `POST /predict/volume`, `POST /predict/revenue`, `POST /summary`. |

---

## 4. Titik Kritis & Dependensi Antar Tim

### A. Dependensi dengan Tim Data Science (DS)
* **Atribut Dataset Dummy:** Pastikan dataset transaksi memiliki kolom `berat_gram`, `kategori_kadar` (atau karat), dan `harga_per_gram` pada setiap transaksi.
* **Karakteristik Data:** Hindari data dummy acak murni (*white noise*). Sematkan pola tren bisnis, pola akhir pekan/hari gajian, serta relasi harga emas terhadap frekuensi penjualan vs *buyback*.
* **Format Agregasi Harian:** Menyediakan tabel agregasi harian (`date`, `total_gram_sold`, `total_revenue`, `avg_gold_price`, `transaction_count`).

### B. Dependensi dengan Tim Full-Stack (FS)
* **Integrasi Logika Bisnis:** Backend Express.js dapat langsung mengalikan `predicted_weight` dari FastAPI dengan `current_gold_price` yang ada di database PostgreSQL.
* **Kontrak API & Resiliensi:** Skema request/response JSON terstandarisasi serta mekanisme *fallback* (jika service FastAPI offline, aplikasi tetap menampilkan data keuangan aktual tanpa error).

---

## 5. Rencana Kerja Mingguan (Roadmap AI Engineer)

```
Minggu 1: Riset & Kontrak ──► Minggu 2: Preprocessing & Baseline ──► Minggu 3: Training & Serving ──► Minggu 4: Integrasi & UAT
```

* **Minggu 1 (Inisiasi & Riset):**
  * Koordinasi dengan DS agar dataset transaksi dummy memuat atribut berat (gram) dan kategori kadar.
  * Tentukan kandidat model time-series/regresi untuk prediksi volume gram (Prophet, XGBoost/LightGBM, Random Forest).
  * Sepakati metrik evaluasi (fokus pada MAE dan MAPE dalam satuan gram).
* **Minggu 2 (Eksperimen & Baseline):**
  * Terima data dummy dari tim DS.
  * Preprocessing, penanganan missing values, pembuatan fitur lag dan rolling window untuk berat gram.
  * Bangun model *baseline* prediksi berat dan ukur performa awal.
* **Minggu 3 (Optimasi, Finalisasi & Serving):**
  * Latih model pembanding kedua dan pilih model terbaik berdasarkan metrik evaluasi.
  * Integrasikan formula perhitungan omzet dari berat terprediksi.
  * Deploy endpoint prediksi volume & revenue ke dalam FastAPI service.
  * Bangun prompt Gemini API untuk AI Summary.
* **Minggu 4 (Integrasi & Pengujian):**
  * Hubungkan FastAPI dengan backend Express.js tim Full-Stack.
  * Uji integrasi end-to-end pada dashboard web dan validasi skenario *fallback*.
  * Finalisasi dokumentasi API dan persiapan materi demo UAT bersama UMKM.

# Catatan Diskusi AI Engineering - Capstone A26-CS040

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan Berbasis Web pada UMKM Toko Emas (Toko Emas Cahaya Alam)  
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Role:** Next-Gen AI Engineer (Wicaksono Hanif Supriyanto & Alexandro Kalindra Enggarinoputra)  
**Tanggal:** 21 November 2026  

---

## 1. Ringkasan & Kesimpulan Kelayakan

Berdasarkan analisis terhadap dokumen [project-plan-A26-CS040.md](../brief/project-plan-A26-CS040.md), use case AI yang direncanakan **SANGAT LAYAK dan REALISTIS (FEASIBLE)** untuk diimplementasikan dalam siklus proyek 4 minggu.

### Alasan Utama:
1. **Beban Komputasi Terukur:** Data transaksi emas agregasi harian/mingguan memiliki dimensi tabular/deret waktu yang kompak, sehingga pelatihan model tidak membutuhkan GPU besar dan dapat diselesaikan dalam hitungan menit di CPU lokal atau Google Colab.
2. **Kesesuaian Algoritma:** Tugas forecasting volume emas dan omzet dapat diselesaikan dengan pendekatan *machine learning* standar (Time-Series & Regression) yang matang dan stabil.
3. **Pemanfaatan Foundation Model:** Fitur narasi laporan (AI Summary) memanfaatkan LLM API (Gemini API) yang siap pakai via prompt engineering tanpa kebutuhan pelatihan ulang (*fine-tuning*).
4. **Arsitektur Standar & Modular:** Model disajikan secara terpisah menggunakan REST API FastAPI, sehingga tim Full-Stack (Express.js) mudah melakukan integrasi secara non-blocking.

---

## 2. Pemetaan & Analisis Use Case AI

| Use Case AI | Penanggung Jawab | Kategori | Tingkat Kelayakan | Pendekatan Teknis |
| :--- | :--- | :--- | :---: | :--- |
| **Prediksi Total Penjualan (Volume Emas / Transaksi)** | **Wicaksono Hanif** | Wajib | Sangat Tinggi | • Evaluasi komparasi minimal 2 model (misal: Prophet vs LightGBM/XGBoost).<br>• Fitur input: *lag features* (H-1, H-7), *rolling average*, harga emas hari berjalan, hari dalam minggu/bulan.<br>• Metrik evaluasi: MAE, RMSE, MAPE. |
| **Prediksi Revenue Toko** | Alexandro Kalindra | Wajib | Sangat Tinggi | • Model forecasting omzet rupiah harian.<br>• Pipeline data serupa dengan model volume penjualan (memudahkan pembagian kerja). |
| **Ringkasan Otomatis (AI Summary) Laporan Keuangan** | **Wicaksono Hanif** | Tambahan | Sangat Tinggi | • Menggunakan Google Gemini API (`gemini-1.5-flash` / `gemini-2.0-flash`).<br>• Input: Agregasi kas harian, transaksi jual vs buyback, dan estimasi angka prediksi.<br>• Output: Teks naratif ringkas berbahasa Indonesia yang mudah dibaca *owner*. |
| **Serving Model (FastAPI REST API)** | AI Engineer & Backend | Wajib | Sangat Tinggi | • Export model ke format serialisasi (`.joblib` atau `.pkl`).<br>• Endpoint RESTful: `POST /predict/sales`, `POST /predict/revenue`, `POST /summary`. |

---

## 3. Titik Kritis & Dependensi Antar Tim

Untuk menjamin implementasi berjalan mulus, terdapat beberapa dependensi lintas divisi yang harus dipantau:

### A. Dependensi dengan Tim Data Science (DS)
* **Karakteristik Data Dummy:** Karena UMKM belum memiliki histori digital, tim DS membuat dataset dummy. Data dummy tidak boleh murni acak (*white noise*); harus ditanamkan pola musiman (*seasonality* akhir pekan/hari raya), tren pertumbuhan toko, dan pengaruh fluktuasi harga emas terhadap frekuensi penjualan vs *buyback*.
* **Format Agregasi:** Tim DS perlu menyediakan data transaksi mentah sekaligus referensi agregasi per hari (`date`, `total_weight_sold`, `total_revenue`, `total_buyback`, `transaction_count`).

### B. Dependensi dengan Tim Full-Stack (FS)
* **Kontrak API:** Skema JSON request dan response endpoint FastAPI harus disepakati di awal (Minggu 1 / Minggu 2) bersama Backend (Ray) dan Frontend (Hazim).
* **Mekanisme Fallback (Resiliensi):** Backend Express.js harus menerapkan *timeout* dan *fallback handling*. Jika service FastAPI mati atau lambat, dashboard aplikasi web tetap menampilkan data keuangan aktual tanpa menampilkan prediksi/error blocking.

---

## 4. Rencana Kerja Mingguan (Roadmap AI Engineer)

```
Minggu 1: Riset & Kontrak ──► Minggu 2: Preprocessing & Baseline ──► Minggu 3: Training & Serving ──► Minggu 4: Integrasi & UAT
```

* **Minggu 1 (Inisiasi & Riset):**
  * Sinkronisasi kontrak data dengan DS dan kontrak API dengan FS.
  * Tentukan kandidat model yang akan dibandingkan (minimal 2 model).
  * Susun metrik evaluasi (fokus pada MAE dan MAPE).
  * Setup environment development (Jupyter/Colab, repository AI service).

* **Minggu 2 (Eksperimen & Baseline):**
  * Terima data dummy dari tim DS.
  * Preprocessing, penanganan missing values, pembuatan fitur lag dan rolling window.
  * Bangun model *baseline* pertama dan ukur performa awal.

* **Minggu 3 (Optimasi, Finalisasi & Serving):**
  * Latih model pembanding kedua (misal: Tree-based ensemble seperti LightGBM/XGBoost vs Prophet).
  * Dokumentasikan tabel perbandingan metrik evaluasi untuk dimasukkan ke `README.md`.
  * Bungkus model terbaik ke dalam service FastAPI.
  * Implementasikan modul prompt Gemini API untuk fitur AI Summary.

* **Minggu 4 (Integrasi & Pengujian):**
  * Integrasikan endpoint FastAPI dengan backend Express.js.
  * Uji konektivitas, latensi, dan skenario *fallback* bersama tim Full-Stack.
  * Finalisasi dokumentasi API dan persiapan materi demo UAT untuk UMKM.

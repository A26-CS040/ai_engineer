# Tech Stack - Asah 2026 led by Dicoding supported by GoTo

---

### Meta Data Proyek

- **ID Tim Capstone Project:** A26-CS040
- **Nama UMKM:** Toko Emas Cahaya Alam
- **Bidang UMKM:** Perdagangan Perhiasan Emas
- **Judul Use Case:** Digitalisasi Sistem Pencatatan Keuangan Berbasis Web pada UMKM Toko Emas

---

## Main Quest (Minimum Viable Product) / Checklist Wajib
- [x] Menjelaskan permasalahan yang mau diselesaikan oleh model yang akan dibuat di `README.md`.
- [x] Membangun model AI yang disesuaikan dengan keadaan data yang disediakan oleh tim Data Science.
- [x] Menerapkan tahapan preprocessing data sebelum digunakan oleh model AI.
- [x] Diperbolehkan menggunakan API data publik, sumber data, dataset, library, maupun data pribadi apa pun, dengan mencantumkan sumber setiap item yang digunakan di `README.md`.
- [ ] Membangun fitur tambahan generatif AI yang memanfaatkan API model proprietary seperti ChatGPT, Gemini, dll.
- [x] Membandingkan minimal 2 model atau konfigurasi dengan metrik yang sama, lalu menuliskan tabel perbandingan dan alasan pemilihan model terbaik di `README.md`.
- [x] Bekerja sama dengan anggota tim dari Full-stack dalam mengembangkan REST API menggunakan FastAPI atau Flask untuk melakukan serving model AI yang dapat diakses secara online oleh back-end aplikasi.

## Side Quest / Checklist Opsional (Nilai Tambah)
- [ ] Memeriksa keseimbangan jumlah data antarkelas pada dataset dari tim Data Science dan menanganinya JIKA tidak seimbang, lalu menjelaskan penanganannya di `README.md`.
- [x] Menerapkan teknik untuk meningkatkan kinerja model, seperti augmentasi data atau penyetelan hyperparameter, lalu menuliskan pengaruhnya terhadap hasil model di `README.md`.
- [x] Menguji model menggunakan data uji yang disisihkan dengan metrik yang sesuai dengan jenis tugasnya (MAE, RMSE, MAPE, WAPE, R²), lalu menuliskan hasilnya di `README.md`.
- [ ] Melatih model tambahan yang melengkapi solusi, misalnya model klasifikasi sentimen ulasan pelanggan dengan minimal 2 kelas, yaitu positif dan negatif. Hasilnya dapat ditampilkan di aplikasi web tim atau di dasbor tim Data Science.

### Fitur AI Generatif dan Model Pendukung
- [ ] Membangun sistem RAG yang terdiri dari model generation (API proprietary atau SLM/LLM open-source yang di-host lokal), model embedding, dan vector database (ChromaDB, FAISS, Pinecone, Weaviate).
- [ ] Menjadikan model AI yang dilatih di Main Quest sebagai model klasifikasi intent dengan minimal 4 intent, seperti tanya produk, pemesanan, keluhan, dan lainnya. Hasil klasifikasi dipakai untuk mengarahkan pertanyaan ke alur yang sesuai, misalnya pertanyaan produk dijawab oleh sistem RAG dan keluhan diteruskan ke pemilik usaha.
- [ ] Menyusun prompt terstruktur (template, few-shot) agar hasil konsisten dengan gaya bahasa usaha.
- [ ] Membatasi chatbot agar menolak pertanyaan di luar konteks usaha dengan sopan, lalu mengujinya menggunakan minimal 10 pertanyaan di luar konteks dan menuliskan hasilnya di `README.md`.
- *Note: Menggunakan SLM/LLM open-source yang di-host secara lokal sebagai komponen generation mendapat nilai tambah, selama model dapat diakses oleh tim Web (Fullstack).*

### Penyajian dan Integrasi Model
- [x] Menyepakati kontrak API bersama tim Full-stack, meliputi endpoint, format request/response, dan kode error, sebelum pengembangan dimulai (`spec/api-spec.md`).
- [x] Menangani input yang tidak valid (`422`) dan kegagalan layanan AI (`fallback_rata7`), termasuk saat layanan model tidak tersedia, dengan pesan yang jelas bagi pengguna.
- [ ] Mengintegrasikan solusi ke kanal yang dipakai UMKM, seperti Telegram atau WhatsApp. Untuk WhatsApp, tim dapat menggunakan nomor uji gratis dari WhatsApp Cloud API.
- [x] Menyediakan dokumentasi API yang dapat dicoba langsung, seperti Swagger atau OpenAPI (`/docs` pada FastAPI).

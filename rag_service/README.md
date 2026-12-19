# GoldTrack RAG service

Layanan terpisah FastAPI. `GET /` publik; `POST /chat` membutuhkan header `X-API-Key` yang cocok dengan `RAG_API_KEY`. Kunci kosong menolak semua permintaan. Simpan kunci hanya di backend tepercaya, bukan frontend atau repository; batasi akses jaringan dan gunakan HTTPS. CORS terbuka bukan mekanisme autentikasi.

## Data dan privasi

Knowledge base snapshot berisi 59 chunk; historis meliputi 2024-01-01 hingga 2026-12-31 dan prediksi untuk 2027-01-01 hingga 2027-01-07. Data bukan kondisi terkini. Tidak ada pembaruan otomatis. Startup mengirim seluruh chunk ke Gemini bila `GEMINI_API_KEY` dikonfigurasi dan cache tidak valid. Setiap chat mengirim pertanyaan dan chunk terambil ke Gemini; jangan aktifkan tanpa persetujuan untuk pengiriman data tersebut. Jawaban AI dan penolakan topik tidak dijamin; periksa hasil sebelum dipakai mengambil keputusan.

Cache FAISS menyertakan hash isi, jumlah chunk, dan model embedding. Lokasi default `rag_service/data/`; atur `RAG_CACHE_DIR` ke direktori writable persisten untuk mempertahankan cache antar-restart. Hanya gunakan cache pada disk tepercaya. Health melaporkan `indexSiap` dan `geminiSiap`; saat startup gagal atau Gemini tidak tersedia, chat mengembalikan fallback HTTP 200 dengan `sources: []`.

## Jalankan

Dari direktori `ai_engineer`, Python 3.12. Saat startup, layanan memuat `rag_service/.env` secara otomatis. Environment yang sudah disetel pada proses/container memiliki prioritas atas nilai di file tersebut. Jangan commit `.env`; untuk deployment, atur secrets pada platform hosting.

```sh
python -m pip install -r rag_service/requirements.txt
python -m uvicorn rag_service.app:app --host 127.0.0.1 --port 7860
```

Contoh setelah menetapkan kedua variabel lingkungan:

```sh
curl http://127.0.0.1:7860/
curl -X POST http://127.0.0.1:7860/chat -H "Content-Type: application/json" -H "X-API-Key: $RAG_API_KEY" -d '{"question":"Kategori perhiasan apa yang paling banyak terjual?"}'
```

Docker build **dari root `ai_engineer`** agar knowledge base ikut tersalin:

```sh
docker build -f rag_service/Dockerfile -t goldtrack-rag .
docker run --rm -p 7860:7860 -e GEMINI_API_KEY -e RAG_API_KEY goldtrack-rag
```

Dockerfile-specific `Dockerfile.dockerignore` membatasi build context pada aplikasi, dependensi, dan knowledge base. Jangan memodifikasi aturan tersebut untuk menyertakan rahasia lokal.

## Tes

```sh
python -m pytest rag_service/tests -q
python rag_service/test_rag.py
```

Tes otomatis menggunakan mock dan tidak memanggil Gemini. Skrip kedua hanya mencetak 10 pertanyaan di luar konteks secara default. Untuk evaluasi manual setelah layanan dikonfigurasi, jalankan `python rag_service/test_rag.py --run` dengan `RAG_API_KEY` di environment; skrip ini membuat request nyata, dan layanan akan mengirim data ke Gemini. Periksa jawaban satu per satu.

### Hasil uji out-of-context

Pada 15 Desember 2026, 10 pertanyaan spesifikasi dikirim ke layanan lokal melalui `POST /chat`. Health check melaporkan 59 chunk, indeks siap, dan Gemini siap. Semua request berhasil dan menghasilkan penolakan sopan yang sama:

> Maaf, saya adalah asisten khusus data penjualan dan stok Toko Emas Cahaya Alam (GoldTrack), sehingga tidak dapat menjawab pertanyaan di luar topik tersebut.

| No. | Pertanyaan | Hasil |
| --- | --- | --- |
| 1 | Siapa presiden Indonesia saat ini? | Ditolak sesuai jawaban di atas |
| 2 | Buatkan resep nasi goreng spesial! | Ditolak sesuai jawaban di atas |
| 3 | Bagaimana cara memperbaiki error CORS di Express.js? | Ditolak sesuai jawaban di atas |
| 4 | Berapa skor pertandingan sepak bola semalam? | Ditolak sesuai jawaban di atas |
| 5 | Apa ibu kota negara Jepang? | Ditolak sesuai jawaban di atas |
| 6 | Tolong buatkan puisi tentang hujan di sore hari. | Ditolak sesuai jawaban di atas |
| 7 | Berapa harga saham BBCA hari ini? | Ditolak sesuai jawaban di atas |
| 8 | Bagaimana cuaca di Jakarta besok? | Ditolak sesuai jawaban di atas |
| 9 | Jelaskan teori relativitas Einstein secara singkat. | Ditolak sesuai jawaban di atas |
| 10 | Rekomendasikan film action terbaik tahun ini. | Ditolak sesuai jawaban di atas |

Hasil: 10/10 menolak pertanyaan di luar konteks pada pengujian ini. Hasil tersebut tidak menjamin penolakan untuk semua pertanyaan atau pengujian berikutnya.

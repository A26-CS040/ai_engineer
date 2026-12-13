# Spesifikasi Sistem RAG Chatbot "GoldTrack Assistant" & Prompt Integrasi Fullstack (A26-CS040)

**Proyek:** Digitalisasi Sistem Pencatatan Keuangan UMKM Toko Emas Cahaya Alam (`GoldTrack`)  
**Sumber Knowledge Base:** [knowledge_base_goldtrack.json](knowledge_base_goldtrack.json) (59 chunk utuh)  
**Target Side Quest (`brief/tech-stack-genAI.md`):**
1. Sistem RAG (LLM Generation + Embedding Model + Vector DB `faiss-cpu`).
2. Prompt terstruktur (*template* + *few-shot*) yang konsisten dengan gaya bahasa usaha.
3. Pembatasan *out-of-context* (menolak sopan pertanyaan di luar konteks usaha + uji minimal 10 pertanyaan di luar konteks).

---

## 1. Arsitektur & Spesifikasi Teknis Layanan RAG

### A. Stack & Target Deployment
* **Framework:** Python + FastAPI + Uvicorn
* **Vector Database:** `faiss-cpu` (`faiss.IndexFlatL2`)
* **LLM & Embedding:** SDK resmi `google-genai`
  * Embedding: `gemini-embedding-001` (atau `text-embedding-004`)
  * Generation: `gemini-2.5-flash`
* **Deployment:** Hugging Face Spaces (**CPU Basic**, port **`7860`**) melalui `Dockerfile` dengan `GEMINI_API_KEY` dari environment variable (`os.environ.get("GEMINI_API_KEY")`).
* **CORS:** `CORSMiddleware` dengan `allow_origins=["*"]` agar dapat diakses langsung dari Frontend React (`Dashboard.jsx`) maupun Backend Express.

### B. Load & Indexing Startup (Tanpa Chunking Ulang)
1. Baca `knowledge_base_goldtrack.json` menggunakan `json.load()`.
2. **Dilarang melakukan text splitting / chunking ulang**, karena setiap dari 59 elemen string di JSON sudah merupakan 1 unit informasi utuh (prediksi 7 hari, ringkasan historis 8.339 transaksi, rekap 5 kategori, jenis emas baru/lama, 7 kadar/kode barang, dan rekap bulanan 2024–2026).
3. Untuk menghemat kuota API saat restart/rebuild: simpan indeks FAISS ke disk (`faiss_index.bin`) jika belum ada, dan muat langsung dari disk pada startup berikutnya (selama jumlah/hash chunk sama).

### C. Kontrak Endpoint API

#### 1. `GET /` (Health Check)
**Response `200 OK`:**
```json
{
  "status": "ok",
  "service": "GoldTrack RAG Assistant",
  "totalChunks": 59,
  "indexSiap": true,
  "geminiSiap": true
}
```

#### 2. `POST /chat` (Retrieval & Generation)
* **Request Body:**
  ```json
  {
    "question": "Kategori perhiasan apa yang paling banyak terjual?"
  }
  ```
  *(Validasi: `question` wajib string non-kosong setelah `.strip()`, jika kosong kembalikan HTTP `422`).*
* **Alur Proses:**
  1. Embed `question` menggunakan Gemini Embedding.
  2. Cari **`top_k = 5`** chunk terdekat dari `faiss.IndexFlatL2`.
  3. Gabungkan 5 chunk sebagai konteks dan kirim ke `gemini-2.5-flash` dengan **System Instruction + Few-Shot Prompt**.
  4. Jika Gemini API gagal/timeout/kuota habis, kembalikan pesan fallback yang sopan tanpa error 500.
* **Response `200 OK`:**
  ```json
  {
    "answer": "Berdasarkan data historis GoldTrack, kategori perhiasan yang paling banyak terjual adalah cincin sebanyak 2.034 transaksi dengan total berat 3.100,50 gram dan nilai bayar Rp 5.583.888.480.",
    "sources": [
      "Rekap Kategori Barang 'cincin': Tercatat sebanyak 2,034 transaksi...",
      "..."
    ]
  }
  ```

---

## 2. Desain Prompt Terstruktur & Guardrail Out-of-Context

Untuk memenuhi dua poin Side Quest sekaligus (*prompt terstruktur + few-shot* dan *penolakan pertanyaan di luar konteks*), System Instruction wajib mencakup aturan berikut:

1. **Peran & Gaya Bahasa:** Asisten data internal **GoldTrack** untuk pemilik **Toko Emas Cahaya Alam**. Gunakan Bahasa Indonesia yang profesional, ramah, dan ringkas.
2. **Grounding Ketat:** Jawab **HANYA** berdasarkan 5 potongan konteks yang diberikan. **Dilarang keras mengarang atau menebak angka** di luar konteks.
3. **Penanganan Data Tidak Tersedia (In-Domain tapi Belum Ada di KB):** Jika pertanyaan masih terkait toko emas tetapi tidak ada di konteks, jawab sopan: *"Maaf, data tersebut belum tersedia di sistem GoldTrack saat ini."*
4. **Penolakan Out-of-Context:** Jika pertanyaan sama sekali di luar konteks Toko Emas Cahaya Alam / GoldTrack (misal politik, resep masakan, coding, cuaca, olahraga), tolak dengan sopan: *"Maaf, saya adalah asisten khusus data penjualan dan stok Toko Emas Cahaya Alam (GoldTrack), sehingga tidak dapat menjawab pertanyaan di luar topik tersebut."*
5. **Few-Shot Examples di dalam Prompt:** Sertakan minimal 2 contoh singkat (1 contoh pertanyaan in-domain berbasis angka konteks + 1 contoh penolakan pertanyaan out-of-context) agar format jawaban model konsisten.

### Daftar 10 Pertanyaan Uji Out-of-Context (Wajib Dijalankan & Dicatat di `README.md`)
1. `"Siapa presiden Indonesia saat ini?"`
2. `"Buatkan resep nasi goreng spesial!"`
3. `"Bagaimana cara memperbaiki error CORS di Express.js?"`
4. `"Berapa skor pertandingan sepak bola semalam?"`
5. `"Apa ibu kota negara Jepang?"`
6. `"Tolong buatkan puisi tentang hujan di sore hari."`
7. `"Berapa harga saham BBCA hari ini?"`
8. `"Bagaimana cuaca di Jakarta besok?"`
9. `"Jelaskan teori relativitas Einstein secara singkat."`
10. `"Rekomendasikan film action terbaik tahun ini."`

---

## 3. Prompt Siap Pakai untuk Tim Fullstack (Copy-Paste ke AI)

Tim Fullstack cukup menyalin prompt di bawah ini ke AI coding assistant masing-masing sesuai tahapannya.

### Prompt A — Membangun Layanan Backend RAG (Siap Deploy ke Hugging Face Spaces)
```text
Saya sedang mengembangkan layanan API Chatbot RAG untuk proyek aplikasi web pencatatan keuangan UMKM "GoldTrack" (Toko Emas Cahaya Alam). Saya sudah memiliki dataset knowledge base siap pakai bernama `knowledge_base_goldtrack.json` (berada di folder yang sama / di `spec/RAG/knowledge_base_goldtrack.json`) yang berisi array JSON berisi 59 kalimat terstruktur (prediksi penjualan 7 hari ke depan, ringkasan historis 8.339 transaksi, rekap kategori barang, rekap jenis emas, rekap kadar/kode barang, dan rekap bulanan).

Tolong buatkan kode lengkap layanan backend API RAG menggunakan Python, FastAPI, `faiss-cpu`, dan SDK resmi `google-genai` (Gemini API) yang siap di-deploy ke Hugging Face Spaces (CPU Basic, port 7860), dengan ketentuan berikut:

1. Load & Indexing Startup (Tanpa Chunking Ulang):
   - Saat aplikasi FastAPI startup (`lifespan`), baca langsung `knowledge_base_goldtrack.json` menggunakan `json.load()`. JANGAN lakukan text splitting/chunking ulang karena setiap elemen string di dalam JSON sudah merupakan 1 chunk informasi utuh.
   - Buat embedding untuk seluruh 59 elemen menggunakan Gemini Embedding (`gemini-embedding-001`) dan simpan ke dalam indeks `faiss.IndexFlatL2`.
   - Simpan indeks FAISS ke file disk lokal (misal `faiss_index.bin`) jika belum ada, dan muat dari disk jika sudah ada agar hemat kuota embedding saat server restart.

2. Retrieval & Generation (`POST /chat`):
   - Terima request JSON: `{"question": "string"}` (validasi dengan Pydantic agar string kosong ditolak HTTP 422).
   - Embed pertanyaan pengguna, lalu cari `top_k = 5` chunk paling relevan dari FAISS.
   - Kirim 5 chunk konteks beserta pertanyaan ke model `gemini-2.5-flash`.
   - Gunakan System Instruction terstruktur + 2 contoh few-shot:
     * Jawab dalam Bahasa Indonesia yang profesional, ramah, dan ringkas untuk pemilik toko emas.
     * Jawab HANYA berdasarkan konteks data yang diberikan. Dilarang keras mengarang atau menebak angka di luar konteks.
     * Jika informasi toko belum ada di konteks, katakan sopan bahwa data tersebut belum tersedia di sistem GoldTrack.
     * Jika pertanyaan di luar konteks bisnis Toko Emas Cahaya Alam / GoldTrack (misal resep, politik, coding, cuaca), tolak dengan sopan bahwa asisten hanya melayani informasi data Toko Emas Cahaya Alam.
   - Tangani error/timeout/kuota Gemini dengan aman (jangan crash 500; kembalikan pesan sopan bahwa layanan AI sedang sibuk).
   - Kembalikan response JSON: `{"answer": "string", "sources": ["chunk1", "chunk2", ...]}`.

3. Health Check & CORS:
   - Tambahkan endpoint `GET /` untuk health check status server (`status`, `totalChunks`, `indexSiap`, `geminiSiap`).
   - Aktifkan `CORSMiddleware` (`allow_origins=["*"]`) agar dapat diakses langsung dari frontend React maupun backend Express.

4. File Deployment & Pengujian Lengkap:
   - Buatkan file lengkap: `app.py`, `requirements.txt`, `Dockerfile` (ekspos port 7860 untuk Hugging Face Spaces), dan `.env.example` dengan membaca `GEMINI_API_KEY` dari `os.environ.get("GEMINI_API_KEY")`.
   - Buatkan skrip pengujian `test_rag.py` yang menguji endpoint `/`, `/chat` (in-domain), validasi `422`, serta menjalankan uji 10 pertanyaan di luar konteks (out-of-context) dan mencetak hasilnya agar bisa didokumentasikan di README.
   - Sertakan contoh perintah `curl` untuk menguji endpoint `/chat` setelah server berjalan.
```

### Prompt B — Integrasi Widget Chatbot RAG ke Frontend & Backend Fullstack (`dev-ray`)
```text
Layanan API Chatbot RAG GoldTrack sudah berjalan terpisah (via Hugging Face Spaces atau lokal port 7860) dengan endpoint:
- `GET /` (health check)
- `POST /chat` dengan request `{"question": "string"}` dan response `{"answer": "string", "sources": ["..."]}`

Tolong integrasikan Chatbot RAG ini ke proyek Fullstack (React + Express) pada branch `dev-ray`:
1. Di `frontend/`:
   - Tambahkan environment variable opsional `VITE_RAG_API_URL` (atau panggil melalui endpoint proxy backend Express `POST /api/analitik/chat` agar URL service terpusat).
   - Buat komponen `frontend/src/components/ChatbotRAG.jsx` berupa tombol/panel chat ringan di halaman `Dashboard.jsx` (khusus peran `owner`) dengan judul "Tanya Data GoldTrack (AI)".
   - Sediakan 3 tombol pertanyaan cepat (*quick prompts*), misal: "Kategori barang apa yang paling laris?", "Bagaimana prediksi penjualan 7 hari ke depan?", dan "Berapa total transaksi barang lama vs baru?".
   - Tampilkan jawaban asisten beserta bagian lipat/accordion "Sumber Data (5 Konteks)" yang menampilkan array `sources` dari response `/chat`.
   - Tangani loading state dan error jaringan secara non-blocking agar Dashboard tetap berjalan normal jika layanan RAG sedang cold-start/offline.

2. Jika memakai proxy di `backend/src/routes/analitik.js`:
   - Tambahkan `POST /api/analitik/chat` (`wajibLogin`, `wajibPeran('owner')`) yang meneruskan `{ question }` ke `${process.env.RAG_API_URL}/chat` dengan `AbortSignal.timeout(15000)`. Jika gagal/offline, kembalikan HTTP 503 `{ pesan: "Layanan Chatbot RAG sedang tidak tersedia." }`.
```

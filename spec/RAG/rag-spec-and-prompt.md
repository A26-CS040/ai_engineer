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



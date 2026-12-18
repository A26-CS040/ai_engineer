# Catatan Perkembangan Tim Fullstack & Data Science (A26-CS040)

**Sumber Referensi (Dibaca Langsung dari GitHub tanpa menyalin repo):**
* **Fullstack (`dev-ray`):** `https://github.com/A26-CS040/fullstack/tree/dev-ray` (commit terakhir: `11dbd41`, 15 Desember 2026) *(branch `main` masih di `0c9e661`, 2 Desember 2026)*
* **Data Science (`main`):** `https://github.com/A26-CS040/data_science` (commit terakhir: `9c9e5f6`, 5 Desember 2026)

**Tanggal Pencatatan:** 15 Desember 2026 *(Pembaruan ketiga setelah commit `11dbd41`)*

---

## 1. Ringkasan Aktivitas Tim Fullstack (`A26-CS040/fullstack`, branch `dev-ray`)

Tim Fullstack (Ray Edison Salvator Sihombing) telah **menyelesaikan implementasi layanan RAG (`ai_engineer/rag_service/`)** pada commit **`11dbd41` (15 Desember 2026, `"repair folder AI"`)**, melengkapi integrasi Backend & Frontend yang sudah dibuat pada commit `74bec14`.

### A. Layanan RAG Lengkap (`11dbd41`, 15 Des 2026)
* **Konversi Folder `ai_engineer`:** Mengubah *gitlink* `ai_engineer` menjadi folder penuh di dalam `dev-ray` dan menambahkan **`ai_engineer/rag_service/`**:
  * **`rag_service/app.py` (FastAPI, port `7860`):**
    * Membaca `spec/RAG/knowledge_base_goldtrack.json` (59 chunk utuh, tanpa chunking ulang).
    * Membuat embedding via `gemini-embedding-001` dan menyimpannya ke **`faiss.IndexFlatL2`** beserta cache disk (`faiss_index.bin` + `faiss_index.json` dengan hash SHA-256).
    * Retrieval `top_k = 5` dan generasi jawaban via `google-genai` (`GEMINI_MODEL`, default `gemini-3.5-flash-lite` — disarankan set `GEMINI_MODEL=gemini-2.5-flash` di `.env` jika diperlukan).
    * **`SYSTEM_PROMPT` terstruktur + 2 contoh *few-shot*** (in-domain & penolakan *out-of-context*) berbahasa Indonesia untuk pemilik Toko Emas Cahaya Alam.
    * Autentikasi **`X-API-Key: RAG_API_KEY`** pada `POST /chat`, `GET /` untuk health check, dan `CORSMiddleware` terbuka.
  * **Deployment & Pengujian:**
    * `Dockerfile`, `Dockerfile.dockerignore`, `requirements.txt`, `.env.example`, dan `README.md`.
    * Unit test mock (`rag_service/tests/`: `test_app.py`, `test_cache.py`, `test_environment.py`, `test_generation.py`).
    * Skrip evaluasi 10 pertanyaan *out-of-context* (`rag_service/test_rag.py --run` — belum ada hasil uji live yang dicatat di `README.md`).

### B. Integrasi Backend & Frontend (`74bec14`, 15 Des 2026)
* **Backend (`backend/src/routes/analitik.js` & `config.js`):** Endpoint proxy **`POST /api/analitik/chat`** (owner-only, `RAG_API_URL`, `X-API-Key: RAG_API_KEY`, timeout 15s) + `backend/scripts/uji-rag.js`.
* **Frontend (`frontend/src/components/ChatbotRAG.jsx`):** Halaman *"Tanya Data GoldTrack (AI)"* dengan 3 *quick prompts*, rendering Markdown, dan accordion `sources` + `frontend/chatbot.test.js`.

### C. Pembaruan Sebelumnya di Branch `dev-ray` (8–14 Des 2026)
* **`b05a178` (14 Des):** Migrasi client frontend ke `axios` & peningkatan UI keranjang `KasirPenjualan.jsx`.
* **`ed3827b` (13 Des):** Penghapusan fitur cek fisik.
* **`f89596e` (13 Des):** Integrasi **AI Summary** (`GET /api/analitik/ringkasan` + `RingkasanAI.jsx`).
* **`c969645` (8 Des):** Integrasi **AI Forecasting** (`GET /api/analitik/prediksi` + `Forecast.jsx`).

---

## 2. Ringkasan Aktivitas Tim Data Science (`A26-CS040/data_science`)

*(Tidak ada commit baru sejak 5 Desember 2026 `9c9e5f6`.)*
* Dashboard Streamlit `GoldTrack` (`dashboard/app.py`) dan dataset 3 tahun (`1.096 hari`, WAPE baseline `total_berat` = **24,91%**).

---

## 3. Kesesuaian dengan Spec & Checklist (`tech-stack-genAI.md`)

1. **Sudah Sesuai Spec & Dapat Dicentang `[x]`:**
   * **Sistem RAG** (`google-genai` + `gemini-embedding-001` + `faiss-cpu` `IndexFlatL2` + `rag_service/app.py` + integrasi `/api/analitik/chat` & `ChatbotRAG.jsx`).
   * **Prompt Terstruktur (template + few-shot)** (`SYSTEM_PROMPT` di `rag_service/app.py` + `gemini_client.py`).
2. **Tinggal 1 Langkah Lagi untuk Dicentang `[x]`:**
   * **Uji 10 pertanyaan *out-of-context* & dokumentasi di `README.md`:** Skrip `rag_service/test_rag.py` sudah siap, tinggal menjalankan `python rag_service/test_rag.py --run` saat server menyala dan mencatat hasilnya ke `README.md`.
3. **Catatan Sinkronisasi Repo:**
   * `ai_engineer/rag_service/` saat ini baru ada di branch `dev-ray` repo `fullstack` (`11dbd41`), belum di-sync ke repo `A26-CS040/ai_engineer` ini.

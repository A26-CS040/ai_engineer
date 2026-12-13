Saya sedang mengembangkan layanan API Chatbot RAG untuk proyek aplikasi web pencatatan keuangan UMKM "GoldTrack" (Toko Emas Cahaya Alam). Saya sudah memiliki dataset knowledge base siap pakai bernama knowledge_base_goldtrack.json yang berisi array JSON berisi 59 kalimat terstruktur (prediksi penjualan 7 hari ke depan, ringkasan historis 8.339 transaksi, rekap kategori barang, rekap jenis emas, rekap kadar/kode barang, dan rekap bulanan).

Buatkan kode lengkap untuk layanan backend API RAG menggunakan Python, FastAPI, faiss-cpu, dan SDK resmi google-genai (Gemini API) yang siap di-deploy ke Hugging Face Spaces (CPU Basic, port 7860).

Spesifikasi teknis yang wajib dipenuhi:
1. *Load & Indexing Startup (Tanpa Chunking Ulang):*
   - Saat aplikasi FastAPI startup, baca langsung knowledge_base_goldtrack.json menggunakan json.load(). Jangan lakukan text splitting/chunking ulang karena setiap elemen string di dalam JSON sudah merupakan 1 chunk informasi yang utuh.
   - Buat embedding untuk seluruh 59 elemen menggunakan Gemini Embedding (text-embedding-004 atau gemini-embedding-001) dan simpan ke dalam indeks faiss.IndexFlatL2 di memori (atau simpan ke disk jika indeks belum ada agar hemat kuota saat restart).
2. *Retrieval & Generation (POST /chat):*
   - Terima request JSON: {"question": "string"}.
   - Embed pertanyaan pengguna, cari top_k = 5 chunk paling relevan dari FAISS.
   - Kirim konteks yang ditemukan beserta pertanyaan ke model gemini-2.5-flash.
   - Gunakan System Instruction yang ketat:
     - Jawab dalam Bahasa Indonesia yang profesional, ramah, dan ringkas untuk pemilik toko emas.
     - Jawab HANYA berdasarkan konteks data yang diberikan. Dilarang keras mengarang atau menebak angka di luar konteks.
     - Jika informasi tidak ditemukan di konteks, katakan secara sopan bahwa data tersebut belum tersedia di sistem GoldTrack.
   - Kembalikan response JSON: {"answer": "string", "sources": ["chunk1", "chunk2", ...]}.
3. *Health Check & CORS:*
   - Tambahkan endpoint GET / untuk health check status server.
   - Aktifkan CORSMiddleware (allow_origins=["*"]) agar dapat diakses langsung dari frontend React/Next.js maupun backend Express.
4. *File Deployment Lengkap:*
   - Tuliskan kode lengkap untuk app.py, requirements.txt, dan Dockerfile (ekspos port 7860 untuk Hugging Face Spaces) dengan membaca GEMINI_API_KEY dari environment variable (os.environ.get("GEMINI_API_KEY")).
   - Sertakan juga contoh perintah curl untuk menguji endpoint /chat setelah server berjalan.
# Deploy AI Insight dengan Docker

Gunakan `ai_engineer` sebagai build context agar model forecasting ikut disalin:

```sh
docker build -t goldtrack-ai-insight .
docker run --rm -p 8001:8001 -e AI_API_KEY -e GEMINI_API_KEY goldtrack-ai-insight
```

Jalankan perintah tersebut dari direktori `ai_engineer` setelah menetapkan variabel lingkungan. `AI_API_KEY` minimal 16 karakter dan harus sama dengan nilai di backend. `GEMINI_API_KEY` diperlukan untuk ringkasan Gemini; tanpa kunci ini ringkasan menggunakan fallback. Jangan simpan kunci di repository.

Di Railway, pilih repository ini, atur Root Directory ke `/ai_engineer`, dan gunakan `Dockerfile`. Kosongkan Build Command dan Start Command yang sebelumnya diatur agar tidak menimpa konfigurasi image. Atur `AI_API_KEY` dan `GEMINI_API_KEY` pada Variables. Server memakai `PORT` dari Railway, atau 8001 jika tidak ditetapkan. Atur `AI_URL` backend ke alamat private service beserta port yang dipakai, lalu pastikan kedua service memakai `AI_API_KEY` yang sama.

Periksa `/kesehatan`: `modelSiap` menunjukkan model dimuat, sedangkan `geminiSiap` menunjukkan kunci Gemini tersedia, bukan bukti bahwa API Gemini berhasil dihubungi. Uji prediksi dan ringkasan melalui backend setelah deploy.

# Spesifikasi Kontrak API — Layanan AI Toko Emas (A26-CS040)

**Versi Spec:** `v1.2`  
**Protokol:** HTTP/1.1 + JSON (`Content-Type: application/json`)  
**Integrasi:** Modular `APIRouter` (`service/forecasting_router.py` & `service/ringkasan_router.py`) — berjalan di `http://127.0.0.1:8001` (terhubung ke backend Fullstack `dev-ray` melalui `AI_URL` tanpa perlu hosting terpisah).

---

## 1. Autentikasi & Header Umum

Selaras dengan `fullstack/backend/src/routes/analitik.js`:
* Semua endpoint **kecuali** `GET /kesehatan` wajib menyertakan header:
  ```http
  X-API-Key: <AI_API_KEY>
  ```
* Jika header tidak ada atau tidak cocok → **HTTP `401 Unauthorized`**:
  ```json
  { "detail": "Kunci API tidak valid." }
  ```

---

## 2. Daftar Endpoint

| Metode | Endpoint | Fungsi | Timeout Backend |
| :--- | :--- | :--- | :---: |
| `GET` | `/kesehatan` | Cek status server, kesiapan model forecasting `.joblib`, dan status `GEMINI_API_KEY` | 2 detik |
| `POST` | `/prediksi/berat` | Prediksi `total_berat` (gram) beserta rentang error (`± MAE`) dan `estimasiOmzet` untuk 1–7 hari ke depan | 4 detik |
| `POST` | `/ringkasan/harian` | Generate ringkasan naratif harian Bahasa Indonesia untuk *owner* via Gemini API (dengan cache SHA-256 & fallback) | 12 detik |

---

## 3. Detail Spesifikasi Endpoint

### A. `GET /kesehatan`
**Response `200 OK`:**
```json
{
  "status": "ok",
  "modelSiap": true,
  "versiModel": "rf-log1p-v1",
  "geminiSiap": true,
  "pesan": "Model forecasting siap."
}
```

---

### B. `POST /prediksi/berat`
Memprediksi total berat emas terjual (`total_berat` dalam gram) beserta **rentang estimasi berbasis error model (`± MAE`)** dan konversi *bottom-up* ke **estimasi omzet (Rupiah)**.

#### Konsep Rentang Error yang Ditampilkan
* **Harian:** Menggunakan **`marginErrorGram = MAE`** dari hasil evaluasi model pada Test Set 2026 (`2.88 gram`):
  * `rentangBerat.min = max(0.0, prediksiBerat - MAE)`
  * `rentangBerat.max = prediksiBerat + MAE`
* **Ringkasan Multi-Hari ($N$ hari):** Error agregat diskalakan secara statistik sebesar $\sqrt{N} \times \text{MAE}$.
* **Rentang Omzet:** Dihitung *bottom-up* dari `rentangBerat.min` dan `rentangBerat.max` dikalikan `hargaEmasAcuan` + estimasi ongkos.

#### Request Body
```json
{
  "tanggalTarget": "2026-12-05",
  "horizonHari": 1,
  "hargaEmasAcuan": 2150000,
  "estimasiOngkosPerGram": 150000,
  "rasioBarangBaru": 0.3,
  "penandaMusiman": {
    "isRamadan": 0,
    "isPraLebaran": 0,
    "isHariLebaran": 0,
    "isAkhirTahun": 1
  },
  "riwayatHarian": [
    { "tanggal": "2026-11-28", "totalBerat": 19.5, "totalPendapatan": 38500000, "jumlahTransaksi": 11, "hargaEmas": 2140000 },
    { "tanggal": "2026-11-29", "totalBerat": 22.1, "totalPendapatan": 44200000, "jumlahTransaksi": 13, "hargaEmas": 2140000 },
    { "tanggal": "2026-11-30", "totalBerat": 17.8, "totalPendapatan": 35600000, "jumlahTransaksi": 9,  "hargaEmas": 2145000 },
    { "tanggal": "2026-12-01", "totalBerat": 18.4, "totalPendapatan": 37100000, "jumlahTransaksi": 10, "hargaEmas": 2145000 },
    { "tanggal": "2026-12-02", "totalBerat": 20.0, "totalPendapatan": 41000000, "jumlahTransaksi": 12, "hargaEmas": 2150000 },
    { "tanggal": "2026-12-03", "totalBerat": 16.9, "totalPendapatan": 34200000, "jumlahTransaksi": 8,  "hargaEmas": 2150000 },
    { "tanggal": "2026-12-04", "totalBerat": 21.3, "totalPendapatan": 43800000, "jumlahTransaksi": 12, "hargaEmas": 2150000 }
  ]
}
```

#### Response `200 OK`
```json
{
  "versiModel": "rf-log1p-v1",
  "sumberPrediksi": "ml_model",
  "satuanBerat": "gram",
  "marginErrorGram": 2.88,
  "prediksi": [
    {
      "tanggal": "2026-12-05",
      "prediksiBerat": 18.92,
      "rentangBerat": { "min": 16.04, "max": 21.80 },
      "estimasiOmzet": 41529400,
      "rentangOmzet": { "min": 35207800, "max": 47851000 },
      "rincianOmzet": { "nilaiEmas": 40678000, "estimasiOngkos": 851400 }
    }
  ],
  "ringkasanHorizon": {
    "totalPrediksiBerat": 18.92,
    "rentangTotalBerat": { "min": 16.04, "max": 21.80 },
    "totalEstimasiOmzet": 41529400,
    "rentangTotalOmzet": { "min": 35207800, "max": 47851000 },
    "rataRataBeratHarian": 18.92
  }
}
```

---

### C. `POST /ringkasan/harian`
Menghasilkan ringkasan naratif singkat (maksimal 4 kalimat, Bahasa Indonesia) untuk ditampilkan pada halaman **Dashboard** berdasarkan rekap kas, rekap penjualan, proyeksi prediksi (opsional), dan catatan anomali (opsional).

#### Request Body (`schemas_ringkasan.py`)
```json
{
  "tanggalLaporan": "2026-12-09",
  "rekapKas": {
    "totalPemasukan": 43800000,
    "totalPengeluaran": 12500000,
    "saldoAkhir": 56300000
  },
  "rekapPenjualan": {
    "totalBerat": 21.3,
    "totalPendapatan": 43800000,
    "jumlahTransaksi": 12,
    "kategoriTerlaris": "cincin"
  },
  "prediksi": {
    "horizonHari": 7,
    "totalPrediksiBerat": 132.44,
    "rentangTotalBerat": { "min": 124.82, "max": 140.06 },
    "totalEstimasiOmzet": 290705800
  },
  "catatanAnomali": "Terdapat 1 transaksi penjualan yang ditandai perlu diperiksa."
}
```
*(Field `kategoriTerlaris`, `prediksi`, dan `catatanAnomali` bersifat **opsional** / boleh `null`.)*

#### Response `200 OK`
```json
{
  "tanggalLaporan": "2026-12-09",
  "ringkasan": "Pada 2026-12-09, Toko Emas Cahaya Alam mencatat 12 transaksi penjualan dengan total berat 21,30 gram dan pendapatan Rp43.800.000, dipimpin kategori cincin. Saldo kas akhir berada dalam kondisi sehat sebesar Rp56.300.000. Untuk 7 hari ke depan, proyeksi penjualan diperkirakan berada pada rentang 124,82–140,06 gram, namun harap tinjau 1 transaksi yang ditandai perlu diperiksa.",
  "sumberRingkasan": "gemini",
  "modelDipakai": "gemini-2.5-flash",
  "dariCache": false,
  "dibuatPada": "2026-12-09T08:25:00Z"
}
```
*Catatan Nilai `sumberRingkasan`:* `"gemini"` (jika berhasil memanggil Gemini API) atau `"fallback_template"` (jika `GEMINI_API_KEY` belum diatur, timeout, atau kuota habis). Jika payload sama persis dipanggil ulang, `dariCache` bernilai `true`.

#### Error Responses (Berlaku untuk `/prediksi/berat` & `/ringkasan/harian`)
* `401 Unauthorized`: Header `X-API-Key` kosong atau salah.
* `422 Unprocessable Entity`: Input tidak valid (field wajib kosong, angka negatif yang dilarang, format tanggal salah, atau `riwayatHarian < 7` pada `/prediksi/berat`).

---

## 4. Status Integrasi Forecasting (Sudah Selesai di Branch `dev-ray`)

Integrasi `POST /prediksi/berat` sudah diimplementasikan oleh tim Fullstack pada branch `dev-ray`:
- Backend: `GET /api/analitik/prediksi?hari=1..7` di `backend/src/routes/analitik.js` + `backend/PREDIKSI.md`.
- Frontend: komponen `Forecast` & `ForecastResult` di `frontend/src/components/Forecast.jsx` dan `Dashboard.jsx`.

---

## 5. Panduan & Prompt Lanjutan untuk Tim Fullstack (`dev-ray`) — Integrasi AI Summary

Setelah integrasi `/prediksi/berat` selesai, gunakan prompt di bawah ini untuk tim Fullstack (atau AI coding assistant tim Fullstack) agar fitur **Generated Summary (`POST /ringkasan/harian`)** langsung terhubung ke Backend & Dashboard:

```text
Tolong lanjutkan integrasi fitur AI Summary (POST /ringkasan/harian) dari repositori A26-CS040/ai_engineer ke branch dev-ray ini, melanjutkan integrasi prediksi yang sudah ada di backend/src/routes/analitik.js dan frontend/src/pages/Dashboard.jsx:

1. Pastikan submodule/service `ai_engineer` diperbarui ke commit terbaru yang sudah memiliki `ringkasan_router.py`, `gemini_client.py`, dan `schemas_ringkasan.py`. Pastikan juga `GEMINI_API_KEY` dan `GEMINI_MODEL` terpasang di `.env` layanan AI (jika kosong, layanan tetap berjalan menggunakan `fallback_template`).

2. Di `backend/src/routes/analitik.js`:
   - Tambahkan endpoint `GET /api/analitik/ringkasan?tanggal=YYYY-MM-DD` (khusus peran `owner`, memakai `wajibLogin` dan `wajibPeran('owner')`). Jika `tanggal` tidak dikirim, gunakan tanggal hari ini zona waktu `Asia/Jakarta`.
   - Kumpulkan data dari PostgreSQL untuk tanggal tersebut:
     a) `rekapKas`: `totalPemasukan` (sum total penjualan + kas_masuk), `totalPengeluaran` (sum total buyback + kas_keluar), dan `saldoAkhir` (saldo_awal pengaturan + total pemasukan kumulatif s.d. tanggal tersebut - pengeluaran kumulatif).
     b) `rekapPenjualan`: `totalBerat` (sum berat penjualan), `totalPendapatan` (sum total penjualan), `jumlahTransaksi` (count penjualan), dan `kategoriTerlaris` (kategori/nama barang terbanyak pada tanggal tersebut, atau `null` jika belum ada penjualan).
     c) `prediksi` (opsional): jika riwayat 7 hari terakhir mencukupi, ambil ringkasan 7 hari dari `POST ${config.aiUrl}/prediksi/berat` lalu kirim `{ horizonHari, totalPrediksiBerat, rentangTotalBerat, totalEstimasiOmzet }`. Jika riwayat belum cukup atau prediksi gagal, kirim `prediksi: null` (jangan gagalkan ringkasan).
     d) `catatanAnomali` (opsional): hitung jumlah transaksi penjualan/buyback yang melanggar `periksaAturan` pada tanggal tersebut; jika > 0, kirim teks misal `"Terdapat N transaksi yang melanggar aturan standar."`, jika 0 kirim `null`.
   - Kirim payload ke `POST ${config.aiUrl}/ringkasan/harian` dengan header `X-API-Key: config.aiKey` dan `AbortSignal.timeout(12000)` (12 detik karena memanggil LLM).
   - Kembalikan response JSON dari AI (`tanggalLaporan`, `ringkasan`, `sumberRingkasan`, `modelDipakai`, `dariCache`, `dibuatPada`). Jika layanan AI offline/timeout, kembalikan HTTP 503 `{ pesan: "Layanan ringkasan AI tidak tersedia." }` atau pesan fallback yang aman di UI tanpa menjatuhkan Dashboard.

3. Di `frontend/`:
   - Buat komponen `frontend/src/components/RingkasanAI.jsx` dan tampilkan di `frontend/src/pages/Dashboard.jsx` (khusus owner) di dekat bagian `Forecast`.
   - Panggil `GET /api/analitik/ringkasan`, tampilkan teks `ringkasan`, badge sumber (`Gemini AI` vs `Ringkasan Otomatis` untuk `fallback_template` + indikator jika `dariCache` true), serta waktu pembuatan (`dibuatPada`).
   - Jika endpoint mengembalikan error/503, tampilkan pesan halus non-blocking agar komponen Dashboard lainnya tetap berjalan normal.

4. Tambahkan pengujian mock non-destruktif `backend/scripts/uji-ringkasan.js` (meniru pola `backend/scripts/uji-prediksi.js`) untuk memverifikasi pembentukan payload `rekapKas`, `rekapPenjualan`, `prediksi: null` saat riwayat kurang, dan auth `owner`.
```

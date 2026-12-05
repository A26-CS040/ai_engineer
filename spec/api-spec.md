# Spesifikasi Kontrak API — Layanan Forecasting Toko Emas (A26-CS040)

**Versi Spec:** `v1.1`  
**Protokol:** HTTP/1.1 + JSON (`Content-Type: application/json`)  
**Integrasi:** Modular `APIRouter` (`service/forecasting_router.py`) — dapat dijalankan mandiri (`http://127.0.0.1:8001`) atau **digabung langsung** ke `fullstack/ai/app.py` (`http://127.0.0.1:8000`) tanpa hosting terpisah.

---

## 1. Autentikasi & Header Umum

Selaras dengan `fullstack/ai/app.py`:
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
| `GET` | `/kesehatan` | Cek status server dan kesiapan model forecasting `.joblib` | 2 detik |
| `POST` | `/prediksi/berat` | Prediksi `total_berat` (gram) **beserta rentang error (`± MAE`)** dan `estimasiOmzet` untuk 1–7 hari ke depan | 4 detik |

*(Catatan: Endpoint `POST /ringkasan/harian` (Gemini API) merupakan tahap Generative AI lanjutan dan belum diaktifkan pada rilis Main Quest ini.)*

---

## 3. Detail Spesifikasi Endpoint

### A. `GET /kesehatan`
**Response `200 OK`:**
```json
{
  "status": "ok",
  "modelSiap": true,
  "versiModel": "rf-log1p-v1",
  "geminiSiap": false,
  "pesan": "Model forecasting siap."
}
```

---

### B. `POST /prediksi/berat`
Memprediksi total berat emas terjual (`total_berat` dalam gram) beserta **rentang estimasi berbasis error model (`± MAE`)** dan konversi *bottom-up* ke **estimasi omzet (Rupiah)**.

#### Konsep Rentang Error yang Ditampilkan
Agar pemilik toko mendapatkan gambaran batas konservatif (bawah) dan batas optimis (atas) untuk persiapan stok & kas:
* **Harian:** Menggunakan **`marginErrorGram = MAE`** dari hasil evaluasi model pada Test Set 2026 (`2.88 gram` / `2.875 gram`):
  * `rentangBerat.min = max(0.0, prediksiBerat - MAE)`
  * `rentangBerat.max = prediksiBerat + MAE`
* **Ringkasan Multi-Hari ($N$ hari):** Error agregat diskalakan secara statistik sebesar $\sqrt{N} \times \text{MAE}$ (bukan $N \times \text{MAE}$) agar rentang tetap realistis.
* **Rentang Omzet:** Dihitung *bottom-up* dari `rentangBerat.min` dan `rentangBerat.max` dikalikan `hargaEmasAcuan` + estimasi ongkos.

#### Request Body
Backend cukup mengirim tanggal target, harga emas acuan dari tabel `pengaturan`, dan agregasi harian minimal 7 hari terakhir dari tabel `transaksi`:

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
      "rentangBerat": {
        "min": 16.04,
        "max": 21.80
      },
      "estimasiOmzet": 41529400,
      "rentangOmzet": {
        "min": 35207800,
        "max": 47851000
      },
      "rincianOmzet": {
        "nilaiEmas": 40678000,
        "estimasiOngkos": 851400
      }
    }
  ],
  "ringkasanHorizon": {
    "totalPrediksiBerat": 18.92,
    "rentangTotalBerat": {
      "min": 16.04,
      "max": 21.80
    },
    "totalEstimasiOmzet": 41529400,
    "rentangTotalOmzet": {
      "min": 35207800,
      "max": 47851000
    },
    "rataRataBeratHarian": 18.92
  }
}
```

#### Error Responses
* `401 Unauthorized`: Header `X-API-Key` kosong atau salah.
* `422 Unprocessable Entity`: Format tanggal salah, `riwayatHarian < 7` hari, atau `horizonHari` di luar rentang `1–7`.

---

## 4. Panduan & Prompt Integrasi untuk Tim Fullstack (`A26-CS040/fullstack`)

Bagian ini dapat langsung digunakan oleh tim Fullstack (atau disalin sebagai prompt untuk AI coding assistant tim Fullstack) guna menggabungkan layanan forecasting ke backend & frontend tanpa hosting terpisah.

### Langkah Integrasi Cepat
1. **Salin Modul Forecasting ke `fullstack/ai/`:**
   * Dari repo `ai_engineer/service/`, salin file: `config.py`, `schemas_forecasting.py`, `fitur_forecasting.py`, `forecasting_router.py`.
   * Dari repo `ai_engineer/models/`, salin `forecasting_berat.joblib` ke `fullstack/ai/model/forecasting_berat.joblib`.
   * Pastikan `scikit-learn`, `pandas`, dan `numpy` tercantum di `fullstack/ai/requirements.txt`.
2. **Daftarkan Router di `fullstack/ai/app.py`:**
   * Panggil `load_forecasting_model()` di dalam `lifespan(app)` dan tambahkan `app.include_router(forecasting_router)`.
   * Dengan ini, `POST /analisis/transaksi` (anomali) dan `POST /prediksi/berat` (forecasting) berjalan bersamaan di port `8000` dengan `X-API-Key` yang sama.
3. **Query Agregasi di Backend Express (`backend/src/routes/analitik.js`):**
   * Ambil 7 hari terakhir transaksi `penjualan` dari tabel `transaksi` (`GROUP BY (waktu AT TIME ZONE 'Asia/Jakarta')::date`) + harga dari tabel `pengaturan` (`harga_baru`, `ongkos_bikin_per_gram`).
   * Panggil `POST ${config.aiUrl}/prediksi/berat` dengan timeout 4 detik dan *graceful fallback* jika layanan AI tidak aktif.
4. **Tampilan di Frontend React (`Dashboard.jsx` / `Laporan.jsx`):**
   * Tampilkan nilai utama sebagai rentang: **`{rentangBerat.min} – {rentangBerat.max} gram`** (beserta titik tengah `prediksiBerat` dan rentang omzet `rentangOmzet.min – rentangOmzet.max`).

### Prompt Siap Pakai untuk AI Assistant Tim Fullstack
```text
Tolong integrasikan endpoint forecasting penjualan emas (POST /prediksi/berat) dari repositori A26-CS040/ai_engineer ke proyek fullstack ini tanpa hosting terpisah:

1. Di folder `ai/`:
   - Gabungkan `config.py`, `schemas_forecasting.py`, `fitur_forecasting.py`, dan `forecasting_router.py` dari repo `ai_engineer/service/`, serta letakkan `forecasting_berat.joblib` di `ai/model/forecasting_berat.joblib`.
   - Daftarkan `load_forecasting_model()` pada `lifespan` dan `app.include_router(forecasting_router)` di `ai/app.py` agar berjalan satu server dengan `POST /analisis/transaksi` memakai `AI_API_KEY` yang sama.
   - Update `GET /kesehatan` untuk menyertakan status model forecasting.

2. Di `backend/src/routes/analitik.js`:
   - Tambahkan endpoint `GET /api/analitik/prediksi?hari=7` (khusus peran `owner`).
   - Query tabel `transaksi` (`jenis = 'penjualan'`) untuk 7 hari terakhir (zona waktu `Asia/Jakarta`) menjadi array `riwayatHarian` (`tanggal`, `totalBerat`, `totalPendapatan`, `jumlahTransaksi`, `hargaEmas`) dan ambil `harga_baru` + `ongkos_bikin_per_gram` dari tabel `pengaturan`.
   - Kirim ke `POST ${config.aiUrl}/prediksi/berat` dengan header `X-API-Key` dan `AbortSignal.timeout(4000)`. Jika gagal/offline, kembalikan response fallback yang aman tanpa menjatuhkan dashboard.

3. Di `frontend/`:
   - Tampilkan hasil prediksi pada Dashboard/Laporan sebagai **rentang estimasi** berbasis error model (`rentangBerat.min` s.d. `rentangBerat.max` gram dan `rentangOmzet.min` s.d. `rentangOmzet.max` Rupiah), bukan hanya satu angka tunggal.
```

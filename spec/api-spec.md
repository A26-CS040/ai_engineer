# Spesifikasi Kontrak API — Layanan Forecasting & AI Summary (A26-CS040)

**Versi Spec:** `v1.0-draft`  
**Protokol:** HTTP/1.1 + JSON (`Content-Type: application/json`)  
**Base URL Lokal:** `http://127.0.0.1:8001` *(atau terintegrasi di `8000` jika digabung dengan service anomali)*  
**Status:** Draft untuk Review (Belum Di-build)

---

## 1. Autentikasi & Header Umum

Mengikuti konvensi `fullstack/ai/app.py`:
* Semua endpoint **kecuali** `GET /kesehatan` wajib menyertakan header:
  ```http
  X-API-Key: <AI_API_KEY>
  ```
* Jika header tidak ada atau tidak cocok → **HTTP `401 Unauthorized`**:
  ```json
  {
    "detail": "Kunci API tidak valid."
  }
  ```

---

## 2. Daftar Endpoint

| Metode | Endpoint | Fungsi | Timeout Backend yang Disarankan |
| :--- | :--- | :--- | :---: |
| `GET` | `/kesehatan` | Cek status server, kesiapan model forecasting, dan status Gemini API | 2 detik |
| `POST` | `/prediksi/berat` | Prediksi `total_berat` (gram) & `estimasi_omzet` (Rp) untuk 1 hari atau *multi-day* (1–7 hari) | 4 detik |
| `POST` | `/ringkasan/harian` | Generate ringkasan naratif harian Bahasa Indonesia untuk *owner* via Gemini API | 12 detik |

*(Catatan: Endpoint `POST /analisis/transaksi` tetap berada di service deteksi anomali milik tim Fullstack.)*

---

## 3. Detail Spesifikasi Endpoint

### A. `GET /kesehatan`
Mengecek apakah service hidup dan artifact `.joblib` berhasil dimuat.

**Response `200 OK`:**
```json
{
  "status": "ok",
  "modelSiap": true,
  "versiModel": "ridge-baseline-v1",
  "geminiSiap": true,
  "pesan": "Model forecasting dan layanan ringkasan siap."
}
```

---

### B. `POST /prediksi/berat`
Memprediksi total berat emas terjual (`total_berat` dalam gram) untuk tanggal target berdasarkan data historis harian, lalu menghitung estimasi omzet (*bottom-up*).

#### Request Body
Backend cukup mengirim tanggal target, harga emas acuan, dan data historis 7 hari terakhir (diurutkan dari terlama ke terbaru, atau tanggal H-7 s.d. H-1):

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

**Aturan Field Request:**
* `tanggalTarget` *(string, wajib, `YYYY-MM-DD`)*: Tanggal pertama yang ingin diprediksi.
* `horizonHari` *(integer, opsional, default `1`, min `1`, max `7`)*: Jumlah hari prediksi ke depan. Untuk `horizonHari > 1`, prediksi hari berikutnya menggunakan hasil prediksi hari sebelumnya secara rekursif.
* `hargaEmasAcuan` *(number, wajib, > 0)*: Harga emas per gram saat ini (dari tabel `pengaturan`).
* `estimasiOngkosPerGram` *(number, opsional, default `0`)*: Ongkos bikin per gram (dari `pengaturan`).
* `rasioBarangBaru` *(float, opsional, default `0.25`, range `0.0–1.0`)*: Proporsi barang baru yang dikenai ongkos bikin untuk kalkulasi *bottom-up* omzet.
* `penandaMusiman` *(object, opsional)*: Jika tidak dikirim, otomatis diisi `isAkhirTahun = 1` untuk bulan 11–12 dan `0` untuk lainnya.
* `riwayatHarian` *(array, wajib, minimal `7` hari)*: Data agregat harian H-7 s.d. H-1 untuk membentuk fitur `lag1`, `lag7`, dan `rata7`.

#### Response `200 OK`
```json
{
  "versiModel": "ridge-baseline-v1",
  "sumberPrediksi": "ml_model",
  "satuanBerat": "gram",
  "prediksi": [
    {
      "tanggal": "2026-12-05",
      "prediksiBerat": 20.42,
      "estimasiOmzet": 44821900,
      "rincianOmzet": {
        "nilaiEmas": 43903000,
        "estimasiOngkos": 918900
      }
    }
  ],
  "ringkasanHorizon": {
    "totalPrediksiBerat": 20.42,
    "totalEstimasiOmzet": 44821900,
    "rataRataBeratHarian": 20.42
  }
}
```

*Catatan nilai `sumberPrediksi`:* `"ml_model"` (jika model `.joblib` digunakan) atau `"fallback_rata7"` (jika model belum siap dan sistem memakai rata-rata 7 hari terakhir).

#### Error Responses
* `422 Unprocessable Entity`: Format tanggal salah, `riwayatHarian` kurang dari 7 item, atau `horizonHari` di luar rentang `1–7`.

---

### C. `POST /ringkasan/harian`
Mengubah rekapitulasi keuangan aktual hari ini + hasil prediksi menjadi ringkasan naratif singkat berbahasa Indonesia untuk *owner* menggunakan **Google Gemini API**.

#### Request Body
```json
{
  "tanggal": "2026-12-04",
  "rekapAktual": {
    "totalPenjualanRupiah": 43800000,
    "totalBeratTerjual": 21.3,
    "jumlahTransaksiPenjualan": 12,
    "totalBuybackRupiah": 12500000,
    "totalBeratBuyback": 6.4,
    "jumlahTransaksiBuyback": 3,
    "saldoKasAkhir": 56300000,
    "kategoriTerlaris": "cincin",
    "selisihKas": 0,
    "selisihStokGram": 0.0,
    "jumlahAnomali": 1
  },
  "prediksiBesok": {
    "tanggal": "2026-12-05",
    "prediksiBerat": 20.42,
    "estimasiOmzet": 44821900
  }
}
```
*(Field `prediksiBesok` bersifat **opsional** — jika layanan forecasting sedang tidak tersedia, ringkasan tetap dibuat dari `rekapAktual` saja.)*

#### Response `200 OK`
```json
{
  "tanggal": "2026-12-04",
  "sumberRingkasan": "gemini_api",
  "modelLlm": "gemini-2.5-flash",
  "ringkasan": "Penjualan hari ini mencapai 21,30 gram (Rp43,80 juta) dari 12 transaksi dengan kategori cincin paling diminati. Terdapat 1 transaksi yang ditandai perlu diperiksa oleh owner, sementara posisi kas akhir berada di Rp56,30 juta tanpa selisih stok. Untuk besok, model memperkirakan permintaan sekitar 20,42 gram (~Rp44,82 juta), sehingga disarankan memastikan stok cincin tetap mencukupi.",
  "poinUtama": [
    "Total penjualan: 21,30 gram (Rp43,80 juta) | Buyback: 6,40 gram (Rp12,50 juta).",
    "Audit fisik: Saldo kas dan stok sesuai (selisih 0), terdapat 1 transaksi perlu diperiksa.",
    "Proyeksi besok: ~20,42 gram (estimasi omzet Rp44,82 juta)."
  ]
}
```

*Catatan Fallback:* Jika Gemini API gagal atau timeout, endpoint tetap mengembalikan HTTP `200 OK` dengan `"sumberRingkasan": "template_fallback"` berisi ringkasan terstruktur dari angka input.

---

## 4. Checklist Review Sebelum Build

Silakan periksa dan sesuaikan poin berikut sebelum kita masuk ke tahap implementasi (`build`):
1. **Penamaan & Bahasa Endpoint:** Apakah format endpoint berbahasa Indonesia (`/kesehatan`, `/prediksi/berat`, `/ringkasan/harian`) dan penamaan camelCase JSON sudah sesuai dengan kesepakatan bersama tim Fullstack?
2. **Penempatan Service:** Apakah ingin dibuat di folder `service/` di repo ini terlebih dahulu (port `8001`), atau langsung disatukan dengan struktur `fullstack/ai/` (port `8000`)?
3. **Horizon Prediksi:** Apakah `horizonHari` maksimal `7` hari sudah cukup untuk tampilan Dashboard / Laporan?
4. **Model Pilihan Awal:** Apakah untuk build awal kita bungkus `Ridge`/`Lasso` (Phase 2) atau `GradientBoosting` (Phase 1) dulu ke `.joblib` sebagai *placeholder* sambil menunggu hasil *hyperparameter tuning* di Phase berikutnya?

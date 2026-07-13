# 📊 PANDUAN DAN KONTEN SLIDE PRESENTASI
## Topik: Penerapan Logika Fuzzy pada Sistem Pendukung Keputusan Emosional AI Vtuber

> Dokumen ini berisi **10 slide** yang sesuai 1:1 dengan setiap instruksi `[LAYAR: Slide...]` pada dialog presentasi.
> Salin (copy-paste) teks di bawah ini ke **Canva / Google Slides / PowerPoint**.
> Slide yang TIDAK ada di daftar ini berarti menggunakan tampilan **kode editor** atau **terminal** (bukan slide).

---

## SLIDE 1 — Halaman Judul
**[Dialog: Presenter 1 — Pembuka]**

> Referensi dialog baris 19:
> `[LAYAR: Slide judul — "PENERAPAN LOGIKA FUZZY PADA SISTEM PENDUKUNG KEPUTUSAN EMOSIONAL AI VTUBER" beserta nama kelompok dan mata kuliah]`

**Konten Slide:**
* **Judul Utama:** PENERAPAN LOGIKA FUZZY PADA SISTEM PENDUKUNG KEPUTUSAN EMOSIONAL AI VTUBER
* **Sub-Judul:** Studi Kasus: LanChia AI — AI Vtuber Berbasis Discord
* **Mata Kuliah:** Kecerdasan Buatan
* **Nama Kelompok:** Kelompok [Nomor]
* **Anggota:**
  1. [Nama 1] — [NIM]
  2. [Nama 2] — [NIM]
  3. [Nama 3] — [NIM]
  4. [Nama 4] — [NIM]
  5. [Nama 5] — [NIM]
* **Dosen Pengampu:** [Nama Dosen]

---

## SLIDE 2 — Latar Belakang (Bullet Points)
**[Dialog: Presenter 1 — Latar Belakang]**

> Referensi dialog baris 26:
> `[LAYAR: Slide berisi poin-poin latar belakang — bisa berupa bullet list sederhana]`

**Konten Slide:**
* **Masalah:**
  * Chatbot konvensional merespon secara datar dan tidak peka emosi
  * Interaksi AI Vtuber membutuhkan kedekatan emosional dengan penonton
* **Kenapa Logika Fuzzy?**
  * Emosi manusia tidak bersifat biner (0 atau 1)
  * Emosi memiliki gradasi — "agak senang", "sedikit sedih", "netral tapi condong positif"
  * Logika Fuzzy mampu menangkap nilai **di antara** 0 dan 1

---

## SLIDE 3 — Gambaran Umum Proyek LanChia AI
**[Dialog: Presenter 1 — Pengenalan Proyek]**

> Referensi dialog baris 36:
> `[LAYAR: Slide berisi gambaran umum proyek LanChia AI — logo/screenshot jika ada]`

**Konten Slide:**
* **Nama Proyek:** LanChia AI
* **Platform:** Bot Discord (discord.py)
* **Model Bahasa:** Gemma 2 (via Ollama lokal)
* **Fitur Utama:** Emosi AI ditentukan secara dinamis menggunakan Fuzzy Logic Mamdani
* **Persona AI:** Gabungan kepribadian:
  * **Nijika Ijichi** (Bocchi the Rock) — Ceria, suportif, suka musik
  * **Momo Ayase** (Dandadan) — Ceplas-ceplos, protektif, percaya supernatural
* **4 Kategori Emosi Output:** Sedih → Netral → Senang → Antusias
* *(Sertakan screenshot bot Discord / logo LanChia jika ada)*

---

## SLIDE 4 — Diagram Alur Fuzzy Logic Mamdani
**[Dialog: Presenter 2 — Teori Fuzzy]**

> Referensi dialog baris 54:
> `[LAYAR: Slide berisi diagram alur: Input → Fuzzifikasi → Inferensi → Defuzzifikasi → Output]`

**Konten Slide (Diagram Alur):**
```
┌─────────────────┐     ┌──────────────┐     ┌──────────────┐     ┌────────────────┐     ┌─────────────┐
│   INPUT CRISP   │────▶│ FUZZIFIKASI  │────▶│  INFERENSI   │────▶│ DEFUZZIFIKASI  │────▶│   OUTPUT    │
│                 │     │              │     │              │     │                │     │             │
│ • Sentimen      │     │ Fungsi       │     │ 11 Rules     │     │ Weighted       │     │ Skor Emosi  │
│   (0-100)       │     │ Keanggotaan  │     │ IF-THEN      │     │ Average        │     │ (0-100)     │
│ • Frekuensi     │     │ Segitiga     │     │ AND=MIN      │     │ y*=Σ(µ×peak)   │     │             │
│   (0-100)       │     │              │     │ OR=MAX       │     │   /Σ(µ)        │     │ → Kategori  │
└─────────────────┘     └──────────────┘     └──────────────┘     └────────────────┘     │   Emosi     │
                                                                                         └─────────────┘
```

---

## SLIDE 5 — Variabel Input: Sentimen & Frekuensi
**[Dialog: Presenter 2 — Penjelasan Input]**

> Referensi dialog baris 64:
> `[LAYAR: Slide berisi penjelasan dua variabel input — Sentimen (0–100) dan Frekuensi Interaksi (0–100)]`

**Konten Slide:**
* **Input 1: Sentimen Pesan (0 – 100)**
  * Dianalisis dari kata kunci dalam pesan user
  * Kata positif: "makasih", "keren", "bagus", "suka" → skor naik
  * Kata negatif: "bodoh", "jelek", "males", "bosan" → skor turun
  * Tidak ada kata kunci → skor 50 (netral)
* **Input 2: Frekuensi Interaksi (0 – 100)**
  * Dihitung dari jumlah pesan user dalam 24 jam terakhir di database
  * Semakin sering chat → nilai semakin tinggi
* **Analogi:** Seperti teman — jika sering ngobrol dan bilang hal baik, pasti senang. Jika jarang chat lalu bilang kasar, pasti sedih.

---

## SLIDE 6 — Grafik Fungsi Keanggotaan Segitiga
**[Dialog: Presenter 2 — Fuzzifikasi]**

> Referensi dialog baris 74:
> `[LAYAR: Slide berisi grafik fungsi keanggotaan segitiga — tunjukkan himpunan Negatif, Netral, Positif untuk Sentimen]`

**Konten Slide (Gambar Grafik):**
```
µ(x)
1.0 ┤ ╲  Negatif        Netral          Positif  ╱
    │  ╲  (0,0,45)    (30,50,70)    (55,100,100)╱
    │   ╲              /╲              ╱
0.5 ┤    ╲            /  ╲            ╱
    │     ╲          /    ╲          ╱
    │      ╲        /      ╲        ╱
0.0 ┤───────╲──────/────────╲──────/───────────
    0      20     30  50   70     80      100
                  Sentimen Pesan
```
* **Rumus:** µ(x) = (x − a) / (b − a) untuk kaki kiri, µ(x) = (c − x) / (c − b) untuk kaki kanan
* **Contoh:** Sentimen = 75 → µ_negatif = 0, µ_netral = 0, µ_positif = 0.44

---

## SLIDE 7 — Tabel Aturan Fuzzy IF-THEN
**[Dialog: Presenter 2 — Inferensi]**

> Referensi dialog baris 89:
> `[LAYAR: Slide berisi tabel aturan fuzzy — minimal 4-5 contoh rules]`

**Konten Slide (Tabel):**

| No | Sentimen | Operator | Frekuensi | → Emosi | Fungsi |
|----|----------|----------|-----------|---------|--------|
| R1 | Negatif | **AND** | Jarang | **Sedih** | MIN |
| R2 | Negatif | **AND** | Sedang | **Sedih** | MIN |
| R3 | Negatif | **AND** | Sering | **Netral** | MIN |
| R4 | Netral | **AND** | Jarang | **Netral** | MIN |
| R5 | Netral | **AND** | Sedang | **Netral** | MIN |
| R6 | Netral | **AND** | Sering | **Senang** | MIN |
| R7 | Positif | **AND** | Jarang | **Senang** | MIN |
| R8 | Positif | **AND** | Sedang | **Senang** | MIN |
| R9 | Positif | **AND** | Sering | **Antusias** | MIN |
| R10 | Positif | **OR** | Sering | **Senang** | MAX |
| R11 | Negatif | **OR** | Jarang | **Netral** | MAX |

---

## SLIDE 8 — Rumus Defuzzifikasi Weighted Average
**[Dialog: Presenter 2 — Defuzzifikasi]**

> Referensi dialog baris 106:
> `[LAYAR: Slide berisi rumus Weighted Average: y* = Σ(µ × peak) / Σ(µ)]`

**Konten Slide:**
* **Metode:** Weighted Average
* **Rumus:**

```
         Σ (µᵢ × peakᵢ)
  y* = ─────────────────
              Σ µᵢ
```

* **Nilai Peak Output:**
  * Sedih = 15
  * Netral = 45
  * Senang = 70
  * Antusias = 95
* **Kategori Berdasarkan Skor:**
  * Skor 0–24 → **SEDIH**
  * Skor 25–49 → **NETRAL**
  * Skor 50–74 → **SENANG**
  * Skor 75–100 → **ANTUSIAS**

---

## SLIDE 9 — Kesimpulan
**[Dialog: Presenter 5 — Penutup]**

> Referensi dialog baris 277:
> `[LAYAR: Slide kesimpulan dengan poin-poin utama]`

**Konten Slide:**
1. **Logika Fuzzy Mamdani** terbukti cocok untuk menentukan emosi AI karena mampu menangkap **gradasi** emosi yang tidak bisa ditangkap oleh logika biner biasa.
2. Dengan dua variabel input — sentimen pesan dan frekuensi interaksi — sistem menghasilkan **empat kategori emosi** yang berbeda secara dinamis.
3. Integrasi fuzzy logic ke bot Discord membuat respons AI menjadi **lebih natural**, karena gaya bicara berubah menyesuaikan konteks emosional secara real-time.
4. Metode ini bisa dikembangkan lebih lanjut dengan menambah **variabel input** (waktu chat, topik pembicaraan) atau menambah **jumlah rules** untuk akurasi lebih tinggi.

---

## SLIDE 10 — Penutup / Terima Kasih
**[Dialog: Presenter 5 — Closing]**

> Referensi dialog baris 289:
> `[LAYAR: Slide penutup — "Terima Kasih" dengan nama kelompok]`

**Konten Slide:**
* **Teks Utama:** Terima Kasih
* **Sub-Teks:** Kelompok [Nomor] — Kecerdasan Buatan 2026
* **Anggota:**
  1. [Nama 1]
  2. [Nama 2]
  3. [Nama 3]
  4. [Nama 4]
  5. [Nama 5]
* **Catatan Bawah:** "Apabila ada pertanyaan, kami siap berdiskusi."

---

## 📋 RINGKASAN: SLIDE vs KODE EDITOR vs TERMINAL

| Presenter | Tampilan | Jumlah |
|-----------|----------|--------|
| **Presenter 1** | Slide 1, 2, 3 | 3 slide |
| **Presenter 2** | Slide 4, 5, 6, 7, 8 | 5 slide |
| **Presenter 3** | Kode Editor (fuzzy_emotion.py) | 0 slide, 7× scroll kode |
| **Presenter 4** | Kode Editor (dataset + lanchia.py) | 0 slide, 4× buka file |
| **Presenter 5** | Terminal demo + Slide 9, 10 | 2 slide + 3× demo terminal |
| **TOTAL** | | **10 slide** |

# Penjelasan Implementasi Logika Fuzzy — Fuzzy Emotion Engine
### Proyek: LanChia AI Vtuber | Metode: Mamdani | Defuzzifikasi: Weighted Average

---

## Gambaran Umum

Sistem ini menggunakan **Logika Fuzzy Metode Mamdani** untuk menentukan **emosi** AI Vtuber secara dinamis. Emosi yang dihasilkan mengubah gaya bahasa respons bot di Discord, sehingga bot terasa "hidup" dan tidak kaku.

```
┌─────────────────────────────────────────────────────────────┐
│  User kirim pesan di Discord                                │
│         │                                                   │
│         ▼                                                   │
│  ┌─────────────┐                                            │
│  │   INPUT      │  Sentimen = 100, Frekuensi = 80           │
│  └──────┬──────┘                                            │
│         ▼                                                   │
│  ┌─────────────┐                                            │
│  │ FUZZIFIKASI  │  µ_positif = 1.0, µ_sering = 0.5          │
│  └──────┬──────┘                                            │
│         ▼                                                   │
│  ┌─────────────┐                                            │
│  │  INFERENSI   │  R9: min(1.0, 0.5) = 0.5 → Antusias      │
│  └──────┬──────┘                                            │
│         ▼                                                   │
│  ┌─────────────┐                                            │
│  │DEFUZZIFIKASI │  y* = (0.5×95 + 1.0×70) / (0.5+1.0)      │
│  │(Weighted Avg)│     = 117.5 / 1.5 = 78.33                │
│  └──────┬──────┘                                            │
│         ▼                                                   │
│  ┌─────────────┐                                            │
│  │   OUTPUT     │  Skor = 78.33 → Emosi: ANTUSIAS           │
│  └──────┬──────┘                                            │
│         ▼                                                   │
│  Bot menjawab dengan gaya ceria dan bersemangat!            │
└─────────────────────────────────────────────────────────────┘
```

**File kode**: [fuzzy_emotion.py](file:///H:/Projek/LanChia_AI/fuzzy_emotion.py)

---

## Langkah 1 — INPUT

### Di Materi Dosen
> Input berupa nilai tegas (crisp), misalnya Temperatur = 65°F dan Kondisi Langit = 25%.

### Di Kode Kita

Kita punya **2 variabel input**:

| Variabel | Rentang | Sumber Data | Contoh |
|----------|---------|-------------|--------|
| **Sentimen Pesan** | 0 – 100 | Analisis keyword dari teks pesan user | "Kamu keren!" → Sentimen = 100 |
| **Frekuensi Interaksi** | 0 – 100 | Jumlah pesan user di database (24 jam terakhir) | 80 pesan → Frekuensi = 80 |

### Kode yang relevan:

```python
# fuzzy_emotion.py — fungsi analisis_sentimen()

KATA_POSITIF = ["makasih", "keren", "hebat", "mantap", "lucu", ...]
KATA_NEGATIF = ["bodoh", "jelek", "benci", "marah", "kecewa", ...]

def analisis_sentimen(pesan):
    skor_positif = jumlah kata positif dalam pesan
    skor_negatif = jumlah kata negatif dalam pesan
    rasio = skor_positif / (skor_positif + skor_negatif)
    return rasio * 100   # → nilai 0-100
```

```python
# database.py — fungsi get_user_message_count()
# Menghitung berapa kali user kirim pesan dalam 24 jam terakhir
def get_user_message_count(self, user_id, hours=24):
    SELECT COUNT(*) FROM chat_logs
    WHERE user_id = ? AND timestamp >= datetime('now', '-24 hours')
```

---

## Langkah 2 — FUZZIFIKASI

### Di Materi Dosen
> Mengubah nilai crisp menjadi **derajat keanggotaan** menggunakan **Fungsi Keanggotaan Segitiga**:
> - Jika x <= a atau x >= c, maka µ(x) = 0
> - Jika a < x <= b, maka µ(x) = (x-a) / (b-a)
> - Jika b < x < c, maka µ(x) = (c-x) / (c-b)

### Di Kode Kita

#### Fungsi Keanggotaan Segitiga:

```python
# fuzzy_emotion.py — fungsi keanggotaan_segitiga()

def keanggotaan_segitiga(x, a, b, c):
    # Rumus sesuai materi:
    if x <= a or x >= c:
        return 0.0                    # Di luar segitiga
    elif a < x <= b:
        return (x - a) / (b - a)      # Kaki kiri (naik)
    else:  # b < x < c
        return (c - x) / (c - b)      # Kaki kanan (turun)
```

#### Himpunan Fuzzy yang Didefinisikan:

**Input 1 — Sentimen (0-100):**

```
µ(x)
1.0 |\                   /\                    /
    | \                 /  \                  /
    |  \               /    \                /
    |   \             /      \              /
0.0 |____\___________/________\____________/____
    0    45          30  50  70           55   100
      NEGATIF          NETRAL            POSITIF
     [0, 0, 45]      [30, 50, 70]      [55, 100, 100]
```

**Input 2 — Frekuensi (0-100):**

```
µ(x)
1.0 |\                   /\                    /
    | \                 /  \                  /
    |  \               /    \                /
    |   \             /      \              /
0.0 |____\___________/________\____________/____
    0    40          25  50  75           60   100
      JARANG           SEDANG             SERING
     [0, 0, 40]      [25, 50, 75]      [60, 100, 100]
```

**Output — Emosi (0-100):**

```
µ(x)
1.0 |  /\          /\          /\           /\
    | /  \        /  \        /  \         /  \
    |/    \      /    \      /    \       /    \
    |      \    /      \    /      \     /      \
0.0 |_______\__/________\__/________\___/________\
    0  15  35  25  45  65  50  70  85  75  95  100
      SEDIH      NETRAL     SENANG      ANTUSIAS
    [0,15,35]  [25,45,65]  [50,70,85]  [75,95,100]
```

#### Contoh Perhitungan Fuzzifikasi:

> **Input**: Sentimen = 100 (pesan "Makasih kamu keren!"), Frekuensi = 80

**Sentimen = 100:**
- µ\_negatif(100) = 0 ← karena 100 >= 45
- µ\_netral(100) = 0 ← karena 100 >= 70
- µ\_positif(100) = 1.0 ← karena 100 >= b=100 (puncak)

**Frekuensi = 80:**
- µ\_jarang(80) = 0 ← karena 80 >= 40
- µ\_sedang(80) = 0 ← karena 80 >= 75
- µ\_sering(80) = (80-60)/(100-60) = 20/40 = **0.5**

---

## Langkah 3 — INFERENSI (Aturan IF-THEN)

### Di Materi Dosen
> Aturan "Jika-Maka" menggunakan:
> - **Operator AND** → µA∩B = min(µA(x), µB(x))
> - **Operator OR** → µA∪B = max(µA(x), µB(x))

### Di Kode Kita

#### Tabel Aturan Fuzzy (11 Rules):

| No | Aturan | Operator | Output |
|----|--------|----------|--------|
| R1 | Jika Sentimen **Negatif** AND Frekuensi **Jarang** | AND (MIN) | **Sedih** |
| R2 | Jika Sentimen **Negatif** AND Frekuensi **Sedang** | AND (MIN) | **Sedih** |
| R3 | Jika Sentimen **Negatif** AND Frekuensi **Sering** | AND (MIN) | **Netral** |
| R4 | Jika Sentimen **Netral** AND Frekuensi **Jarang** | AND (MIN) | **Netral** |
| R5 | Jika Sentimen **Netral** AND Frekuensi **Sedang** | AND (MIN) | **Netral** |
| R6 | Jika Sentimen **Netral** AND Frekuensi **Sering** | AND (MIN) | **Senang** |
| R7 | Jika Sentimen **Positif** AND Frekuensi **Jarang** | AND (MIN) | **Senang** |
| R8 | Jika Sentimen **Positif** AND Frekuensi **Sedang** | AND (MIN) | **Senang** |
| R9 | Jika Sentimen **Positif** AND Frekuensi **Sering** | AND (MIN) | **Antusias** |
| R10 | Jika Sentimen **Positif** OR Frekuensi **Sering** | OR (MAX) | **Senang** |
| R11 | Jika Sentimen **Negatif** OR Frekuensi **Jarang** | OR (MAX) | **Netral** |

```python
# fuzzy_emotion.py — fungsi inferensi()

# Operator AND → ambil MINIMUM
r1 = min(derajat['sentimen_negatif'], derajat['frekuensi_jarang'])  # → Sedih
r9 = min(derajat['sentimen_positif'], derajat['frekuensi_sering'])  # → Antusias

# Operator OR → ambil MAXIMUM
r10 = max(derajat['sentimen_positif'], derajat['frekuensi_sering']) # → Senang
```

#### Contoh Perhitungan Inferensi:

> Dari fuzzifikasi sebelumnya: µ\_positif = 1.0, µ\_sering = 0.5

| Rule | Perhitungan | Hasil | Output |
|------|------------|-------|--------|
| R9 | min(µ\_positif, µ\_sering) = min(1.0, 0.5) | **0.5** | Antusias |
| R10 | max(µ\_positif, µ\_sering) = max(1.0, 0.5) | **1.0** | Senang |

Rules lain: µ = 0 (tidak aktif karena µ\_negatif, µ\_netral, µ\_jarang, µ\_sedang semuanya 0)

---

## Langkah 4 — DEFUZZIFIKASI (Weighted Average)

### Di Materi Dosen
> Rumus Weighted Average:
>
> y* = Σ(µ(x) × x) / Σ(µ(x))

### Di Kode Kita

```python
# fuzzy_emotion.py — fungsi defuzzifikasi()

# Nilai peak (puncak) setiap himpunan output:
#   Sedih = 15, Netral = 45, Senang = 70, Antusias = 95

# Weighted Average:
# y* = Σ(µ × peak) / Σ(µ)

pembilang = 0.0  # Σ(µ × peak)
penyebut  = 0.0  # Σ(µ)

for emosi, kekuatan in emosi_max.items():
    peak = self.emosi_peak[emosi]       # Nilai puncak himpunan output
    pembilang += kekuatan * peak        # µ × x
    penyebut  += kekuatan               # µ

skor = pembilang / penyebut             # y*
```

#### Contoh Perhitungan Defuzzifikasi:

> Dari inferensi: R9 → Antusias (µ=0.5), R10 → Senang (µ=1.0)

```
y* = (µ_antusias × peak_antusias) + (µ_senang × peak_senang)
     ─────────────────────────────────────────────────────────
                    µ_antusias + µ_senang

y* = (0.5 × 95) + (1.0 × 70)
     ────────────────────────
          0.5 + 1.0

y* = 47.5 + 70.0     117.5
     ──────────── = ─────── = 78.33
        1.5           1.5
```

**Hasil: Skor Emosi = 78.33 → Kategori: ANTUSIAS**

> Perhatikan cara kerjanya identik dengan contoh di materi yang menghitung kecepatan kendaraan (63.24 mph). Hanya konteksnya yang berbeda: di sana kecepatan, di sini emosi.

---

## Integrasi ke Bot Discord

Fuzzy Emotion Engine **bukan hanya script terpisah** — ia terintegrasi langsung ke bot:

```python
# lanchia.py — di dalam event on_message()

# 1. Ambil frekuensi user dari database
frekuensi = db.get_user_message_count(str(message.author.id))

# 2. Jalankan Fuzzy Emotion Engine
hasil_emosi = emotion_engine.proses(prompt, frekuensi)

# 3. Modifikasi prompt AI berdasarkan emosi
#    Contoh jika emosi = ANTUSIAS:
#    "Kamu LanChia. Kamu sedang sangat antusias dan bersemangat!
#     Jawab dengan penuh energi dan keceriaan!"
resp = await ask_ollama(prompt, emosi_prompt=hasil_emosi['prompt_modifier'])

# 4. Bot merespons dengan gaya sesuai emosi
await message.channel.send(resp)
```

**Efek nyata**: Prompt ke AI (Ollama) berubah secara dinamis berdasarkan hasil fuzzy, sehingga respons bot bervariasi sesuai konteks percakapan.

---

## Hasil Pengujian

| Skenario | Sentimen | Frekuensi | Skor Fuzzy | Emosi |
|----------|:--------:|:---------:|:----------:|:-----:|
| "Makasih kamu keren banget!" | 100 | 80 | **78.33** | ANTUSIAS |
| "Kamu bodoh, salah semua" | 0 | 10 | **32.14** | NETRAL |
| "Halo, apa kabar?" | 50 | 50 | **45.00** | NETRAL |
| "wkwkwk lucu mantap" | 100 | 65 | **72.78** | SENANG |
| "males ah bosan capek" | 0 | 5 | **31.00** | NETRAL |

---

## Ringkasan Pemetaan Materi ke Kode

| Konsep di Materi | Implementasi di Kode | File |
|---|---|---|
| Fungsi Keanggotaan Segitiga | `keanggotaan_segitiga(x, a, b, c)` | fuzzy_emotion.py |
| Himpunan Fuzzy | `sentimen_sets`, `frekuensi_sets`, `emosi_sets` | fuzzy_emotion.py |
| Fuzzifikasi | `FuzzyEmotionEngine.fuzzifikasi()` | fuzzy_emotion.py |
| Aturan IF-THEN | `FuzzyEmotionEngine.inferensi()` — 11 rules | fuzzy_emotion.py |
| Operator AND (MIN) | `min(µA, µB)` — Rules R1 s.d. R9 | fuzzy_emotion.py |
| Operator OR (MAX) | `max(µA, µB)` — Rules R10, R11 | fuzzy_emotion.py |
| Defuzzifikasi Weighted Average | `FuzzyEmotionEngine.defuzzifikasi()` | fuzzy_emotion.py |
| Integrasi ke sistem nyata | Modifikasi `on_message()` dan `ask_ollama()` | lanchia.py |
| Data input dari database | `get_user_message_count()` | database.py |

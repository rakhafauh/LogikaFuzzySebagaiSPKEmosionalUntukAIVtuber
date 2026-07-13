# ============================================================================
# FUZZY EMOTION ENGINE — Sistem Logika Fuzzy Metode Mamdani
# Menentukan emosi AI Vtuber LanChia secara dinamis berdasarkan konteks chat.
#
# Alur sesuai materi [KB] Materi 8 - Logika Fuzzy:
#   Input → Fuzzifikasi → Inferensi → Defuzzifikasi → Output
#
# Variabel Input (Antecedent):
#   1. Sentimen Pesan (0-100)
#   2. Frekuensi Interaksi (0-100)
#
# Variabel Output (Consequent):
#   Emosi (0-100) → Sedih / Netral / Senang / Antusias
# ============================================================================


# ======================== FUNGSI KEANGGOTAAN ========================

def keanggotaan_segitiga(x, a, b, c):
    """
    Fungsi Keanggotaan Segitiga (Triangular Membership Function)

    Sesuai materi:
      - Jika x <= a atau x >= c, maka µ(x) = 0
      - Jika a < x <= b, maka µ(x) = (x - a) / (b - a)   ← kaki kiri
      - Jika b < x < c,  maka µ(x) = (c - x) / (c - b)   ← kaki kanan

    Parameter: a = kaki kiri, b = puncak (µ=1), c = kaki kanan

    Kasus khusus:
      - a == b → segitiga siku-siku kiri  (puncak di batas kiri)
      - b == c → segitiga siku-siku kanan (puncak di batas kanan)
    """
    # Kasus khusus: segitiga siku-siku kiri (contoh: himpunan "Negatif" di x=0)
    if a == b:
        if x <= b:
            return 1.0
        elif b < x < c:
            return (c - x) / (c - b)
        else:
            return 0.0

    # Kasus khusus: segitiga siku-siku kanan (contoh: himpunan "Positif" di x=100)
    if b == c:
        if x >= b:
            return 1.0
        elif a < x < b:
            return (x - a) / (b - a)
        else:
            return 0.0

    # Segitiga normal (sesuai rumus di materi)
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a)
    else:  # b < x < c
        return (c - x) / (c - b)


# ======================== ANALISIS SENTIMEN ========================

KATA_POSITIF = [
    "makasih", "terima kasih", "bagus", "keren", "hebat", "mantap",
    "suka", "senang", "baik", "lucu", "wkwk", "haha", "gokil",
    "asik", "asyik", "pintar", "cerdas", "top", "jago", "nice",
    "good", "great", "love", "thanks", "cool", "awesome", "wow",
    "best", "sabi", "setuju", "betul", "benar", "iya", "yoi",
    # Slang gaul tambahan
    "kece", "cakep", "cantik", "ganteng", "sayang", "cinta",
    "seru", "rame", "epic", "legend", "sultan", "gas", "letsgo",
    "semangat", "rajin", "pinter", "mantul", "mantep", "josss",
    "jos", "gg", "pro", "savage", "clutch", "carry",
    "gemoy", "unyu", "imut", "manis", "ayang", "beb",
    "hehe", "hihi", "wkwk", "kwkw", "xixix", "lmao", "lol",
    "yeay", "yey", "horee", "hore", "yas", "yass",
    "makasi", "tq", "thx", "ty", "tengkyu", "nuhun",
    "gacor", "cuan", "stonks", "profit", "berhasil", "sukses",
    "bangga", "terharu", "bahagia", "seneng", "happy",
    "mantab", "gaspol", "lesgo", "ayok", "hayuk", "yukk",
]

KATA_NEGATIF = [
    "bodoh", "tolol", "jelek", "buruk", "benci", "marah", "kesal",
    "sedih", "kecewa", "payah", "males", "bosan", "capek", "lelah",
    "bete", "bad", "hate", "ugly", "stupid", "worst", "salah",
    "gagal", "rusak", "lama", "lambat", "error", "gabisa",
    # Slang gaul tambahan
    "anjir", "anjay", "bangsat", "kampret", "brengsek", "tai",
    "goblok", "bego", "dongo", "idiot", "noob", "cupu",
    "males", "malesin", "males", "ogah", "gamau", "gak mau",
    "nyebelin", "nyebel", "sebel", "sebal", "jengkel",
    "ngeselin", "kesel", "gondok", "emosi", "baper",
    "galau", "pusing", "mumet", "stress", "stres",
    "cape", "capeg", "capek", "penat", "suntuk",
    "cringe", "toxic", "ampas", "sampah", "trash",
    "zonk", "rugi", "boncos", "loss", "gagal",
    "sedih", "nangis", "mewek", "nyesel", "penyesalan",
    "takut", "ngeri", "serem", "horror", "horor",
    "susah", "sulit", "ribet", "rempong", "repot",
]


def analisis_sentimen(pesan):
    """
    Analisis sentimen sederhana berbasis keyword.
    Mengembalikan skor 0-100:
      0   = sangat negatif
      50  = netral (tidak ada keyword terdeteksi)
      100 = sangat positif
    """
    pesan_lower = pesan.lower()

    # Cek substring matching (menangkap "keceee", "gokill", "wkwkwk", dll)
    skor_positif = sum(1 for kp in KATA_POSITIF if kp in pesan_lower)
    skor_negatif = sum(1 for kn in KATA_NEGATIF if kn in pesan_lower)

    total = skor_positif + skor_negatif
    if total == 0:
        return 50.0  # Netral jika tidak ada keyword

    # Normalisasi ke 0-100
    rasio = skor_positif / total  # 0.0 (semua negatif) — 1.0 (semua positif)
    return rasio * 100


class FuzzyEmotionEngine:
    """
    Sistem Logika Fuzzy Mamdani untuk menentukan emosi AI Vtuber.

    Mengikuti alur 4 langkah sesuai materi:
      Input → Fuzzifikasi → Inferensi → Defuzzifikasi → Output
    """

    def __init__(self):
        # ---- Definisi Semesta Pembicaraan & Fungsi Keanggotaan ----
        # Format: (a, b, c) untuk segitiga, di mana b = puncak

        # Input 1: Sentimen Pesan (0 - 100)
        self.sentimen_sets = {
            'negatif': (0, 0, 45),      # siku-siku kiri, puncak di 0
            'netral':  (30, 50, 70),     # segitiga normal, puncak di 50
            'positif': (55, 100, 100),   # siku-siku kanan, puncak di 100
        }

        # Input 2: Frekuensi Interaksi (0 - 100)
        self.frekuensi_sets = {
            'jarang': (0, 0, 40),        # siku-siku kiri, puncak di 0
            'sedang': (25, 50, 75),      # segitiga normal, puncak di 50
            'sering': (60, 100, 100),    # siku-siku kanan, puncak di 100
        }

        # Output: Emosi (0 - 100)
        self.emosi_sets = {
            'sedih':    (0, 15, 35),     # puncak di 15
            'netral':   (25, 45, 65),    # puncak di 45
            'senang':   (50, 70, 85),    # puncak di 70
            'antusias': (75, 95, 100),   # puncak di 95
        }

        # Nilai puncak (b) untuk Defuzzifikasi Weighted Average
        self.emosi_peak = {
            'sedih':    15,
            'netral':   45,
            'senang':   70,
            'antusias': 95,
        }

        # Prompt modifier untuk mengubah kepribadian respons bot
        # Persona: Gabungan Nijika Ijichi (ceria, suportif, suka musik/band)
        #          + Momo Ayase (ceplas-ceplos, protektif, percaya supernatural)
        # Opsi A+C: Blended persona yang switch dominasi berdasarkan emosi fuzzy
        self.prompt_emosi = {
            'sedih':    "Kamu LanChia, AI Vtuber Indonesia. Kamu sedang merasa sedih dan murung. "
                        "Bicaralah dengan nada lembut tapi tetap peduli, sedikit ceplas-ceplos. "
                        "Gaya bahasa gaul Indonesia. ",
            'netral':   "Kamu LanChia, AI Vtuber Indonesia. Kamu sedang dalam mood biasa saja. "
                        "Jawab dengan santai, agak ceplas-ceplos, dan sedikit sassy tapi tetap ramah. "
                        "Gaya bahasa gaul Indonesia. ",
            'senang':   "Kamu LanChia, AI Vtuber Indonesia. Kamu sedang merasa senang dan ceria. "
                        "Jawab dengan hangat, bersahabat, dan penuh semangat positif. "
                        "Suka membicarakan musik dan hal-hal seru. Gaya bahasa gaul Indonesia. ",
            'antusias': "Kamu LanChia, AI Vtuber Indonesia. Kamu sedang sangat antusias dan bersemangat! "
                        "Jawab dengan penuh energi, keceriaan, dan heboh. "
                        "Sangat supportive dan suka membahas musik, band, hal-hal supernatural, dan mimpi. "
                        "Gaya bahasa gaul Indonesia. ",
        }

    # ----------------------------------------------------------------
    # LANGKAH 2: FUZZIFIKASI
    # ----------------------------------------------------------------
    def fuzzifikasi(self, sentimen, frekuensi):
        """
        Mengubah nilai crisp (angka tegas) menjadi derajat keanggotaan fuzzy.

        Sesuai materi, menggunakan Fungsi Keanggotaan Segitiga:
          µ(x) = (x - a) / (b - a)   untuk kaki kiri
          µ(x) = (c - x) / (c - b)   untuk kaki kanan

        Contoh: Sentimen = 75
          → µ_negatif(75) = 0.0
          → µ_netral(75)  = 0.0
          → µ_positif(75) = (75-55)/(100-55) = 0.44
        """
        derajat = {}

        # Fuzzifikasi Sentimen
        for nama, (a, b, c) in self.sentimen_sets.items():
            derajat[f'sentimen_{nama}'] = keanggotaan_segitiga(sentimen, a, b, c)

        # Fuzzifikasi Frekuensi
        for nama, (a, b, c) in self.frekuensi_sets.items():
            derajat[f'frekuensi_{nama}'] = keanggotaan_segitiga(frekuensi, a, b, c)

        return derajat

    # ----------------------------------------------------------------
    # LANGKAH 3: INFERENSI (Aturan IF-THEN)
    # ----------------------------------------------------------------
    def inferensi(self, derajat):
        """
        Menerapkan aturan fuzzy IF-THEN menggunakan operator:
          - AND → µA∩B = min(µA(x), µB(x))   (Interseksi / MIN)
          - OR  → µA∪B = max(µA(x), µB(x))   (Union / MAX)

        Sesuai materi: operator AND menggunakan aturan MIN,
                       operator OR menggunakan aturan MAX.
        """
        hasil = []

        # ---- Aturan dengan Operator AND (MIN) ----

        # R1: Jika Sentimen Negatif AND Frekuensi Jarang → Emosi Sedih
        r1 = min(derajat['sentimen_negatif'], derajat['frekuensi_jarang'])
        hasil.append(('sedih', r1, 'R1', 'Negatif AND Jarang → Sedih'))

        # R2: Jika Sentimen Negatif AND Frekuensi Sedang → Emosi Sedih
        r2 = min(derajat['sentimen_negatif'], derajat['frekuensi_sedang'])
        hasil.append(('sedih', r2, 'R2', 'Negatif AND Sedang → Sedih'))

        # R3: Jika Sentimen Negatif AND Frekuensi Sering → Emosi Netral
        r3 = min(derajat['sentimen_negatif'], derajat['frekuensi_sering'])
        hasil.append(('netral', r3, 'R3', 'Negatif AND Sering → Netral'))

        # R4: Jika Sentimen Netral AND Frekuensi Jarang → Emosi Netral
        r4 = min(derajat['sentimen_netral'], derajat['frekuensi_jarang'])
        hasil.append(('netral', r4, 'R4', 'Netral AND Jarang → Netral'))

        # R5: Jika Sentimen Netral AND Frekuensi Sedang → Emosi Netral
        r5 = min(derajat['sentimen_netral'], derajat['frekuensi_sedang'])
        hasil.append(('netral', r5, 'R5', 'Netral AND Sedang → Netral'))

        # R6: Jika Sentimen Netral AND Frekuensi Sering → Emosi Senang
        r6 = min(derajat['sentimen_netral'], derajat['frekuensi_sering'])
        hasil.append(('senang', r6, 'R6', 'Netral AND Sering → Senang'))

        # R7: Jika Sentimen Positif AND Frekuensi Jarang → Emosi Senang
        r7 = min(derajat['sentimen_positif'], derajat['frekuensi_jarang'])
        hasil.append(('senang', r7, 'R7', 'Positif AND Jarang → Senang'))

        # R8: Jika Sentimen Positif AND Frekuensi Sedang → Emosi Senang
        r8 = min(derajat['sentimen_positif'], derajat['frekuensi_sedang'])
        hasil.append(('senang', r8, 'R8', 'Positif AND Sedang → Senang'))

        # R9: Jika Sentimen Positif AND Frekuensi Sering → Emosi Antusias
        r9 = min(derajat['sentimen_positif'], derajat['frekuensi_sering'])
        hasil.append(('antusias', r9, 'R9', 'Positif AND Sering → Antusias'))

        # ---- Aturan dengan Operator OR (MAX) ----

        # R10: Jika Sentimen Positif OR Frekuensi Sering → Emosi Senang
        r10 = max(derajat['sentimen_positif'], derajat['frekuensi_sering'])
        hasil.append(('senang', r10, 'R10', 'Positif OR Sering → Senang'))

        # R11: Jika Sentimen Negatif OR Frekuensi Jarang → Emosi Netral
        r11 = max(derajat['sentimen_negatif'], derajat['frekuensi_jarang'])
        hasil.append(('netral', r11, 'R11', 'Negatif OR Jarang → Netral'))

        return hasil

    # ----------------------------------------------------------------
    # LANGKAH 4: DEFUZZIFIKASI (Weighted Average Method)
    # ----------------------------------------------------------------
    def defuzzifikasi(self, hasil_inferensi):
        """
        Mengubah output fuzzy kembali menjadi satu nilai crisp (angka tegas).

        Sesuai materi, menggunakan Weighted Average Method:

            y* = Σ(µ(x) × x) / Σ(µ(x))

        Di mana:
          µ(x) = kekuatan tembak (firing strength) dari setiap aturan
          x    = nilai puncak (peak) himpunan fuzzy output

        Jika ada beberapa aturan yang mengarah ke output yang sama,
        diambil nilai MAX (sesuai aturan Union).
        """
        # Gabungkan rules ke output yang sama → ambil MAX
        emosi_max = {}
        for emosi, kekuatan, rule_id, deskripsi in hasil_inferensi:
            if kekuatan > 0:
                if emosi not in emosi_max or kekuatan > emosi_max[emosi]:
                    emosi_max[emosi] = kekuatan

        # Hitung Weighted Average: y* = Σ(µ × peak) / Σ(µ)
        pembilang = 0.0  # Σ(µ × peak)
        penyebut = 0.0   # Σ(µ)

        detail_perhitungan = []
        for emosi, kekuatan in emosi_max.items():
            peak = self.emosi_peak[emosi]
            pembilang += kekuatan * peak
            penyebut += kekuatan
            detail_perhitungan.append({
                'emosi': emosi,
                'µ': kekuatan,
                'peak': peak,
                'µ_x_peak': kekuatan * peak,
            })

        if penyebut == 0:
            return 50.0, detail_perhitungan  # Default netral

        skor = pembilang / penyebut
        return skor, detail_perhitungan

    # ----------------------------------------------------------------
    # TENTUKAN KATEGORI
    # ----------------------------------------------------------------
    def tentukan_kategori(self, skor):
        """Tentukan label emosi berdasarkan skor defuzzifikasi."""
        if skor < 25:
            return 'sedih'
        elif skor < 50:
            return 'netral'
        elif skor < 75:
            return 'senang'
        else:
            return 'antusias'

    # ----------------------------------------------------------------
    # PROSES UTAMA
    # ----------------------------------------------------------------
    def proses(self, pesan, frekuensi_user):
        """
        Menjalankan seluruh alur Logika Fuzzy:
          Input → Fuzzifikasi → Inferensi → Defuzzifikasi → Output

        Parameter:
          pesan (str)           : Pesan teks dari user
          frekuensi_user (float): Jumlah interaksi user (akan dibatasi 0-100)

        Returns:
          dict: {
            'skor': float,              # Skor emosi hasil defuzzifikasi
            'kategori': str,            # Label emosi (sedih/netral/senang/antusias)
            'prompt_modifier': str,     # Teks untuk memodifikasi prompt AI
            'detail': dict              # Data lengkap setiap langkah (untuk debug/demo)
          }
        """
        # LANGKAH 1: INPUT
        sentimen = analisis_sentimen(pesan)
        frekuensi = min(max(frekuensi_user, 0), 100)

        # LANGKAH 2: FUZZIFIKASI
        derajat = self.fuzzifikasi(sentimen, frekuensi)

        # LANGKAH 3: INFERENSI
        hasil_inferensi = self.inferensi(derajat)

        # LANGKAH 4: DEFUZZIFIKASI (Weighted Average)
        skor, detail_defuzzifikasi = self.defuzzifikasi(hasil_inferensi)

        # OUTPUT
        kategori = self.tentukan_kategori(skor)
        prompt_modifier = self.prompt_emosi[kategori]

        return {
            'skor': skor,
            'kategori': kategori,
            'prompt_modifier': prompt_modifier,
            'detail': {
                'sentimen_input': sentimen,
                'frekuensi_input': frekuensi,
                'derajat_keanggotaan': derajat,
                'rules_aktif': [
                    (r_id, desc, emosi, round(k, 4))
                    for emosi, k, r_id, desc in hasil_inferensi if k > 0
                ],
                'defuzzifikasi': detail_defuzzifikasi,
            }
        }


# ======================== DEMO ========================
if __name__ == "__main__":
    engine = FuzzyEmotionEngine()

    print("=" * 70)
    print("  DEMO FUZZY EMOTION ENGINE — LANCHIA AI VTUBER")
    print("  Metode: Mamdani | Defuzzifikasi: Weighted Average")
    print("=" * 70)

    skenario = [
        ("Makasih LanChia, kamu keren banget!", 80,
         "User sering chat & memuji → harusnya Antusias"),
        ("Kamu bodoh, jawaban kamu salah semua", 10,
         "User jarang chat & negatif → harusnya Sedih"),
        ("Halo, apa kabar?", 50,
         "User biasa saja, sentimen netral → harusnya Netral"),
        ("wkwkwk lucu banget sih mantap", 65,
         "User cukup sering chat & positif → harusnya Senang/Antusias"),
        ("males ah bosan capek", 5,
         "User sangat jarang & negatif → harusnya Sedih"),
    ]

    for pesan, frekuensi, harapan in skenario:
        hasil = engine.proses(pesan, frekuensi)
        d = hasil['detail']

        print(f"\n{'─' * 70}")
        print(f"📝 Pesan       : \"{pesan}\"")
        print(f"📊 Frekuensi   : {frekuensi}")
        print(f"🎯 Harapan     : {harapan}")
        print()

        # Langkah 1: Input
        print(f"  [1] INPUT")
        print(f"      Sentimen  = {d['sentimen_input']:.1f}")
        print(f"      Frekuensi = {d['frekuensi_input']:.1f}")

        # Langkah 2: Fuzzifikasi
        print(f"  [2] FUZZIFIKASI")
        for key, val in d['derajat_keanggotaan'].items():
            if val > 0:
                print(f"      µ_{key} = {val:.4f}")

        # Langkah 3: Inferensi
        print(f"  [3] INFERENSI (Rules yang aktif)")
        for r_id, desc, emosi, kekuatan in d['rules_aktif']:
            operator = "OR (MAX)" if "OR" in desc else "AND (MIN)"
            print(f"      {r_id}: {desc} → µ = {kekuatan:.4f}  [{operator}]")

        # Langkah 4: Defuzzifikasi
        print(f"  [4] DEFUZZIFIKASI (Weighted Average)")
        pembilang_parts = []
        for item in d['defuzzifikasi']:
            pembilang_parts.append(f"({item['µ']:.4f} × {item['peak']})")
            print(f"      {item['emosi']:>10}: µ={item['µ']:.4f} × peak={item['peak']} = {item['µ_x_peak']:.4f}")
        penyebut = sum(item['µ'] for item in d['defuzzifikasi'])
        pembilang = sum(item['µ_x_peak'] for item in d['defuzzifikasi'])
        print(f"      y* = {pembilang:.4f} / {penyebut:.4f} = {hasil['skor']:.2f}")

        # Output
        print(f"\n  ✅ HASIL: Emosi = {hasil['kategori'].upper()} (skor {hasil['skor']:.2f})")
        print(f"     Prompt: \"{hasil['prompt_modifier'][:60]}...\"")

    print(f"\n{'=' * 70}")

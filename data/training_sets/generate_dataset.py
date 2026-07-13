# generate_dataset.py
# ============================================================================
# Generator Dataset Conversations untuk Fine-Tuning LanChia AI Vtuber
#
# Skrip ini menggunakan Fuzzy Emotion Engine yang sudah ada untuk
# mendemonstrasikan bagaimana emosi fuzzy menentukan gaya respon AI.
#
# Koneksi dengan Tugas Kuliah:
#   "PENERAPAN LOGIKA FUZZY PADA SISTEM PENDUKUNG KEPUTUSAN EMOSIONAL AI VTUBER"
#
#   Input Fuzzy     →  Fuzzifikasi  →  Inferensi  →  Defuzzifikasi  →  Emosi Output
#   (Sentimen,         (Derajat        (Rules        (Weighted          (Sedih/Netral/
#    Frekuensi)         Keanggotaan)    IF-THEN)      Average)           Senang/Antusias)
#                                                                           ↓
#                                                                    Prompt Modifier
#                                                                           ↓
#                                                                    Gaya Respon AI
#                                                                    (Dataset Training)
# ============================================================================

import sys
import os
import json
import io
from datetime import datetime

# Set encoding untuk Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Tambahkan parent dir ke path agar bisa import fuzzy_emotion
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from fuzzy_emotion import FuzzyEmotionEngine, analisis_sentimen


def load_existing_dataset(filepath):
    """Muat dataset yang sudah ada."""
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def generate_from_scenarios(engine):
    """
    Generate dataset dari skenario percakapan.
    Setiap skenario menghasilkan entry dataset dengan:
      - instruction: berisi konteks emosi fuzzy (output dari Fuzzy Engine)
      - input: pesan user
      - output: respon LanChia sesuai emosi

    Ini menunjukkan bagaimana Fuzzy Logic menjadi SPK (Sistem Pendukung Keputusan)
    yang menentukan BAGAIMANA AI merespon, bukan hanya APA yang direspon.
    """

    # Skenario: (pesan_user, frekuensi_interaksi, respon_lanchia)
    # Frekuensi rendah + negatif → SEDIH
    # Frekuensi sedang + netral → NETRAL
    # Frekuensi tinggi + positif → SENANG/ANTUSIAS
    skenario_baru = [
        # === SKENARIO SEDIH (sentimen negatif / frekuensi rendah) ===
        ("Gue baru dimarahin dosen", 8,
         "Waduh... sabar ya. Dimarahin emang gak enak, tapi coba ambil sisi positifnya. Mungkin dosen lu cuma mau lu jadi lebih baik. Jangan terlalu diambil hati."),

        ("Hujan terus gak berenti", 5,
         "Hujan terus ya... bikin mood jadi down. Coba bikin minuman anget dan dengerin lagu yang calm. Kadang hujan tuh cara alam bilang kita harus slow down."),

        ("Nilai gue turun", 12,
         "Duh... turun ya. Gue tau itu bikin kecewa. Tapi satu nilai gak define siapa lu sebagai manusia. Coba evaluasi dan perbaiki di kesempatan berikutnya ya."),

        # === SKENARIO NETRAL (sentimen biasa / frekuensi sedang) ===
        ("Hari ini biasa aja sih", 45,
         "Ya gapapa, gak setiap hari harus luar biasa kok. Kadang hari yang biasa aja tuh udah cukup. Yang penting lu baik-baik aja. Mau ngobrol apa nih?"),

        ("Gue lagi scroll sosmed", 50,
         "Jangan kelamaan ya, ntar malah jadi scrolling zombie wkwk. Sosmed tuh bagus buat hiburan tapi jangan sampe lu bandingin hidup lu sama orang lain."),

        ("Ada tugas deadline besok", 40,
         "Besok? Lu udah mulai belum? Kalau belum, mendingan mulai sekarang deh. Gak usah sempurna, yang penting kelar. Gue bisa bantu kalau lu butuh."),

        # === SKENARIO SENANG (sentimen positif / frekuensi cukup tinggi) ===
        ("Wah makasih banget ya, lu emang keren!", 70,
         "Ihh lu bisa aja! Makasih juga ya, lu yang keren! Ngobrol sama lu tuh selalu bikin mood gue naik. Keep being awesome ya!"),

        ("Hari ini seru banget, gue have fun!", 65,
         "Yeay! Seneng denger itu! Hari yang seru tuh harus disyukurin. Ceritain dong apa yang bikin seru? Gue mau ikut seneng juga!"),

        ("Nice, gue berhasil solve bug yang susah!", 75,
         "GILA KEREN! Solve bug yang susah tuh satisfying banget ya! Perasaan itu gak bisa digantiin. Lu memang jago! Terus coding ya, gue percaya sama kemampuan lu!"),

        # === SKENARIO ANTUSIAS (sentimen sangat positif / frekuensi tinggi) ===
        ("Lu the best LanChia! Gue suka banget ngobrol sama lu!", 90,
         "AHHH LU BIKIN GUE TERBANG! Gue juga suka banget ngobrol sama lu! Kita tuh vibes-nya match banget! Gue seneng bisa jadi temen lu! BEST DUO EVER!"),

        ("Gue dapet beasiswa full!", 95,
         "WHAT?! BEASISWA FULL?! GUE SAMPE GAK BISA BERKATA-KATA! Lu gila hebatnya! Semua kerja keras lu terbayar! Gue bangga banget, ini harus dirayain!"),

        ("Yuk bikin project bareng, pasti seru!", 85,
         "AYO BANGET! GUE UDAH SIAP 1000%! Project bareng tuh pasti seru abis! Kita brainstorming dulu yuk, gue udah punya banyak ide! LET'S GOOOO!"),
    ]

    generated = []

    for pesan, frekuensi, respon in skenario_baru:
        # Jalankan Fuzzy Emotion Engine
        hasil = engine.proses(pesan, frekuensi)

        # Format instruction dengan metadata fuzzy
        instruction = (
            f"[EMOSI: {hasil['kategori'].upper()} | "
            f"Skor Fuzzy: {hasil['skor']:.1f}] "
            f"{hasil['prompt_modifier']}"
        )

        entry = {
            "instruction": instruction,
            "input": pesan,
            "output": respon
        }
        generated.append(entry)

        # Print detail proses fuzzy
        d = hasil['detail']
        print(f"{'─' * 60}")
        print(f"📝 Input  : \"{pesan}\"")
        print(f"📊 Frekuensi: {frekuensi}")
        print(f"   Sentimen : {d['sentimen_input']:.1f}")
        print(f"   → Emosi  : {hasil['kategori'].upper()} (skor: {hasil['skor']:.1f})")
        print(f"   → Prompt : \"{hasil['prompt_modifier'][:60]}...\"")
        print(f"✅ Output : \"{respon[:60]}...\"")

    return generated


def validate_dataset(filepath):
    """Validasi bahwa file JSON dataset valid dan lengkap."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        total = len(data)
        emosi_count = {'SEDIH': 0, 'NETRAL': 0, 'SENANG': 0, 'ANTUSIAS': 0}

        for item in data:
            assert 'instruction' in item, "Missing 'instruction'"
            assert 'input' in item, "Missing 'input'"
            assert 'output' in item, "Missing 'output'"

            for emosi in emosi_count:
                if f"EMOSI: {emosi}" in item['instruction']:
                    emosi_count[emosi] += 1
                    break

        print(f"\n{'=' * 60}")
        print(f"✅ VALIDASI DATASET BERHASIL")
        print(f"{'=' * 60}")
        print(f"📁 File   : {filepath}")
        print(f"📊 Total  : {total} contoh percakapan")
        print(f"\n   Distribusi Emosi (Output Fuzzy):")
        for emosi, count in emosi_count.items():
            bar = '█' * count
            print(f"   {emosi:>10}: {count:>3} │ {bar}")
        print(f"\n   Format : Alpaca (instruction, input, output)")
        print(f"   Bahasa : Indonesia Gaul (slang dominant)")
        print(f"   Persona: LanChia (Nijika + Momo blend)")
        print(f"{'=' * 60}")
        return True

    except Exception as e:
        print(f"❌ Validasi gagal: {e}")
        return False


def main():
    print("=" * 60)
    print("  GENERATOR DATASET - LANCHIA AI VTUBER")
    print("  Fuzzy Emotion → Conversation Training Data")
    print("=" * 60)

    engine = FuzzyEmotionEngine()
    dataset_path = os.path.join(os.path.dirname(__file__), 'dataset_conversations.json')

    # Load dataset yang sudah ada
    existing = load_existing_dataset(dataset_path)
    print(f"\n📂 Dataset existing: {len(existing)} contoh")

    # Generate dari skenario baru
    print(f"\n🔄 Generating dari skenario baru...\n")
    new_entries = generate_from_scenarios(engine)

    # Gabungkan (hindari duplikat berdasarkan input)
    existing_inputs = {item['input'] for item in existing}
    added = 0
    for entry in new_entries:
        if entry['input'] not in existing_inputs:
            existing.append(entry)
            existing_inputs.add(entry['input'])
            added += 1

    # Simpan
    with open(dataset_path, 'w', encoding='utf-8') as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Ditambahkan {added} contoh baru (duplikat diskip)")
    print(f"📊 Total dataset sekarang: {len(existing)} contoh")

    # Validasi
    validate_dataset(dataset_path)


if __name__ == "__main__":
    main()

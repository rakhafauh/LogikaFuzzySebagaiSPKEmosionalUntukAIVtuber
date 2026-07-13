# uji_fuzzy_interaktif.py
import sys
import io
from fuzzy_emotion import FuzzyEmotionEngine, analisis_sentimen

# Set encoding agar tidak error karakter di Windows terminal
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def main():
    engine = FuzzyEmotionEngine()
    print("=" * 60)
    print("      SIMULATOR INTERAKTIF FUZZY EMOTION ENGINE")
    print("       (Untuk Verifikasi & Demonstrasi Dosen)")
    print("=" * 60)
    print("Petunjuk: Masukkan kalimat chat dan jumlah frekuensi.")
    print("Ketik 'keluar' untuk menghentikan simulasi.\n")

    while True:
        pesan = input("Masukkan Teks Chat : ")
        if pesan.lower() == 'keluar':
            break
            
        frek_str = input("Masukkan Frekuensi Chat (0-100): ")
        try:
            frekuensi = float(frek_str)
        except ValueError:
            print("❌ Input frekuensi harus berupa angka! Di-set ke default: 10\n")
            frekuensi = 10.0
            
        # Proses fuzzy
        hasil = engine.proses(pesan, frekuensi)
        d = hasil['detail']
        
        print("\n" + "─" * 50)
        print(f"📊 PROSES PERHITUNGAN FUZZY")
        print("─" * 50)
        
        # 1. Input
        print(f"[LANGKAH 1] INPUT CRISP")
        print(f"  * Kalimat: \"{pesan}\"")
        print(f"  * Sentimen (hasil keyword search): {d['sentimen_input']:.1f} (0=Sangat Negatif, 50=Netral, 100=Sangat Positif)")
        print(f"  * Frekuensi Interaksi: {d['frekuensi_input']:.1f}")
        print()
        
        # 2. Fuzzifikasi
        print(f"[LANGKAH 2] FUZZIFIKASI (Derajat Keanggotaan \u03bc)")
        print("  Mencocokkan input ke grafik segitiga:")
        any_fuzz = False
        for key, val in d['derajat_keanggotaan'].items():
            if val > 0:
                any_fuzz = True
                print(f"  * \u03bc_{key} = {val:.4f}")
        if not any_fuzz:
            print("  * Semua derajat keanggotaan bernilai 0")
        print()
        
        # 3. Inferensi
        print(f"[LANGKAH 3] INFERENSI (Aturan IF-THEN yang Aktif)")
        print("  Menerapkan operator AND (MIN) atau OR (MAX):")
        for r_id, desc, emosi, kekuatan in d['rules_aktif']:
            operator = "OR (MAX)" if "OR" in desc else "AND (MIN)"
            print(f"  * {r_id}: {desc} \n    -> \u03bc_{emosi} = {kekuatan:.4f}  [{operator}]")
        print()
        
        # 4. Defuzzifikasi
        print(f"[LANGKAH 4] DEFUZZIFIKASI (Weighted Average Method)")
        print("  Rumus: y* = \u03a3(\u03bc * peak) / \u03a3\u03bc")
        print("  Nilai Puncak (Peak) Output: Sedih=15, Netral=45, Senang=70, Antusias=95\n")
        
        pembilang_str = []
        penyebut_str = []
        for item in d['defuzzifikasi']:
            pembilang_str.append(f"({item['\u03bc']:.4f} * {item['peak']})")
            penyebut_str.append(f"{item['\u03bc']:.4f}")
            print(f"  * Himpunan {item['emosi'].upper()}: \u03bc = {item['\u03bc']:.4f} | Puncak = {item['peak']}")
            
        pembilang_val = sum(item['\u03bc_x_peak'] for item in d['defuzzifikasi'])
        penyebut_val = sum(item['\u03bc'] for item in d['defuzzifikasi'])
        
        if penyebut_val > 0:
            formula_pembilang = " + ".join(pembilang_str)
            formula_penyebut = " + ".join(penyebut_str)
            print(f"\n  Perhitungan:")
            print(f"         {formula_pembilang}")
            print(f"    y* = ───────────────────────────────────")
            print(f"         {formula_penyebut}")
            print(f"\n    y* = {pembilang_val:.4f} / {penyebut_val:.4f}")
            print(f"    y* = {hasil['skor']:.2f}")
        else:
            print("  * Tidak ada rule yang aktif. Menggunakan nilai default: 50.0")
            
        print()
        print(f"🏆 KESIMPULAN OUTPUT:")
        print(f"  * Skor Akhir : {hasil['skor']:.2f}%")
        print(f"  * Status Emosi: {hasil['kategori'].upper()}")
        print(f"  * Modifikasi Persona prompt yang dikirim ke LLM (Ollama):")
        print(f"    > \"{hasil['prompt_modifier']}\"")
        print("─" * 50 + "\n")

if __name__ == "__main__":
    main()

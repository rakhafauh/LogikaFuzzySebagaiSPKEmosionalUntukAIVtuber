# fuzzy_analisis.py
# Script untuk demonstrasi akademis Logika Fuzzy (Mamdani)
# Mengevaluasi "Tingkat Keaktifan Pengguna Discord Voice Chat" berdasarkan data asli database.

import os
import sqlite3
import numpy as np

# Cek ketersediaan library scikit-fuzzy
try:
    import skfuzzy as fuzz
    from skfuzzy import control as ctrl
    import matplotlib.pyplot as plt
    HAS_FUZZY = True
except ImportError:
    HAS_FUZZY = False

DB_PATH = "data/conversations.db"

def get_user_metrics():
    """Mengambil metrik asli dari database SQLite"""
    if not os.path.exists(DB_PATH):
        print(f"[!] Database tidak ditemukan di {DB_PATH}!")
        return []
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Query untuk menghitung jumlah pesan suara dan rata-rata panjang karakter per user
    c.execute("""
        SELECT username, 
               COUNT(*) as total_voice_messages, 
               AVG(LENGTH(message) - 8) as avg_char_length 
        FROM chat_logs 
        WHERE message LIKE '[VOICE]%' 
        GROUP BY username
    """)
    rows = c.fetchall()
    conn.close()
    return rows

def run_fuzzy_system(total_messages, avg_length, show_graph=False):
    """Membangun dan menjalankan Sistem Logika Fuzzy Mamdani"""
    # 1. Definisi Semesta Pembicaraan (Universe of Discourse)
    # Frekuensi Bicara: 0 - 100 kali
    frekuensi = ctrl.Antecedent(np.arange(0, 101, 1), 'frekuensi_bicara')
    # Rata-rata Panjang Pesan: 0 - 100 karakter
    durasi = ctrl.Antecedent(np.arange(0, 101, 1), 'panjang_obrolan')
    # Skor Keaktifan: 0 - 100%
    skor = ctrl.Consequent(np.arange(0, 101, 1), 'skor_keaktifan')

    # 2. Defuzzifikasi & Fungsi Keanggotaan (Membership Functions)
    # Frekuensi
    frekuensi['jarang'] = fuzz.trimf(frekuensi.universe, [0, 0, 30])
    frekuensi['sedang'] = fuzz.trimf(frekuensi.universe, [15, 45, 75])
    frekuensi['sering'] = fuzz.trimf(frekuensi.universe, [60, 100, 100])

    # Panjang Obrolan (Durasi)
    durasi['pendek'] = fuzz.trimf(durasi.universe, [0, 0, 30])
    durasi['sedang'] = fuzz.trimf(durasi.universe, [15, 45, 75])
    durasi['panjang'] = fuzz.trimf(durasi.universe, [60, 100, 100])

    # Skor Keaktifan (Output)
    skor['pasif'] = fuzz.trimf(skor.universe, [0, 0, 45])
    skor['aktif'] = fuzz.trimf(skor.universe, [30, 50, 70])
    skor['sangat_aktif'] = fuzz.trimf(skor.universe, [55, 100, 100])

    # 3. Aturan Fuzzy (Fuzzy Rules)
    rule1 = ctrl.Rule(frekuensi['jarang'] & durasi['pendek'], skor['pasif'])
    rule2 = ctrl.Rule(frekuensi['jarang'] & durasi['sedang'], skor['pasif'])
    rule3 = ctrl.Rule(frekuensi['jarang'] & durasi['panjang'], skor['aktif'])
    
    rule4 = ctrl.Rule(frekuensi['sedang'] & durasi['pendek'], skor['pasif'])
    rule5 = ctrl.Rule(frekuensi['sedang'] & durasi['sedang'], skor['aktif'])
    rule6 = ctrl.Rule(frekuensi['sedang'] & durasi['panjang'], skor['sangat_aktif'])
    
    rule7 = ctrl.Rule(frekuensi['sering'] & durasi['pendek'], skor['aktif'])
    rule8 = ctrl.Rule(frekuensi['sering'] & durasi['sedang'], skor['sangat_aktif'])
    rule9 = ctrl.Rule(frekuensi['sering'] & durasi['panjang'], skor['sangat_aktif'])

    # 4. Membuat Control System
    keaktifan_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6, rule7, rule8, rule9])
    keaktifan_sim = ctrl.ControlSystemSimulation(keaktifan_ctrl)

    # 5. Memasukkan Input Nilai Riil (Fuzzifikasi)
    # Batasi input agar tidak melampaui semesta pembicaraan [0, 100]
    input_frek = min(max(total_messages, 0), 100)
    input_dur = min(max(avg_length, 0), 100)
    
    keaktifan_sim.input['frekuensi_bicara'] = input_frek
    keaktifan_sim.input['panjang_obrolan'] = input_dur

    # 6. Komputasi/Inference Engine & Defuzzifikasi
    keaktifan_sim.compute()
    
    hasil_skor = keaktifan_sim.output['skor_keaktifan']

    # Visualisasi (hanya jika dijalankan di Colab/IDE GUI dan show_graph=True)
    if show_graph and HAS_FUZZY:
        fig, ax = plt.subplots(figsize=(8, 4))
        skor.view(sim=keaktifan_sim)
        plt.title(f"Hasil Defuzzifikasi: {hasil_skor:.2f}%")
        plt.show()

    return hasil_skor

if __name__ == "__main__":
    print("=" * 60)
    print("DEMO LOGIKA FUZZY MAMDANI - SISTEM EVALUASI KEAKTIFAN USER")
    print("=" * 60)
    
    if not HAS_FUZZY:
        print("[!] Pustaka 'scikit-fuzzy' atau 'matplotlib' belum terinstal.")
        print("Silakan jalankan perintah berikut terlebih dahulu:")
        print("  pip install scikit-fuzzy matplotlib\n")
        print("Menjalankan kalkulasi simulasi matematika sederhana (tanpa visualisasi)...")
        print("-" * 60)

    # Ambil data asli dari database
    users_data = get_user_metrics()
    
    if not users_data:
        print("[!] Tidak ada data pengguna di database. Menggunakan data simulasi...")
        # Data simulasi jika DB kosong
        users_data = [
            ("User_Simulasi_A", 5, 12.5),  # Jarang bicara, obrolan pendek
            ("User_Simulasi_B", 45, 52.0), # Sedang bicara, obrolan sedang
            ("User_Simulasi_C", 85, 80.0), # Sering bicara, obrolan panjang
        ]
    
    for username, total_voice, avg_len in users_data:
        print(f"\nPengguna: {username}")
        print(f"   - Jumlah Pesan Suara: {total_voice} kali")
        print(f"   - Rata-rata Karakter: {avg_len:.2f} karakter")
        
        if HAS_FUZZY:
            try:
                skor_fuzzy = run_fuzzy_system(total_voice, avg_len, show_graph=False)
                # Tentukan kategori berdasarkan skor
                if skor_fuzzy < 45:
                    kategori = "PASIF"
                elif skor_fuzzy < 70:
                    kategori = "AKTIF"
                else:
                    kategori = "SANGAT AKTIF"
                print(f"   => Skor Keaktifan Fuzzy: {skor_fuzzy:.2f}% ({kategori})")
            except Exception as e:
                print(f"   [!] Gagal menghitung fuzzy: {e}")
        else:
            # Kalkulasi mock sederhana jika library tidak ada
            skor_mock = (total_voice * 0.5) + (avg_len * 0.5)
            skor_mock = min(max(skor_mock, 0), 100)
            print(f"   => Skor Keaktifan (Mock): {skor_mock:.2f}%")
            
    print("\n" + "=" * 60)

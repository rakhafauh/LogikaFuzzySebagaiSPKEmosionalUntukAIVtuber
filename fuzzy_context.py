# fuzzy_context.py
# Script Logika Fuzzy (Mamdani) untuk Context Memory Manager
# Mengatur berapa banyak riwayat obrolan (history) yang harus diingat oleh AI Vtuber
# berdasarkan "Jeda Waktu" dan "Panjang Pesan" agar menghemat CPU & RAM.

import numpy as np

# Cek ketersediaan library scikit-fuzzy
try:
    import skfuzzy as fuzz
    from skfuzzy import control as ctrl
    import matplotlib.pyplot as plt
    HAS_FUZZY = True
except ImportError:
    HAS_FUZZY = False

def run_fuzzy_context_manager(jeda_menit, panjang_karakter, show_graph=False):
    """Sistem Fuzzy untuk menentukan jumlah history pesan yang diload"""
    
    if not HAS_FUZZY:
        # Fallback sederhana jika belum install scikit-fuzzy
        if jeda_menit > 30: return 1
        if panjang_karakter > 50: return 5
        return 3

    # 1. Definisi Semesta Pembicaraan (Universe of Discourse)
    # Jeda waktu obrolan: 0 sampai 60 menit
    jeda = ctrl.Antecedent(np.arange(0, 61, 1), 'jeda_waktu')
    
    # Panjang pesan masuk: 0 sampai 200 karakter
    panjang = ctrl.Antecedent(np.arange(0, 201, 1), 'panjang_pesan')
    
    # Jumlah histori yang diingat: 1 sampai 10 pesan
    konteks = ctrl.Consequent(np.arange(1, 11, 1), 'jumlah_konteks')

    # 2. Defuzzifikasi & Fungsi Keanggotaan (Membership Functions)
    # Jeda Waktu
    jeda['baru_saja'] = fuzz.trimf(jeda.universe, [0, 0, 15])
    jeda['lumayan_lama'] = fuzz.trimf(jeda.universe, [10, 30, 50])
    jeda['sangat_lama'] = fuzz.trimf(jeda.universe, [40, 60, 60])

    # Panjang Pesan
    panjang['pendek'] = fuzz.trimf(panjang.universe, [0, 0, 50])
    panjang['sedang'] = fuzz.trimf(panjang.universe, [30, 100, 170])
    panjang['panjang'] = fuzz.trimf(panjang.universe, [150, 200, 200])

    # Jumlah Konteks (Output)
    konteks['sedikit'] = fuzz.trimf(konteks.universe, [1, 1, 4])
    konteks['sedang'] = fuzz.trimf(konteks.universe, [3, 5, 7])
    konteks['banyak'] = fuzz.trimf(konteks.universe, [6, 10, 10])

    # 3. Aturan Fuzzy (Fuzzy Rules)
    # - Jika obrolan sudah berlalu sangat lama, lupakan yang lama-lama (Konteks Sedikit)
    rule1 = ctrl.Rule(jeda['sangat_lama'], konteks['sedikit'])
    
    # - Jika balasan sangat cepat (baru saja) tapi pesannya pendek (misal: "haha", "oke"), 
    #   butuh konteks yang lumayan agar bot mengerti arah pembicaraan.
    rule2 = ctrl.Rule(jeda['baru_saja'] & panjang['pendek'], konteks['sedang'])
    
    # - Jika balasan cepat dan panjang lebar, kita butuh mengingat banyak memori 
    #   agar bot bisa merespon detail diskusi.
    rule3 = ctrl.Rule(jeda['baru_saja'] & panjang['panjang'], konteks['banyak'])
    
    # - Aturan penyeimbang lainnya
    rule4 = ctrl.Rule(jeda['baru_saja'] & panjang['sedang'], konteks['sedang'])
    rule5 = ctrl.Rule(jeda['lumayan_lama'] & panjang['panjang'], konteks['sedang'])
    rule6 = ctrl.Rule(jeda['lumayan_lama'] & panjang['pendek'], konteks['sedikit'])

    # 4. Membuat Control System
    konteks_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6])
    konteks_sim = ctrl.ControlSystemSimulation(konteks_ctrl)

    # 5. Fuzzifikasi: Memasukkan Nilai Input Riil
    konteks_sim.input['jeda_waktu'] = min(max(jeda_menit, 0), 60)
    konteks_sim.input['panjang_pesan'] = min(max(panjang_karakter, 0), 200)

    # 6. Komputasi & Defuzzifikasi (Centroid)
    konteks_sim.compute()
    hasil_konteks = konteks_sim.output['jumlah_konteks']

    # Visualisasi Opsional
    if show_graph and HAS_FUZZY:
        fig, ax = plt.subplots(figsize=(8, 4))
        konteks.view(sim=konteks_sim)
        plt.title(f"Hasil Keputusan: Mengingat {int(round(hasil_konteks))} Pesan Terakhir")
        plt.show()

    return int(round(hasil_konteks))

if __name__ == "__main__":
    print("=" * 65)
    print("DEMO FUZZY CONTEXT MEMORY MANAGER - LANCHIA AI VTUBER")
    print("=" * 65)
    
    if not HAS_FUZZY:
        print("[!] Pustaka 'scikit-fuzzy' tidak ditemukan. Berjalan di mode Mock.\n")

    # Skenario 1: User baru membalas setelah 2 jam (120 menit) dengan chat "halo"
    jeda_1, pesan_1 = 120, len("halo")
    hasil_1 = run_fuzzy_context_manager(jeda_1, pesan_1, show_graph=False)
    print("SKENARIO 1: Obrolan Basi")
    print(f" - Jeda sejak pesan terakhir: {jeda_1} menit")
    print(f" - Panjang pesan masuk: {pesan_1} karakter ('halo')")
    print(f" => KEPUTUSAN: Load {hasil_1} riwayat chat saja (Hemat RAM).\n")

    # Skenario 2: User sedang asik berdebat panjang (jeda 1 menit, pesan 160 karakter)
    pesan_debat = "Menurutku LanChia salah, karena AI itu sebenarnya butuh dataset yang sangat besar dan spesifik untuk bisa menghasilkan output seperti manusia normal."
    jeda_2, pesan_2 = 1, len(pesan_debat)
    hasil_2 = run_fuzzy_context_manager(jeda_2, pesan_2, show_graph=False)
    print("SKENARIO 2: Diskusi Intens")
    print(f" - Jeda sejak pesan terakhir: {jeda_2} menit")
    print(f" - Panjang pesan masuk: {pesan_2} karakter")
    print(f" => KEPUTUSAN: Load {hasil_2} riwayat chat! (Ollama butuh memori ekstra).\n")
    
    # Skenario 3: User balas cepat tapi pendek (jeda 2 menit, pesan "wkwkwk")
    jeda_3, pesan_3 = 2, len("wkwkwk")
    hasil_3 = run_fuzzy_context_manager(jeda_3, pesan_3, show_graph=False)
    print("SKENARIO 3: Balasan Cepat & Pendek")
    print(f" - Jeda sejak pesan terakhir: {jeda_3} menit")
    print(f" - Panjang pesan masuk: {pesan_3} karakter ('wkwkwk')")
    print(f" => KEPUTUSAN: Load {hasil_3} riwayat chat (Untuk mengingat konteks candaan).\n")

    print("=" * 65)

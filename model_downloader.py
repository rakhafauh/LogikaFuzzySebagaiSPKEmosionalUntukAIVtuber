from faster_whisper import WhisperModel
import os

model = WhisperModel(
    "models/whisper-id-ct2",
    device="cpu",
    compute_type="int8"
)

# Ambil file rekaman terbaru
recordings_dir = "data/voice_recordings"
if os.path.exists(recordings_dir):
    files = os.listdir(recordings_dir)
    if files:
        latest_file = max([os.path.join(recordings_dir, f) for f in files], key=os.path.getctime)
        print(f"📝 Testing file: {latest_file}")
        
        segments, info = model.transcribe(
            latest_file,
            language="id",
            beam_size=5,
            temperature=0.0,
            vad_filter=True
        )
        
        for seg in segments:
            print(f"[{seg.start:.2f} -> {seg.end:.2f}] {seg.text}")
    else:
        print("📭 Tidak ada file rekaman.")
else:
    print("📭 Folder data/voice_recordings tidak ditemukan.")
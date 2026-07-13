# config.py
TOKEN = "YOUR_DISCORD_BOT_TOKEN"
OLLAMA_MODEL = "gemma2:2b-instruct-q4_K_M"
OLLAMA_URL = "http://localhost:11434/api/generate"
DB_PATH = "data/conversations.db"
WHISPER_MODEL = "models/whisper-id-ct2"
WHISPER_MODEL_TYPE = "ct2"      # 🔥 UBAH KE 'small' (LEBIH AKURAT)
VAD_THRESHOLD = 0.15         # 🔥 LEBIH SENSITIF
TTS_VOICE = "id-ID-GadisNeural"
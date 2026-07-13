# lanchia.py
import discord
from discord.ext import commands
from discord.sinks import WaveSink  # atau MP3Sink
import aiohttp
import asyncio
import sqlite3
from datetime import datetime
import random
import config
from database import ConversationDB
from fuzzy_emotion import FuzzyEmotionEngine
# ========== SETUP ==========
db = ConversationDB()

try:
    from voice_recorder import VoiceRecorder
    recorder = VoiceRecorder(db)
    print(f' Voice Recorder: READY')
except Exception as e:
    print(f' Voice Recorder tidak tersedia (skip): {e}')
    recorder = None

emotion_engine = FuzzyEmotionEngine()
print(f' Fuzzy Emotion Engine: READY')

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
bot = commands.Bot(command_prefix="!", intents=intents)

voice_clients = {}
import re

def strip_emoji(text):
    """Hapus semua emoji dari teks (model kecil sering bandel)"""
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map
        "\U0001F1E0-\U0001F1FF"  # flags
        "\U00002702-\U000027B0"  # dingbats
        "\U000024C2-\U0001F251"  # misc
        "\U0001F900-\U0001F9FF"  # supplemental
        "\U0001FA00-\U0001FA6F"  # chess symbols
        "\U0001FA70-\U0001FAFF"  # symbols extended
        "\U00002600-\U000026FF"  # misc symbols
        "\U0000200D"             # zero width joiner
        "\U0000FE0F"             # variation selector
        "]+", flags=re.UNICODE
    )
    return emoji_pattern.sub('', text).strip()

async def ask_ollama(prompt, emosi_prompt=""):
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as s:
        persona = f"Kamu LanChia, Virtual Youtuber Indonesia. {emosi_prompt}Jawab singkat. DILARANG KERAS menggunakan emoji apapun."
        payload = {
            "model": config.OLLAMA_MODEL,
            "prompt": f"{persona}\nUser: {prompt}\nAsisten:",
            "stream": False,
            "options": {"num_predict": 80}
        }
        async with s.post(config.OLLAMA_URL, json=payload) as resp:
            if resp.status == 200:
                data = await resp.json()
                return strip_emoji(data.get('response', '').strip())
    return None


# ========== EVENT ==========
@bot.event
async def on_ready():
    print(f' {bot.user} online!')
    print(f' Voice Recorder: READY')
    print(f' DB: {db.count_messages()} pesan')
    print('='*40)

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    # Nyimpen msg user
    db.save_message({
        'message_id': str(message.id),
        'user_id': str(message.author.id),
        'username': str(message.author),
        'message': message.content,
        'is_bot': 0,
        'channel': getattr(message.channel, 'name', 'DM'),
        'timestamp': message.created_at
    })
    # Respon kalo di-mention
    if bot.user.mentioned_in(message) or isinstance(message.channel, discord.DMChannel):
        async with message.channel.typing():
            prompt = message.content.replace(f'<@{bot.user.id}>', '').strip() or "Halo"

            # ========== FUZZY EMOTION ENGINE ==========
            try:
                frekuensi = db.get_user_message_count(str(message.author.id))
                hasil_emosi = emotion_engine.proses(prompt, frekuensi)
                emosi_prompt = hasil_emosi['prompt_modifier']
                print(f"🎭 Emosi: {hasil_emosi['kategori'].upper()} "
                      f"(skor: {hasil_emosi['skor']:.1f}, "
                      f"sentimen: {hasil_emosi['detail']['sentimen_input']:.0f}, "
                      f"frekuensi: {frekuensi})")
            except Exception as e:
                print(f"⚠️ Fuzzy emotion error: {e}")
                emosi_prompt = ""
            # =============================================

            resp = await ask_ollama(prompt, emosi_prompt=emosi_prompt)
            if not resp:
                resp = "Hai! Ada yang bisa aku bantu?"
            # Simpan respons
            db.save_message({
                'message_id': f"bot_{message.id}",
                'user_id': str(bot.user.id),
                'username': str(bot.user),
                'message': resp,
                'is_bot': 1,
                'channel': getattr(message.channel, 'name', 'DM'),
                'timestamp': datetime.now()
            })
            await message.channel.send(resp[:1500])
    await bot.process_commands(message)

# ========== COMMANDS ==========
@bot.command(name='join')
async def join(ctx):
    if ctx.author.voice:
        vc = await ctx.author.voice.channel.connect()
        voice_clients[ctx.guild.id] = vc
        await ctx.send(f"✅ Joined {vc.channel.name}")

@bot.command(name='leave')
async def leave(ctx):
    if ctx.guild.id in voice_clients:
        await voice_clients[ctx.guild.id].disconnect()
        del voice_clients[ctx.guild.id]
        await ctx.send("✅ Left")

@bot.command(name='record')
async def record(ctx):
    if ctx.guild.id not in voice_clients:
        await ctx.send("❌ Join voice dulu!")
        return
    if ctx.guild.id in recorder.recording_sessions:
        await ctx.send("⚠️ Already recording")
        return
    await recorder.start_recording(ctx.guild.id, voice_clients[ctx.guild.id], ctx.author.voice.channel.name)
    await ctx.send("🎙️ Recording...")

@bot.command(name='stoprecord')
async def stoprecord(ctx):
    if await recorder.stop_recording(ctx.guild.id):
        await ctx.send("⏹️ Stopped, processing audio...")
    else:
        await ctx.send("❌ Not recording")

@bot.command(name='voicestats')
async def voicestats(ctx):
    conn = sqlite3.connect(config.DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM chat_logs WHERE message LIKE '[VOICE]%'")
    count = c.fetchone()[0]
    conn.close()
    status = '🔴' if ctx.guild.id in recorder.recording_sessions else '⚪'
    await ctx.send(f"🎤 **Voice Stats**\nTranskrip: {count}\nStatus: {status}")

@bot.command(name='view')
async def view(ctx, limit=5):
    conn = sqlite3.connect(config.DB_PATH)
    c = conn.cursor()
    c.execute("SELECT username, message, timestamp, is_bot FROM chat_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = c.fetchall()[::-1]
    conn.close()
    if not rows:
        await ctx.send("📭 No data")
        return
    msg = "📝 **Recent**\n```"
    for u, m, t, b in rows:
        msg += f"\n{'BOT' if b else 'USER'} {u[:10]}: {m[:50]}..."
    msg += "\n```"
    await ctx.send(msg[:1900])

@bot.command(name='ping')
async def ping(ctx):
    start = datetime.now()
    m = await ctx.send("🏓 Pinging...")
    end = datetime.now()
    await m.edit(content=f"🏓 Pong! {(end-start).microseconds//1000}ms")

# Jalankan
if __name__ == "__main__":
    bot.run(config.TOKEN)

voice_clients = voice_clients  # sudah ada
bot = bot  # ekspor instance bot

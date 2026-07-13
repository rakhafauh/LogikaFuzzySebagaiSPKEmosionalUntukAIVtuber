# voice_recorder.py - FINAL STABLE VERSION (ALL BUGS FIXED)
import discord
import asyncio
import os
import numpy as np
from datetime import datetime
from pydub import AudioSegment
from faster_whisper import WhisperModel
from silero_vad import load_silero_vad, get_speech_timestamps
import config

class VoiceRecorder:
    def __init__(self, db):
        self.db = db
        print("🔄 Loading Silero VAD...")
        self.vad_model = load_silero_vad()
        print("✅ Silero VAD loaded")
        
        self.recording_sessions = {}

        print(f"🔄 Loading fine-tuned Whisper for Indonesian...")
        self.whisper = WhisperModel(
            config.WHISPER_MODEL,  # path ke ct2 model
            device="cpu",
            compute_type="int8",   # atau float16 jika mau lebih cepat
            num_workers=1,
            cpu_threads=2
        )
        print(f"✅ Whisper ID fine-tuned loaded")


    async def start_recording(self, guild_id, voice_client, channel_name):
        sink = discord.sinks.WaveSink()
        
        async def after_recording(sink, *args):
            print(f"⏹️ Recording finished for guild {guild_id}, processing audio...")
            await self._process_all_audio(guild_id, sink, channel_name)

        voice_client.start_recording(sink, after_recording, guild_id, channel_name)
        self.recording_sessions[guild_id] = {
            'voice_client': voice_client,
            'sink': sink,
            'channel_name': channel_name
        }
        print(f"🎤 Recording in {channel_name}")
        return True

    async def stop_recording(self, guild_id):
        if guild_id in self.recording_sessions:
            self.recording_sessions[guild_id]['voice_client'].stop_recording()
            await asyncio.sleep(2)
            del self.recording_sessions[guild_id]
            print(f"⏹️ Recording stopped for guild {guild_id}")
            return True
        return False

    async def _process_all_audio(self, guild_id, sink, channel_name):
        try:
            audio_dict = getattr(sink, 'audio_data', {})
            total_segments = 0
            
            for user_id_int, audio_data in audio_dict.items():
                # 🔥 FIX: user_id adalah integer, konversi ke string untuk operasi string
                user_id_str = str(user_id_int)
                
                if hasattr(audio_data, 'file') and audio_data.file is not None:
                    audio_bytes = audio_data.file.getvalue()
                else:
                    continue
                
                if len(audio_bytes) < 128:  # Abaikan jika terlalu pendek (< ~16ms)
                    continue
                
                # ========== 🎯 KONVERSI STEREO -> MONO DENGAN VALIDASI ==========
                # Pastikan panjang bytes kelipatan 4 (2 channel * 2 bytes)
                if len(audio_bytes) % 4 != 0:
                    # Buang sisa byte agar kelipatan 4
                    audio_bytes = audio_bytes[:-(len(audio_bytes) % 4)]
                
                # Parse int16 stereo interleaved
                audio_int16 = np.frombuffer(audio_bytes, dtype=np.int16)
                
                # Reshape ke (num_samples, 2) – butuh jumlah sample genap
                if len(audio_int16) % 2 != 0:
                    audio_int16 = audio_int16[:-1]
                
                audio_stereo = audio_int16.reshape(-1, 2)
                
                # Konversi ke mono (rata-rata channel)
                audio_mono_int16 = np.mean(audio_stereo, axis=1).astype(np.int16)
                audio_mono_float = audio_mono_int16.astype(np.float32) / 32768.0
                
                # Resample 48kHz -> 16kHz
                audio_16k = audio_mono_float[::3]
                
                # ========== DEBUG LEVEL AUDIO ==========
                max_amp = np.max(np.abs(audio_mono_float))
                duration_sec = len(audio_mono_float) / 48000
                
                # 🔥 FIX: user_id_str digunakan untuk slicing
                print(f"🔊 User {user_id_str[:8]} | Max amplitude: {max_amp:.4f} | Duration: {duration_sec:.1f}s")
                
                # ========== VAD DENGAN THRESHOLD ADAPTIF ==========
                threshold = config.VAD_THRESHOLD
                if max_amp < 0.05:
                    print("⚠️ Audio sangat pelan, skip")
                    continue
                elif max_amp < 0.1:
                    threshold = 0.1
                    print(f"⚠️ Audio pelan, turunkan threshold ke {threshold}")
                elif max_amp < 0.2:
                    threshold = 0.15
                
                speech_segments = get_speech_timestamps(
                    audio_16k,
                    self.vad_model,
                    sampling_rate=16000,
                    threshold=threshold,
                    min_speech_duration_ms=1000,   # Minimal 1 detik
                    min_silence_duration_ms=500,
                )
                
                print(f"🎤 VAD: {len(speech_segments)} segments detected")
                
                for seg in speech_segments:
                    # Konversi indeks dari 16kHz ke 48kHz
                    start = seg['start'] * 3
                    end = seg['end'] * 3
                    
                    # Pastikan dalam rentang
                    if start >= len(audio_stereo):
                        continue
                    if end > len(audio_stereo):
                        end = len(audio_stereo)
                    if start >= end:
                        continue
                    
                    # Ambil segmen stereo asli
                    speech_stereo = audio_stereo[start:end]
                    speech_bytes = speech_stereo.flatten().tobytes()
                    
                    duration = len(speech_bytes) / 48000 / 2
                    if duration < 1.0:
                        continue
                    
                    if await self._save_speech_segment(guild_id, user_id_str, speech_bytes, channel_name):
                        total_segments += 1
            
            print(f"✅ Processed {total_segments} speech segments from {len(audio_dict)} users")
            
        except Exception as e:
            print(f"❌ Error processing recording: {e}")
            import traceback
            traceback.print_exc()

    async def _save_speech_segment(self, guild_id, user_id_str, audio_bytes, channel_name):
        """Simpan segmen suara, transkrip, dan simpan ke database"""
        try:
            duration = len(audio_bytes) / 48000 / 2
            if duration < 1.0:
                return False
            
            os.makedirs("data/voice_recordings", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            file_path = f"data/voice_recordings/{guild_id}_{user_id_str}_{timestamp}.wav"
            
            # Konversi bytes ke AudioSegment (stereo)
            audio_segment = AudioSegment(
                data=audio_bytes,
                sample_width=2,
                frame_rate=48000,
                channels=2
            )
            
            # Preprocessing untuk Whisper
            if audio_segment.dBFS != float('-inf'):
                audio_segment = audio_segment.apply_gain(-audio_segment.dBFS)
            audio_segment = audio_segment.high_pass_filter(80)
            audio_segment = audio_segment.compress_dynamic_range(
                threshold=-20.0,
                ratio=4.0,
                attack=5.0,
                release=50.0
            )
            
            # Mono untuk Whisper
            audio_segment = audio_segment.set_channels(1)
            audio_segment.export(file_path, format="wav")
            
            # Transkripsi dengan Whisper
            segments, info = self.whisper.transcribe(
                file_path,
                language="id",
                task="transcribe",
                vad_filter=True,
                vad_parameters=dict(
                    min_silence_duration_ms=500,
                    threshold=0.2
                ),
                temperature=0.0,
                condition_on_previous_text=False,
                initial_prompt="Angka, nomor, hitungan, percakapan bahasa Indonesia."
            )
            
            transcription = " ".join([seg.text for seg in segments]).strip()
            
            if not transcription:
                print(f"⚠️ Empty transcription for segment, skipping")
                if os.path.exists(file_path):
                    os.remove(file_path)
                return False
            
            # Simpan ke database (username sementara)
            username = f"User_{user_id_str[:8]}"
            
            message_data = {
                'message_id': f"voice_{guild_id}_{user_id_str}_{timestamp}",
                'user_id': user_id_str,
                'username': username,
                'message': f"[VOICE] {transcription}",
                'is_bot': 0,
                'channel': f"voice_{channel_name}",
                'timestamp': datetime.now()
            }
            self.db.save_message(message_data)
            print(f"🎙️ Transcribed ({duration:.1f}s): {transcription[:80]}...")
            
            # Hapus file sementara
            if os.path.exists(file_path):
                os.remove(file_path)
            
            return True
            
        except Exception as e:
            print(f"❌ ERROR in _save_speech_segment: {e}")
            import traceback
            traceback.print_exc()
            
            if 'file_path' in locals() and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass
            return False
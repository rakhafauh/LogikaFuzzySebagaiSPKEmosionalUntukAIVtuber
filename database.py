# database.py
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from config import DB_PATH

class ConversationDB:
    def __init__(self, db_path="data/conversations.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Buat tabel chat_logs sederhana"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT UNIQUE,
                user_id TEXT,
                username TEXT,
                message TEXT,
                is_bot BOOLEAN DEFAULT 0,
                channel TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Database initialized: {self.db_path}")
    
    def save_message(self, message_data):
        """Simpan satu pesan ke database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO chat_logs 
                (message_id, user_id, username, message, is_bot, channel, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                message_data.get('message_id'),
                message_data.get('user_id'),
                message_data.get('username'),
                message_data.get('message'),
                message_data.get('is_bot', 0),
                message_data.get('channel', 'unknown'),
                message_data.get('timestamp', datetime.now())
            ))
            conn.commit()
        except Exception as e:
            print(f"❌ Database error: {e}")
        finally:
            conn.close()
    
    def get_recent_chats(self, limit=50):
        """Ambil pesan terbaru"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT username, message, timestamp, is_bot
            FROM chat_logs
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    def count_messages(self):
        """Total pesan tersimpan"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM chat_logs")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_user_message_count(self, user_id, hours=24):
        """Hitung jumlah pesan user dalam N jam terakhir (untuk Fuzzy Emotion Engine)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM chat_logs
            WHERE user_id = ? AND is_bot = 0
            AND timestamp >= datetime('now', ?)
        ''', (user_id, f'-{hours} hours'))
        count = cursor.fetchone()[0]
        conn.close()
        return count

    def get_voice_transcripts(self, limit=20):
        """Ambil transkrip voice"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT username, message, timestamp
            FROM chat_logs
            WHERE message LIKE '[VOICE]%'
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        return rows

# Test jika dijalankan langsung
if __name__ == "__main__":
    db = ConversationDB()
    print(f"📊 Total messages: {db.count_messages()}")
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

from config import Config


class Database:
    def __init__(self):
        self.db_path = Config.DB_PATH
        self._init_db()
    
    def _init_db(self):
        self.db_path.parent.mkdir(exist_ok=True)
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                style TEXT NOT NULL,
                content TEXT NOT NULL,
                posted INTEGER DEFAULT 0,
                linkedin_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                posted_at TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    
    def save_post(self, topic: str, style: str, content: str) -> int:
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO posts (topic, style, content) VALUES (?, ?, ?)",
            (topic, style, content)
        )
        post_id = cursor.lastrowid or 0
        conn.commit()
        conn.close()
        return post_id
    
    def mark_posted(self, post_id: int, linkedin_id: str):
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE posts SET posted = 1, linkedin_id = ?, posted_at = ? WHERE id = ?",
            (linkedin_id, datetime.now(), post_id)
        )
        conn.commit()
        conn.close()
    
    def get_history(self, limit: int = 20) -> List[Dict]:
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, topic, style, content, posted, linkedin_id, created_at, posted_at "
            "FROM posts ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                "id": row[0],
                "topic": row[1],
                "style": row[2],
                "content": row[3],
                "posted": bool(row[4]),
                "linkedin_id": row[5],
                "created_at": row[6],
                "posted_at": row[7]
            }
            for row in rows
        ]
    
    def get_stats(self) -> dict:
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM posts")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM posts WHERE posted = 1")
        posted = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_generated": total,
            "total_posted": posted
        }
    
    def delete_post(self, post_id: int):
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute("DELETE FROM posts WHERE id = ?", (post_id,))
        conn.commit()
        conn.close()


database = Database()
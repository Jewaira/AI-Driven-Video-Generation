import sqlite3
from typing import Dict, List, Optional
from ..utils.config import DATABASE_PATH
from .models import DatabaseManager

class CharacterManager:
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        # Create the table and default characters on first run
        DatabaseManager(db_path)
    
    def get_character(self, character_id: int) -> Optional[Dict]:
        """Fetch character from database by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, gender, visual_description, voice_style, tts_voice
                FROM characters WHERE id = ?
            ''', (character_id,))
            
            row = cursor.fetchone()
            if row:
                return {
                    'id': row[0],
                    'name': row[1],
                    'gender': row[2],
                    'visual_description': row[3],
                    'voice_style': row[4],
                    'tts_voice': row[5]
                }
            return None
    
    def get_all_characters(self) -> List[Dict]:
        """Return all available characters"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, gender, visual_description, voice_style, tts_voice
                FROM characters
            ''')
            
            rows = cursor.fetchall()
            return [
                {
                    'id': row[0],
                    'name': row[1],
                    'gender': row[2],
                    'visual_description': row[3],
                    'voice_style': row[4],
                    'tts_voice': row[5]
                }
                for row in rows
            ]
    
    def add_character(self, character_data: Dict) -> int:
        """Store new character in database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO characters (name, gender, visual_description, voice_style, tts_voice)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                character_data['name'],
                character_data['gender'],
                character_data['visual_description'],
                character_data['voice_style'],
                character_data['tts_voice']
            ))
            
            conn.commit()
            return cursor.lastrowid

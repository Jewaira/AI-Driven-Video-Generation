import sqlite3
import os
from typing import Dict, List, Optional

class DatabaseManager:
    def __init__(self, db_path: str = "data/characters.db"):
        self.db_path = db_path
        self._ensure_data_directory()
        self._create_tables()
    
    def _ensure_data_directory(self):
        """Ensure the data directory exists"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _create_tables(self):
        """Create the characters table if it doesn't exist"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create characters table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS characters (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    gender TEXT NOT NULL,
                    visual_description TEXT NOT NULL,
                    voice_style TEXT NOT NULL,
                    tts_voice TEXT NOT NULL
                )
            ''')
            
            # Check if table is empty and insert default characters
            cursor.execute("SELECT COUNT(*) FROM characters")
            if cursor.fetchone()[0] == 0:
                self._insert_default_characters(cursor)
            
            conn.commit()
    
    def _insert_default_characters(self, cursor):
        """Insert the default characters as specified in the plan"""
        default_characters = [
            (1, 'Alex', 'male', 'Professional educator with glasses, friendly demeanor', 'formal and clear', 'alloy'),
            (2, 'Sarah', 'female', 'Engaging storyteller with warm smile, casual attire', 'conversational and enthusiastic', 'nova')
        ]
        
        cursor.executemany('''
            INSERT INTO characters (id, name, gender, visual_description, voice_style, tts_voice)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', default_characters)
    
    def get_character(self, character_id: int) -> Optional[Dict]:
        """Get a character by ID"""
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
        """Get all characters from the database"""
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
        """Add a new character to the database"""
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
    
    def update_character(self, character_id: int, character_data: Dict) -> bool:
        """Update an existing character"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE characters 
                SET name = ?, gender = ?, visual_description = ?, voice_style = ?, tts_voice = ?
                WHERE id = ?
            ''', (
                character_data['name'],
                character_data['gender'],
                character_data['visual_description'],
                character_data['voice_style'],
                character_data['tts_voice'],
                character_id
            ))
            
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_character(self, character_id: int) -> bool:
        """Delete a character from the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM characters WHERE id = ?', (character_id,))
            conn.commit()
            return cursor.rowcount > 0


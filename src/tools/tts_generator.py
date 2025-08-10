from langchain.tools import BaseTool
from openai import OpenAI
from typing import Dict
import os
import time
from ..utils.config import AUDIO_OUTPUT_DIR
from pydantic import PrivateAttr

class TTSGenerator(BaseTool):
    name: str = "tts_generator"
    description: str = "Converts text to speech using OpenAI TTS and maps characters to their voices"
    
    # Declare attributes so Pydantic BaseModel allows them
    output_dir: str = AUDIO_OUTPUT_DIR
    _client: OpenAI = PrivateAttr(default_factory=OpenAI)

    def __init__(self, output_dir: str = AUDIO_OUTPUT_DIR):
        super().__init__()
        # Set field value and ensure directory exists
        self.output_dir = output_dir
        self._ensure_output_directory()
    
    def _ensure_output_directory(self):
        """Ensure the audio output directory exists"""
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _run(self, dialogue_line: Dict) -> str:
        """
        Convert a dialogue line to speech using OpenAI TTS.
        
        Args:
            dialogue_line (Dict): Dialogue line with structure:
                {
                    "character": str,
                    "text": str,
                    "duration": float
                }
            
        Returns:
            str: Path to the generated audio file
        """
        
        try:
            # Extract character and text
            character_name = dialogue_line.get("character", "")
            text = dialogue_line.get("text", "")
            
            if not text.strip():
                raise ValueError("Empty text provided for TTS generation")
            
            # Map character to voice (Alex->alloy, Sarah->nova)
            voice_mapping = {
                "Alex": "alloy",
                "Sarah": "nova"
            }
            
            voice = voice_mapping.get(character_name, "alloy")  # Default to alloy if character not found
            
            # Generate unique filename
            timestamp = int(time.time() * 1000)
            filename = f"{character_name.lower()}_{timestamp}.mp3"
            file_path = os.path.join(self.output_dir, filename)
            
            # Generate speech using OpenAI TTS
            response = self._client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text
            )
            
            # Save the audio file
            with open(file_path, "wb") as f:
                f.write(response.content)
            
            print(f"Generated TTS for {character_name}: {file_path}")
            return file_path
            
        except Exception as e:
            print(f"Error generating TTS for {dialogue_line.get('character', 'unknown')}: {e}")
            # Return a placeholder path in case of error
            return f"{self.output_dir}error_{int(time.time())}.mp3"
    
    def generate_batch(self, dialogue_lines: list) -> list:
        """
        Generate TTS for multiple dialogue lines.
        
        Args:
            dialogue_lines (list): List of dialogue line dictionaries
            
        Returns:
            list: List of audio file paths
        """
        audio_files = []
        
        for dialogue_line in dialogue_lines:
            try:
                audio_path = self._run(dialogue_line)
                audio_files.append(audio_path)
            except Exception as e:
                print(f"Error processing dialogue line: {e}")
                # Continue with next line instead of failing completely
                continue
        
        return audio_files
    
    def validate_audio_file(self, file_path: str) -> bool:
        """
        Validate that the generated audio file exists and is not empty.
        
        Args:
            file_path (str): Path to the audio file
            
        Returns:
            bool: True if file is valid, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                return False
            
            # Check if file has content (more than 1KB)
            file_size = os.path.getsize(file_path)
            return file_size > 1024
            
        except Exception:
            return False

import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DATABASE_PATH = "data/characters.db"
AUDIO_OUTPUT_DIR = "data/audio/"
IMAGE_OUTPUT_DIR = "data/images/"
VIDEO_OUTPUT_DIR = "data/videos/"


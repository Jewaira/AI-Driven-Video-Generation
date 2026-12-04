## Content Factory — Architecture and Technical Overview

### Overview
Content Factory is an AI-driven pipeline that generates short educational videos from a single topic prompt. It orchestrates curriculum planning, dialogue generation, text-to-speech, image creation, video assembly, and multi-stage QA using a LangGraph state machine.

- **CLI entrypoint**: `main.py`
- **API server**: `api.py` (FastAPI, endpoint: POST `/generate`)
- **Core orchestrator**: `src/agents/video_agent.py` (LangGraph `StateGraph`)
- **Tools**: `src/tools/*` (curriculum, dialogue, TTS, image, video)
- **QA utilities**: `src/utils/qa_checker.py`
- **Characters DB**: SQLite at `data/characters.db` managed via `src/database/*`

---

### High-level Architecture
```mermaid
graph TD
    U["User Topic"] --> A["Curriculum Generator"]
    A --> B["Dialogue Generator"]
    B --> B1["Dialogue QA"]
    B1 --> C["TTS Generator"]
    C --> C1["Audio QA"]
    B --> D["Image Generator"]
    C1 --> E["Video Assembler"]
    D --> E
    E --> F["Final QA"]
    F --> O["Final MP4"]
```

Execution modes:
- **CLI**: `python main.py` prompts for a topic and runs the full graph.
- **API**: `POST /generate` with `{ "topic": "..." }` returns `{ "video_path": "..." }`.

---

### Agent Orchestration (LangGraph)
- File: `src/agents/video_agent.py`
- Framework: `langgraph.graph.StateGraph`
- Nodes (linear with QA checkpoints):
  - `curriculum` → `dialogue` → `dialogue_qa` → `tts` → `audio_qa` → `image` → `video` → `final_qa`
- Edges: `START -> curriculum -> ... -> final_qa -> END`

State schema (`VideoState`):
```python
{
  "topic": str,
  "curriculum": list[dict],
  "dialogues": list[dict],
  "audio_files": list[str],
  "image_files": list[str],
  "final_video": str,
  "characters": list[dict],
  "qa_results": dict,
}
```

---

### Models and Providers
- **LLM (curriculum/dialogue)**: OpenAI via LangChain `ChatOpenAI(model="gpt-4", temperature=0.7/0.8)`
  - Files: `src/tools/curriculum_generator.py`, `src/tools/dialogue_generator.py`
- **TTS**: OpenAI `audio.speech.create(model="tts-1", voice={alloy|nova})`
  - File: `src/tools/tts_generator.py`
  - Character → Voice mapping: Alex→alloy, Sarah→nova
- **Image Generation**: OpenAI Images `images.generate(model="dall-e-3", size="1792x1024", response_format="b64_json")`
  - File: `src/tools/image_generator.py`
- **Video Processing**: MoviePy for clips, audio sync, compositing, export
  - File: `src/tools/video_assembler.py`

---

### Tools (Pipeline Steps)
- **CurriculumGenerator** (`src/tools/curriculum_generator.py`)
  - Purpose: Break a topic into 3–5 subtopics with intro/body/summary/duration
  - Tech: LangChain `BaseTool`, `ChatOpenAI(gpt-4)`; JSON-structured output with fallbacks

- **DialogueGenerator** (`src/tools/dialogue_generator.py`)
  - Purpose: Generate conversational dialogue among characters per subtopic
  - Tech: LangChain `BaseTool`, `ChatOpenAI(gpt-4)`; validates required fields and character names; has fallback

- **TTSGenerator** (`src/tools/tts_generator.py`)
  - Purpose: Convert dialogue lines to speech
  - Tech: OpenAI Python SDK (`model="tts-1"`); outputs `.mp3` to `data/audio/`; simple voice mapping; batch helper and file validation

- **ImageGenerator** (`src/tools/image_generator.py`)
  - Purpose: Generate scene images (and optional avatars/backgrounds)
  - Tech: OpenAI Images (`model="dall-e-3"`), saves PNG to `data/images/` via base64 decode; placeholder fallback

- **VideoAssembler** (`src/tools/video_assembler.py`)
  - Purpose: Compose final video from images + audio + captions; add fades and captions
  - Tech: MoviePy v2 API (`ImageClip.with_duration`, `with_audio`, `with_effects`); export H.264/AAC MP4 at 24 fps to `data/videos/`; fallback short clip on failure

---

### Quality Assurance (`src/utils/qa_checker.py`)
- **Audio Sync**: Compares actual vs expected durations with ±0.5s tolerance (MoviePy `AudioFileClip`)
- **Character Consistency**: Checks consistent `tts_voice` and `voice_style` per character across dialogues
- **Video Quality**:
  - Duration within 240–360s (target ~300s)
  - Resolution ≥ 1280×720
  - File size < 500 MB
- **Full QA Summary**: Aggregates results and computes `overall_valid`

---

### Data and Persistence
- **SQLite DB**: `data/characters.db`
  - Tables:
    - `characters(id INTEGER PRIMARY KEY, name TEXT, gender TEXT, visual_description TEXT, voice_style TEXT, tts_voice TEXT)`
  - Default rows (if initialized via `DatabaseManager` in `src/database/models.py`):
    - Alex (male, formal/clear, `tts_voice=alloy`)
    - Sarah (female, conversational/enthusiastic, `tts_voice=nova`)
- **Access Layer**: `src/database/character_manager.py` (read/write helpers used by the agent)
- **Artifacts**:
  - Audio: `data/audio/*.mp3`
  - Images: `data/images/*.png`
  - Video: `data/videos/*.mp4`

---

### Configuration
- File: `src/utils/config.py`
- Environment: `.env` via `python-dotenv` (also loaded in `main.py` and `api.py`)
- Variables and paths:
  - `OPENAI_API_KEY` (required for LLM, TTS, Images)
  - `DATABASE_PATH = data/characters.db`
  - `AUDIO_OUTPUT_DIR = data/audio/`
  - `IMAGE_OUTPUT_DIR = data/images/`
  - `VIDEO_OUTPUT_DIR = data/videos/`

---

### API Surface
- FastAPI app: `api.py`
  - `POST /generate` → body: `{ "topic": str }` → returns `{ "video_path": str }`
  - On request: builds agent (`create_video_agent()`), runs graph with `{ "topic": topic }`, returns `final_video` path

- CLI app: `main.py`
  - Prompts for topic; prints progress; runs graph; prints output path and QA summary

---

### Dependencies (key)
- Orchestration: `langgraph`, `langchain`, `langchain-openai`
- Models/SDKs: `openai` (LLM, TTS, Images)
- Media: `moviepy`, `Pillow`, `imageio`, `imageio-ffmpeg`
- Web/API: `fastapi`, `uvicorn`, `pydantic`
- Utilities: `python-dotenv`, `numpy`, `tqdm`, `requests`

See `requirements.txt` for exact versions.

---

### Error Handling and Fallbacks
- Curriculum/Dialogue: JSON parse errors fall back to simple structured content
- TTS/Image: On failure, logs and returns placeholder paths (images use generated placeholder)
- Video Assembly: On failure, creates short fallback video with message
- QA: Logs issues but does not halt generation; final summary indicates pass/fail per check

---

### Notable Implementation Details
- Uses MoviePy v2 APIs (`with_duration`, `with_audio`, effect classes `FadeIn`/`FadeOut`)
- Captions rendered via `TextClip(method='label', font='Arial-Bold')`
- Image generation requests `1792x1024` for scenes and `1024x1024` for avatars/background helpers
- Character voice mapping currently hard-coded; extend via DB `tts_voice`

---

### Potential Improvements
- Streamed or parallelized TTS and image generation per scene for speed
- More robust caption timing from dialogue durations
- Configurable models (e.g., `gpt-4o`, image sizes), voices, styles via `.env`
- Persist and reuse assets; idempotent reruns by topic hash
- Expand QA: speech rate/energy checks, lip-sync alignment, content safety 
## Technology Stack and Versions

### Runtime
- **Python**: 3.12.x (venv indicates Python 3.12)
- **OS**: Cross-platform; developed/tested on Windows 10

### API & Web
- **FastAPI**: 0.115.6
- **Uvicorn**: 0.30.6

### AI Orchestration & Agents
- **LangChain**: 0.3.27
- **langchain-core**: 0.3.74
- **langchain-openai**: 0.3.28
- **LangGraph**: 0.6.4
- **langgraph-checkpoint**: 2.1.1
- **langgraph-prebuilt**: 0.6.4
- **langgraph-sdk**: 0.2.0

### OpenAI SDKs & Models
- **openai (Python SDK)**: 1.99.3
- **Models used**:
  - `gpt-4` (chat/LLM via LangChain)
  - `dall-e-3` (image generation)
  - `tts-1` (text-to-speech)

### Media Processing
- **moviepy**: 2.2.1
- **imageio**: 2.37.0
- **imageio-ffmpeg**: 0.6.0 (FFmpeg bridge)
- **Pillow (PIL)**: 11.3.0
- **numpy**: 2.3.2

### Utilities & Config
- **python-dotenv**: 1.1.1
- **Pydantic**: 2.11.7
- **requests**: 2.32.4

### Data Layer
- **sqlite3**: stdlib (no pip version)

### Notes
- Ensure `OPENAI_API_KEY` is set in `.env` for OpenAI-dependent components.
- FFmpeg is required by MoviePy; it is accessed via `imageio-ffmpeg`.





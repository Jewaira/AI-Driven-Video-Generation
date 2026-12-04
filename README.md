# AI Educational Video Generator

[![CI](https://github.com/Jewaira/AI-Driven-Video-Generation/actions/workflows/ci.yml/badge.svg)](https://github.com/Jewaira/AI-Driven-Video-Generation/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![LangGraph](https://img.shields.io/badge/orchestration-LangGraph-purple)

**Type one topic, get back a narrated, illustrated explainer video with two characters, built by a LangGraph agent with quality checks at every stage.**

<!-- DEMO: record one run (topic in, video out) and save a 10-15 second GIF as docs/demo.gif -->
![Demo](docs/demo.gif)

▶️ **Full sample video:** <!-- paste a YouTube or Google Drive link here -->

---

## How it works

```mermaid
flowchart LR
    T([Topic]) --> C[Curriculum<br/>GPT plans 3-5 subtopics]
    C --> D[Dialogue<br/>Alex & Sarah script]
    D --> DQ{Dialogue QA<br/>voice & style consistency}
    DQ --> S[Text-to-speech<br/>one voice per character]
    S --> AQ{Audio QA<br/>duration within 0.5 s}
    AQ --> I[Images<br/>one scene per subtopic]
    I --> V[Video assembly<br/>MoviePy, captions, fades]
    V --> FQ{Final QA<br/>length, resolution, size}
    FQ --> O([MP4])
    DB[(SQLite<br/>characters)] -.-> D
```

Each box is a node in a LangGraph `StateGraph` (`src/agents/video_agent.py`). The state carries the curriculum, dialogue, audio files, images and QA results from one step to the next. Characters, their looks and their voices live in SQLite, so the same character always sounds and looks the same.

## What it produces

| | |
| --- | --- |
| Input | One topic, e.g. "How vaccines work" |
| Structure | 3-5 subtopics, each with an intro, explanation and summary |
| Characters | Alex (formal educator) and Sarah (enthusiastic storyteller), each with a fixed voice |
| Output | MP4, H.264/AAC, 24 fps, at least 1280x720 |
| Target length | About 5 minutes (QA accepts 4-6) |
| Quality checks | Character voice and style consistency, audio timing (±0.5 s), final length, resolution and file size |
| Interfaces | CLI (`main.py`) and REST API (`POST /generate`) |

<!-- After a real run, add: total generation time, API cost per video, and the QA pass rate over 10 topics. Numbers make this README stand out. -->

## Run it in 3 commands

```bash
git clone https://github.com/Jewaira/AI-Driven-Video-Generation.git && cd AI-Driven-Video-Generation
pip install -r requirements.txt
cp .env.sample .env   # add your OpenAI key, then: python main.py
```

Or start the API with `uvicorn api:app --reload` and call:

```bash
curl -X POST localhost:8000/generate -H "Content-Type: application/json" -d '{"topic": "How vaccines work"}'
```

Requires Python 3.10+ and an OpenAI API key (used for the script, voices and images).

## Tests

```bash
pip install pytest
pytest -q
```

The tests cover the QA checks, the character database and the graph's structure. They don't call OpenAI, so they run in CI without a key.

## Project layout

```
main.py                    CLI entry point
api.py                     FastAPI app (POST /generate)
src/agents/video_agent.py  LangGraph workflow: nodes and edges
src/tools/                 curriculum, dialogue, TTS, image and video tools
src/utils/qa_checker.py    audio, character and video quality checks
src/database/              SQLite character store
tests/                     unit tests
docs/ARCHITECTURE.md       full technical write-up
```

## Tech stack

LangGraph · LangChain · OpenAI (GPT, TTS, image generation) · MoviePy · FastAPI · SQLite · pytest · GitHub Actions

## Roadmap

- [ ] Retry a step automatically when its QA check fails (conditional edges), instead of only logging it
- [ ] Generate images in parallel with audio to cut total time
- [ ] Run `/generate` as a background job with a status endpoint
- [ ] Choose models and voices through `.env`

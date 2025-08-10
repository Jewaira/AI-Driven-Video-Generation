from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from src.agents.video_agent import create_video_agent

load_dotenv()

app = FastAPI(title="AI-Driven-Video Generation")


class GenerateRequest(BaseModel):
    topic: str


class GenerateResponse(BaseModel):
    video_path: str


@app.post("/generate", response_model=GenerateResponse)
def generate_video(payload: GenerateRequest) -> GenerateResponse:
    topic = (payload.topic or "").strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty")

    try:
        agent = create_video_agent()
        result = agent.invoke({"topic": topic})
        video_path = result.get("final_video")
        if not video_path:
            raise HTTPException(status_code=500, detail="Video generation failed")
        return GenerateResponse(video_path=video_path)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



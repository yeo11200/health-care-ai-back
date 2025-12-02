# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .bedrock_client import (
    call_deepseek,
    build_health_prompt,
    AWS_REGION,
    BEDROCK_MODEL_ID,
)

app = FastAPI(title="Bedrock DeepSeek API")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://health-care-ai-ruddy.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    prompt: str
    max_tokens: int | None = 512
    temperature: float | None = 0.6
    top_p: float | None = 0.9


class GenerateResponse(BaseModel):
    result: str
    model_id: str
    region: str


class HealthProfile(BaseModel):
    age: int
    gender: str  # "male" | "female" | 기타
    weight: float
    smoking: bool
    medications: str | None = None
    concerns: list[str] | None = None
    lifestyle: list[str] | None = None


class HealthRecommendationRequest(BaseModel):
    profile: HealthProfile
    max_tokens: int | None = 2048
    temperature: float | None = 0.6
    top_p: float | None = 0.9


@app.get("/health")
def health():
    return {
        "status": "ok",
        "region": AWS_REGION,
        "model_id": BEDROCK_MODEL_ID,
    }


@app.post("/deepseek/generate", response_model=GenerateResponse)
def deepseek_generate(req: GenerateRequest):
    text = call_deepseek(
        prompt=req.prompt,
        max_tokens=req.max_tokens or 512,
        temperature=req.temperature or 0.6,
        top_p=req.top_p or 0.9,
    )
    return GenerateResponse(
        result=text,
        model_id=BEDROCK_MODEL_ID,
        region=AWS_REGION,
    )


@app.post("/health/recommend", response_model=GenerateResponse)
def health_recommend(req: HealthRecommendationRequest):
    print(req)
    prompt = build_health_prompt(
        age=req.profile.age,
        gender=req.profile.gender,
        weight=req.profile.weight,
        smoking=req.profile.smoking,
        medications=req.profile.medications,
        concerns=req.profile.concerns,
        lifestyle=req.profile.lifestyle,
    )
    print(prompt)
    text = call_deepseek(
        prompt=prompt,
        max_tokens=req.max_tokens or 2048,
        temperature=req.temperature or 0.6,
        top_p=req.top_p or 0.9,
    )
    print(text)
    return GenerateResponse(
        result=text,
        model_id=BEDROCK_MODEL_ID,
        region=AWS_REGION,
    )
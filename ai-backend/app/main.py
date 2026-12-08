import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.graph import run_assistant_graph
from app.schemas import AssistantRequest, AssistantResponse

load_dotenv()

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

app = FastAPI(
    title="AR Digitals Multi-Agent AI Backend",
    description="Python LangGraph backend for AR Digitals website assistant.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "ar-digitals-ai-backend"}


@app.post("/chat", response_model=AssistantResponse)
async def chat(request: AssistantRequest) -> AssistantResponse:
    return await run_assistant_graph(request)

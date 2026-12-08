# AR Digitals Python AI Backend

This is the separate Python agentic AI backend for the AR Digitals website.

## What It Does

- Runs a LangGraph multi-agent workflow.
- Routes user messages to specialist agents.
- Uses RAG-style retrieval over AR Digitals website knowledge.
- Calls Gemini when `GEMINI_API_KEY` is available.
- Falls back to local rule-based responses when the API key is missing.
- Supports website audit, campaign planning, email drafting, career help, and resume fit review.

## Run Locally

```bash
cd ai-backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

The Next.js website sends chat requests to:

```txt
http://127.0.0.1:8000/chat
```

## Interview Pitch

The frontend is a Next.js website. The AI system is a separate Python FastAPI service using LangGraph, RAG, Gemini, and tool-calling style modules. The website communicates with the Python backend through an API bridge.

import os

import httpx

GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models"


def _configured_models() -> list[str]:
    primary_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    fallback_models = os.getenv(
        "GEMINI_FALLBACK_MODELS",
        "gemini-3.5-flash,gemini-3.1-flash-lite,gemini-2.5-flash,gemini-2.5-flash-lite,gemini-2.0-flash-lite",
    )
    models = [primary_model, *fallback_models.split(",")]
    clean_models: list[str] = []
    for model in models:
        model_name = model.strip().removeprefix("models/")
        if model_name and model_name not in clean_models:
            clean_models.append(model_name)
    return clean_models


async def generate_with_gemini(prompt: str) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return None

    payload = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}

    async with httpx.AsyncClient(timeout=25) as client:
        for model in _configured_models():
            response = await client.post(
                f"{GEMINI_ENDPOINT}/{model}:generateContent",
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
                json=payload,
            )

            if response.status_code >= 400:
                continue

            data = response.json()
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            answer = "".join(part.get("text", "") for part in parts).strip()
            if answer:
                return answer

    return None

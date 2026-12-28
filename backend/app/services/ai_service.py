from pathlib import Path
import httpx
from fastapi import HTTPException
from app.core.config import GROQ_API_KEY, GROQ_MODEL

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"

def prompt(name: str, level: str = "Beginner") -> str:
    return (PROMPTS / f"{name}_prompt.txt").read_text(encoding="utf-8") + f"\nExplanation level: {level}."

async def generate(system: str, messages: list[dict], structured: bool = False) -> str:
    if not GROQ_API_KEY:
        raise HTTPException(503, "Groq is not configured. Set GROQ_API_KEY on the backend.")
    payload = {"model": GROQ_MODEL, "messages": [{"role": "system", "content": system}, *messages]}
    if structured:
        payload["response_format"] = {"type": "json_object"}
    try:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, json=payload)
            if response.status_code == 429:
                raise HTTPException(429, "Groq's usage limit was reached. Please try again later.")
            if response.status_code in (401, 403):
                raise HTTPException(503, "Groq could not accept the configured API key.")
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"].strip()
            if not content:
                raise HTTPException(502, "The model returned an empty response. Please retry.")
            return content
    except (httpx.HTTPError, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        raise HTTPException(503, "Groq is unavailable. Please retry or check the backend configuration.") from exc
    
async def status():
    return {"running": bool(GROQ_API_KEY), "installed": bool(GROQ_API_KEY), "model": GROQ_MODEL, "provider": "groq"}

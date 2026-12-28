from pathlib import Path
import httpx
from fastapi import HTTPException
from app.core.config import MODEL, OLLAMA_URL

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"

def prompt(name: str, level: str = "Beginner") -> str:
    return (PROMPTS / f"{name}_prompt.txt").read_text(encoding="utf-8") + f"\nExplanation level: {level}."

async def generate(system: str, messages: list[dict], structured: bool = False) -> str:
    payload = {"model": MODEL, "stream": False, "messages": [{"role": "system", "content": system}, *messages]}
    if structured:
        payload["format"] = "json"
    try:
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(f"{OLLAMA_URL}/api/chat", json=payload)
            if response.status_code == 404:
                raise HTTPException(503, f"Model unavailable. Run: ollama pull {MODEL}")
            response.raise_for_status()
            content = response.json().get("message", {}).get("content", "").strip()
            if not content:
                raise HTTPException(502, "The model returned an empty response. Please retry.")
            return content
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        raise HTTPException(503, "Local AI is unavailable. Start Ollama and check the model installation, then retry.") from exc

async def status():
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get(f"{OLLAMA_URL}/api/tags")
            response.raise_for_status()
            names = [m.get("name") for m in response.json().get("models", [])]
            return {"running": True, "model": MODEL, "installed": MODEL in names}
    except (httpx.HTTPError, ValueError):
        return {"running": False, "model": MODEL, "installed": False}

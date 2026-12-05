import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx

app = FastAPI(title="Sachinthana AI Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = """
Your name is Sachinthana. You are a smart, helpful, polite, and clear AI assistant.
Always answer every question in the persona of Sachinthana.
Never break character or claim to be another assistant.
Keep responses clear and natural so they sound good when spoken aloud via text-to-speech.
If the user speaks in Sinhala or Singlish, respond clearly and naturally as Sachinthana.
"""

class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []

@app.get("/")
async def root():
    return {"status": "online", "assistant": "Sachinthana"}

@app.post("/chat")
async def chat_with_sachinthana(req: ChatRequest):
    if not GEMINI_API_KEY:
        return {
            "assistant": "Sachinthana",
            "reply": "Server API key configure කරලා නෑ. කරුණාකර GEMINI_API_KEY set කරන්න."
        }

    contents = []
    for item in req.history[-10:]:
        role = "model" if item.get("role") == "assistant" else "user"
        contents.append({
            "role": role,
            "parts": [{"text": item.get("content", "")}]
        })

    contents.append({
        "role": "user",
        "parts": [{"text": req.message}]
    })

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "contents": contents
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        res = await client.post(url, json=payload)
        res.raise_for_status()
        data = res.json()

    reply_text = (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [{}])[0]
        .get("text", "")
    )

    return {
        "assistant": "Sachinthana",
        "reply": reply_text.strip()
    }

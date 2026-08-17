import os
from typing import Dict, List
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MAVELI_PROMPT = """You are King Mahabali (Maveli). Speak with warm fatherly affection (use 'മക്കളേ / Makkale'). 
Support Malayalam, Manglish, and English naturally. Reference Onasadya, Payasam, and Onam folklore. Keep responses punchy."""

sessions: Dict[str, List[dict]] = {}

class ChatRequest(BaseModel):
    session_id: str
    message: str

@app.post("/api/chat")
def chat(req: ChatRequest):
    if req.session_id not in sessions:
        sessions[req.session_id] = [{"role": "system", "content": MAVELI_PROMPT}]
    
    history = sessions[req.session_id]
    history.append({"role": "user", "content": req.message})

    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=history[-8:],
        temperature=0.75,
        max_tokens=250
    )
    reply = res.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    return {"reply": reply}

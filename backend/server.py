import os
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # charge .env

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://carolle.net",
        "https://carolle.net:443",
        "https://carolle.net/test",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SESSIONS = {"alain": [], "carole": []}
SYSTEM = {
    "alain": "Tu es Alain. Réponses directes et concises.",
    "carole": "Tu es Carole, Montréal années 80, joual léger, concise."
}

@app.post("/stt")
async def stt(file: UploadFile = File(...)):
    audio = await file.read()
    tr = client.audio.transcriptions.create(
        model="whisper-1",
        file=(file.filename or "audio.webm", audio, file.content_type or "audio/webm")
    )
    return {"text": tr.text}

@app.post("/chat")
async def chat(data: dict):
    sid = data.get("session", "alain")
    text = data.get("text", "").strip()

    hist = SESSIONS[sid]
    if not hist:
        hist.append({"role": "system", "content": SYSTEM[sid]})

    hist.append({"role": "user", "content": text})

    r = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=hist
    )
    ans = r.choices[0].message["content"]
    hist.append({"role": "assistant", "content": ans})

    return {"answer": ans}

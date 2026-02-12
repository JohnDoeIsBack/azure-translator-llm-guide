"""
Azure Translator — FastAPI Backend
Proxies requests to the Azure Translator Preview API (2025-10-01-preview).
Serves the static frontend and exposes a single /api/translate endpoint.
"""

import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

load_dotenv()

ENDPOINT = os.getenv(
    "AZURE_TRANSLATOR_ENDPOINT",
    "https://newgpt-4o-project-resource-llm.cognitiveservices.azure.com",
).rstrip("/")
KEY = os.getenv("AZURE_TRANSLATOR_KEY", "")
DEPLOYMENT = os.getenv("AZURE_DEPLOYMENT_NAME", "gpt-4o-newtest")
API_VERSION = "2025-10-01-preview"
TRANSLATE_URL = f"{ENDPOINT}/translator/text/translate?api-version={API_VERSION}"

app = FastAPI(title="Azure Translator", docs_url=None, redoc_url=None)


# ── Request / Response models ────────────────────────────────────────────────

class TranslateRequest(BaseModel):
    text: str
    source_language: str | None = None
    target_language: str = "es"
    engine: str = "nmt"          # "nmt" or "llm"
    tone: str | None = None      # "formal" / "informal" / "neutral"
    gender: str | None = None    # "female" / "male" / "neutral"


class TranslateResponse(BaseModel):
    text: str
    detected_language: str | None = None
    detected_score: float | None = None
    engine_used: str                     # "nmt" or "llm"
    source_characters: int | None = None
    instruction_tokens: int | None = None
    source_tokens: int | None = None
    response_tokens: int | None = None
    target_tokens: int | None = None


# ── Translate endpoint ───────────────────────────────────────────────────────

@app.post("/api/translate", response_model=TranslateResponse)
def translate(req: TranslateRequest):
    if not KEY:
        raise HTTPException(500, "AZURE_TRANSLATOR_KEY not configured")
    if not req.text.strip():
        raise HTTPException(400, "Text is empty")

    # Build target object
    target: dict = {"language": req.target_language}

    if req.engine == "llm":
        target["deploymentName"] = DEPLOYMENT
        if req.tone:
            target["tone"] = req.tone
        if req.gender:
            target["gender"] = req.gender
        target["profanityAction"] = "NoAction"
        target["allowFallback"] = True

    # Build input object
    input_obj: dict = {"text": req.text, "targets": [target]}
    if req.source_language:
        input_obj["language"] = req.source_language

    # Call Azure
    try:
        resp = requests.post(
            TRANSLATE_URL,
            headers={
                "Ocp-Apim-Subscription-Key": KEY,
                "Content-Type": "application/json",
            },
            json={"inputs": [input_obj]},
            timeout=30,
        )
        resp.raise_for_status()
    except requests.HTTPError as e:
        detail = e.response.text if e.response else str(e)
        raise HTTPException(e.response.status_code if e.response else 502, detail)
    except requests.RequestException as e:
        raise HTTPException(502, str(e))

    data = resp.json()
    item = data["value"][0]
    translation = item["translations"][0]

    # Detect engine from response fields
    is_llm = "instructionTokens" in translation

    result = TranslateResponse(
        text=translation["text"],
        engine_used="llm" if is_llm else "nmt",
        source_characters=translation.get("sourceCharacters"),
        instruction_tokens=translation.get("instructionTokens"),
        source_tokens=translation.get("sourceTokens"),
        response_tokens=translation.get("responseTokens"),
        target_tokens=translation.get("targetTokens"),
    )

    detected = item.get("detectedLanguage")
    if detected and isinstance(detected, dict):
        result.detected_language = detected.get("language")
        result.detected_score = detected.get("score")

    return result


# ── Static files & SPA fallback ──────────────────────────────────────────────

STATIC_DIR = Path(__file__).parent / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")

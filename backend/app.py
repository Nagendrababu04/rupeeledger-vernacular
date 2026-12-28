from pathlib import Path
import tempfile
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from backend.ledger_engine import audit_items
from backend.sarvam_client import (
    SUPPORTED_LANGUAGES,
    extract_receipt_text,
    synthesize_verdict_audio,
    transcribe_voice_note,
    translate_summary,
)

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_FILE = BASE_DIR / "frontend" / "index.html"

app = FastAPI(title="RupeeLedger Vernacular API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AuditItem(BaseModel):
    name: str
    qty: float = 1.0
    unit_price: float

class AuditRequest(BaseModel):
    items: list[AuditItem]
    history_prices: dict[str, float] | None = None
    target_language: str = "te-IN"
    include_audio: bool = False

@app.get("/")
def serve_frontend():
    return FileResponse(FRONTEND_FILE)

@app.get("/health")
def health() -> dict:
    return {"status": "ok", "supported_languages": SUPPORTED_LANGUAGES}

@app.post("/audit")
def audit_receipt(payload: AuditRequest) -> dict:
    result = audit_items(
        [item.model_dump() for item in payload.items],
        payload.history_prices,
    )
    summary_text = (
        f"Verdict {result['verdict']}. Total {result['computed_total']} rupees. "
        f"Potential savings {result['potential_savings']} rupees."
    )
    translated = translate_summary(
        summary_text,
        payload.target_language,
        verdict=result["verdict"],
        total=result["computed_total"],
        savings=result["potential_savings"],
    )
    response: dict = {
        **result,
        "target_language": payload.target_language,
        "summary_en": summary_text,
        "summary_localized": translated["text"],
        "translation_mode": translated["mode"],
    }
    if payload.include_audio:
        response["audio"] = synthesize_verdict_audio(translated["text"], payload.target_language)
    return response

@app.post("/audit/receipt-image")
async def audit_receipt_image(
    file: UploadFile = File(...),
    target_language: str = Form("te-IN"),
) -> dict:
    suffix = Path(file.filename or "receipt.png").suffix or ".png"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        extracted = extract_receipt_text(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)
    localized = (
        translate_summary(extracted.get("text", ""), target_language)["text"]
        if extracted.get("text")
        else ""
    )
    return {
        "extraction": extracted,
        "target_language": target_language,
        "localized_text": localized,
    }

@app.post("/audit/voice-note")
async def audit_voice_note(
    file: UploadFile = File(...),
    language_code: str = Form("te-IN"),
) -> dict:
    suffix = Path(file.filename or "note.wav").suffix or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        transcript_data = transcribe_voice_note(tmp_path, language_code)
    finally:
        Path(tmp_path).unlink(missing_ok=True)
    return {
        "language_code": language_code,
        **transcript_data,
    }

import os
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()


def get_client():
    """Create Sarvam client when API key is configured."""
    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:
        return None

    return SarvamAI(api_subscription_key=api_key)


def translate_text(text: str, target_language: str = "te-IN") -> str:
    """Translate text using Mayura."""
    client = get_client()

    if not client:
        return text

    try:
        response = client.text.translate(
            input=text,
            source_language_code="en-IN",
            target_language_code=target_language,
            model="mayura:v1",
        )
        return getattr(response, "translated_text", text)
    except Exception as exc:
        print(f"Translation fallback: {exc}")
        return text


def parse_receipt(file_path: str, language: str = "en-IN"):
    """Submit receipt to Sarvam Document AI."""
    client = get_client()

    if not client:
        return {"status": "fallback", "message": "API key unavailable"}

    path = Path(file_path)

    if not path.is_file():
        return {"status": "error", "message": "Receipt file not found"}

    try:
        with path.open("rb") as file:
            job = client.doc_ai.parse(
                file=[(path.name, file, "application/octet-stream")],
                language=language,
                output_format="json",
            )

        return {
            "status": "submitted",
            "job_id": job.job_id,
            "job_status": job.status,
        }
    except Exception as exc:
        return {"status": "fallback", "message": str(exc)}


def get_receipt_result(job_id: str):
    """Check Document AI job and retrieve result."""
    client = get_client()

    if not client:
        return {"status": "fallback", "message": "API key unavailable"}

    try:
        status = client.doc_ai.get_status(job_id=job_id)

        if status.status in {
            "completed",
            "partially_completed",
            "failed",
            "rejected",
        }:
            result = client.doc_ai.get_results(job_id=job_id)
            return {
                "status": status.status,
                "result": result,
            }

        return {"status": status.status, "result": None}

    except Exception as exc:
        return {"status": "fallback", "message": str(exc)}


def transcribe_voice(file_path: str, language: str = "te-IN"):
    """Convert voice note into text using Saaras."""
    client = get_client()

    if not client:
        return {"status": "fallback", "message": "API key unavailable"}

    path = Path(file_path)

    if not path.is_file():
        return {"status": "error", "message": "Audio file not found"}

    try:
        with path.open("rb") as audio:
            response = client.speech_to_text.transcribe(
                file=audio,
                model="saaras:v4",
                language_code=language,
            )

        return {
            "status": "success",
            "transcript": getattr(response, "transcript", ""),
        }

    except Exception as exc:
        return {"status": "fallback", "message": str(exc)}


def text_to_speech(text: str, language: str = "te-IN"):
    """Convert text into speech using Bulbul."""
    client = get_client()

    if not client:
        return {"status": "fallback", "message": "API key unavailable"}

    try:
        response = client.text_to_speech.convert(
            text=text,
            target_language_code=language,
            model="bulbul:v4-flash",
        )

        return {
            "status": "success",
            "response": response,
        }

    except Exception as exc:
        return {"status": "fallback", "message": str(exc)}

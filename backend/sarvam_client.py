import os
from pathlib import Path
from typing import Any
from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

load_dotenv()

SUPPORTED_LANGUAGES: dict[str, str] = {
    "te-IN": "Telugu",
    "hi-IN": "Hindi",
    "ta-IN": "Tamil",
    "kn-IN": "Kannada",
    "ml-IN": "Malayalam",
    "bn-IN": "Bengali",
    "mr-IN": "Marathi",
}

MOCK_SUMMARIES: dict[str, str] = {
    "te-IN": "నిర్ణయం: {verdict}. మొత్తం బిల్లు: ₹{total}. ఆదా చేయగల మొత్తం: ₹{savings}.",
    "hi-IN": "निर्णय: {verdict}. कुल बिल: ₹{total}. संभावित बचत: ₹{savings}.",
    "ta-IN": "முடிவு: {verdict}. மொத்தத் தொகை: ₹{total}. சேமிப்பு: ₹{savings}.",
    "kn-IN": "ನಿರ್ಣಯ: {verdict}. ಒಟ್ಟು ಬಿಲ್: ₹{total}. ಉಳಿತಾಯ: ₹{savings}.",
    "ml-IN": "തീർപ്പ്: {verdict}. ആകെ തുക: ₹{total}. ലാഭിക്കാവുന്നത്: ₹{savings}.",
    "bn-IN": "সিদ্ধান্ত: {verdict}. মোট বিল: ₹{total}. সম্ভাব্য সাশ্রয়: ₹{savings}.",
    "mr-IN": "निर्णय: {verdict}. एकूण बिल: ₹{total}. संभाव्य बचत: ₹{savings}.",
}

def _is_mock_mode() -> bool:
    return os.getenv("SARVAM_MOCK", "0").strip() == "1"

def _get_client() -> SarvamAI | None:
    if _is_mock_mode():
        return None
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        return None
    return SarvamAI(api_subscription_key=api_key, timeout=30.0)

def _mock_translate(text: str, lang: str, verdict: str = "FLAG", total: float = 0.0, savings: float = 0.0) -> str:
    template = MOCK_SUMMARIES.get(lang, text)
    if "{" in template:
        return template.format(verdict=verdict, total=total, savings=savings)
    return text

def translate_summary(
    text: str,
    target_language: str = "te-IN",
    verdict: str = "FLAG",
    total: float = 0.0,
    savings: float = 0.0,
) -> dict[str, Any]:
    lang = target_language if target_language in SUPPORTED_LANGUAGES else "te-IN"
    client = _get_client()
    if client is None:
        return {
            "text": _mock_translate(text, lang, verdict, total, savings),
            "mode": "mock" if _is_mock_mode() else "fallback_no_key",
        }
    try:
        res = client.text.translate(
            input=text,
            source_language_code="en-IN",
            target_language_code=lang,
        )
        return {"text": getattr(res, "translated_text", text), "mode": "live"}
    except ApiError as exc:
        return {
            "text": _mock_translate(text, lang, verdict, total, savings),
            "mode": f"fallback_{exc.status_code}",
        }

def extract_receipt_text(file_path: str) -> dict[str, Any]:
    path = Path(file_path)
    client = _get_client()
    if client is None:
        return {
            "status": "mock",
            "text": "Rice 5kg x1 Rs.320 | Rice 5kg x1 Rs.320 | Milk 1L x2 Rs.62",
            "reason": "mock_mode" if _is_mock_mode() else "missing_api_key",
        }
    doc_ai = getattr(client, "document_intelligence", None) or getattr(client, "document_ai", None)
    if doc_ai is None:
        return {"status": "fallback", "text": "", "reason": "sdk_method_pending_verification"}
    try:
        if hasattr(doc_ai, "extract"):
            res = doc_ai.extract(file_path=str(path))
            return {"status": "ok", "text": getattr(res, "text", str(res))}
        return {"status": "fallback", "text": "", "reason": "unsupported_method"}
    except ApiError as exc:
        return {
            "status": "mock_fallback",
            "text": "Rice 5kg x1 Rs.320 | Rice 5kg x1 Rs.320 | Milk 1L x2 Rs.62",
            "reason": f"api_error_{exc.status_code}",
        }

def transcribe_voice_note(audio_path: str, language_code: str = "te-IN") -> dict[str, Any]:
    path = Path(audio_path)
    client = _get_client()
    if client is None:
        return {
            "status": "mock",
            "transcript": "Bought Rice 5kg twice at 320 and Milk 1L two packets at 62",
            "reason": "mock_mode" if _is_mock_mode() else "missing_api_key",
        }
    stt = getattr(client, "speech_to_text", None)
    if stt is None or not hasattr(stt, "transcribe"):
        return {"status": "fallback", "transcript": "", "reason": "stt_unavailable"}
    try:
        with path.open("rb") as audio_file:
            res = stt.transcribe(file=audio_file, language_code=language_code)
        return {"status": "ok", "transcript": getattr(res, "transcript", "")}
    except ApiError as exc:
        return {
            "status": "mock_fallback",
            "transcript": "Bought Rice 5kg twice at 320 and Milk 1L two packets at 62",
            "reason": f"api_error_{exc.status_code}",
        }

def synthesize_verdict_audio(text: str, target_language: str = "te-IN") -> dict[str, Any]:
    lang = target_language if target_language in SUPPORTED_LANGUAGES else "te-IN"
    client = _get_client()
    if client is None:
        return {"status": "mock", "audio_base64": None, "reason": "mock_mode"}
    tts = getattr(client, "text_to_speech", None)
    if tts is None or not hasattr(tts, "convert"):
        return {"status": "fallback", "audio_base64": None, "reason": "tts_unavailable"}
    try:
        res = tts.convert(text=text, target_language_code=lang)
        audios = getattr(res, "audios", None) or []
        return {"status": "ok", "audio_base64": audios[0] if audios else None}
    except ApiError as exc:
        return {"status": "fallback", "audio_base64": None, "reason": f"api_error_{exc.status_code}"}
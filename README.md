# RupeeLedger Vernacular

**Team:** AUVEXIS BUILDS  
**Hackathon:** Sarvam Year-End Hackathon  
**Track:** Resolution: Save More Money  
**Repository:** `Nagendrababu04/rupeeledger-vernacular`

## What It Does
RupeeLedger Vernacular is a vernacular expense and bill-auditing tool built for Telugu-speaking households and small shops to catch money leakage, reconcile receipts and voice notes, and run deterministic ledger calculations locally.

## Sarvam Products Integrated
- **Document AI** (`backend/sarvam_client.py`)
- **Saaras STT** (`backend/sarvam_client.py`)
- **Bulbul TTS** (`backend/sarvam_client.py`)
- **Translate** (`backend/sarvam_client.py`)

## Project Structure
- `backend/app.py` — FastAPI routes and request handling
- `backend/ledger_engine.py` — Deterministic ledger math and leakage detection
- `backend/sarvam_client.py` — Sarvam API client wrappers and fallback hooks
- `frontend/index.html` — Telugu (`te-IN`) audit UI and fallback flows

## How to Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/Nagendrababu04/rupeeledger-vernacular.git](https://github.com/Nagendrababu04/rupeeledger-vernacular.git)
   cd rupeeledger-vernacular

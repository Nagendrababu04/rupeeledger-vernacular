import os
from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

load_dotenv()

def main() -> None:
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        raise RuntimeError("Missing SARVAM_API_KEY in environment")
    client = SarvamAI(api_subscription_key=api_key, timeout=30.0)
    try:
        res = client.text.translate(
            input="2x Rice 5kg total 640 rupees",
            source_language_code="en-IN",
            target_language_code="te-IN",
        )
        print(res)
    except ApiError as exc:
        print(f"API error {exc.status_code}: {exc.body}")

if __name__ == "__main__":
    main()
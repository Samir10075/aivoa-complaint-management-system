import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

_client = None


def get_groq_client() -> Groq:
    """Single shared Groq client, created lazily so importing this module
    doesn't fail if GROQ_API_KEY isn't set yet (e.g. during testing)."""
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY is not set. Add it to your .env file — "
                "see .env.example."
            )
        _client = Groq(api_key=api_key)
    return _client


# NOTE: the assignment brief specified gemma2-9b-it and llama-3.3-70b-versatile,
# but Groq has since decommissioned both models. These are Groq's own
# recommended replacements (see https://console.groq.com/docs/deprecations),
# swapped in for the same roles: a fast small model for extraction, and a
# larger model for the reasoning-heavier risk assessment step.
EXTRACTION_MODEL = "openai/gpt-oss-20b"
REASONING_MODEL = "openai/gpt-oss-120b"
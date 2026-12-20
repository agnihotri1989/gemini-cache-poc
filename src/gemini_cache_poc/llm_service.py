import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from src.gemini_cache_poc.models import CacheResult


# .env file se GEMINI_API_KEY load karega
load_dotenv()

MODEL_ID = "gemini-3.5-flash-lite"

# v1beta ensure karta hai ki implicit aur explicit caching dono smoothly chalein
client = genai.Client(http_options={"api_version": "v1beta"})


def ask_with_implicit_cache(handbook: str, question: str, label: str) -> CacheResult:
    """
    Implicit Caching:
    Static handbook ko hamesha TOP par aur dynamic question ko BOTTOM par rakhein.
    Gemini automatically matching prefix ko cache kar leta hai!
    """
    # counter starts
    start = time.perf_counter()
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=[
            handbook,  # <-- STATIC PREFIX (Hamesha pehle!)
            f"Employee Question: {question}\nAnswer concisely in 1-2 lines.",  # <-- DYNAMIC SUFFIX
        ],
    )

    latency = round(time.perf_counter() - start, 2)
    usage = response.usage_metadata

    return CacheResult(
        label=label,
        answer=(response.text or "").strip(),
        latency_sec=latency,
        prompt_tokens=usage.prompt_token_count or 0,
        cached_tokens=usage.cached_content_token_count or 0,
    )




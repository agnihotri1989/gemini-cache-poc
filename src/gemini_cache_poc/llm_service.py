import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from gemini_cache_poc.models import CacheResult


# .env file se GEMINI_API_KEY load karega
load_dotenv()

MODEL_ID = "gemini-3.5-flash-lite"

# v1beta ensure karta hai ki implicit aur explicit caching dono smoothly chalein
client = genai.Client(http_options={"api_version": "v1beta"})


def create_explicit_cache(handbook: str, ttl: str = "300s") -> str:
    """Static handbook ko Gemini server par fixed TTL ke liye explicitly lock karta hai."""
    cache = client.caches.create(
        model=MODEL_ID,
        config=types.CreateCachedContentConfig(
            system_instruction="Tum ek helpful Indian HR assistant ho. Sirf handbook se 1-2 line mein jawab do.",
            contents=[handbook],
            ttl=ttl,  # 300s = 5 minutes ke baad auto-expire
        ),
    )
    return cache.name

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

def ask_with_explicit_cache(cache_name: str, question: str, label: str) -> CacheResult:
    """Har naye sawal par poori handbook nahi bhejni—sirf cache_name pass karna hai!"""
    start = time.perf_counter()

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=f"Employee Question: {question}",
        config=types.GenerateContentConfig(cached_content=cache_name),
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


def delete_explicit_cache(cache_name: str) -> None:
    """Kaam khatam hone par cache delete karna zaroori hai taaki storage cost na lage."""
    client.caches.delete(name=cache_name)



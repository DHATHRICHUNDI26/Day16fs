
import os
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from tenacity import (
    retry,
    stop_after_attempt,
    wait_fixed,
    retry_if_exception,
)

from backend.schemas import TicketInput, TriageSuggestion
from backend.pii_masking import mask_pii


load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")


def create_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from .env")

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=10000),
    )


def is_retryable_error(exc):
    if isinstance(exc, errors.APIError):
        code = getattr(exc, "code", 0)
        return code == 429 or (code is not None and code >= 500)

    return isinstance(exc, (httpx.TimeoutException, TimeoutError))


@retry(
    stop=stop_after_attempt(2),
    wait=wait_fixed(1),
    retry=retry_if_exception(is_retryable_error),
    reraise=True,
)
def generate_with_retry(prompt):
    client = create_client()

    return client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TriageSuggestion,
            temperature=0.2,
        ),
    )


def load_prompt():
    prompt_path = (
        Path(__file__).resolve().parent.parent
        / "prompts"
        / "triage_prompt_v1.txt"
    )
    return prompt_path.read_text(encoding="utf-8")


def prepare_prompt(ticket: TicketInput):
    prompt = load_prompt()
    safe_subject = mask_pii(ticket.subject)
    safe_description = mask_pii(ticket.description)

    return prompt.replace(
        "{subject}", safe_subject
    ).replace(
        "{description}", safe_description
    )


def parse_response(response):
    if response.parsed is not None:
        return TriageSuggestion.model_validate(response.parsed)

    return TriageSuggestion.model_validate_json(response.text)


def collect_metrics(response, latency):
    usage = response.usage_metadata

    return {
        "model": MODEL,
        "latency_seconds": round(latency, 3),
        "input_tokens": usage.prompt_token_count if usage else None,
        "output_tokens": usage.candidates_token_count if usage else None,
        "total_tokens": usage.total_token_count if usage else None,
    }


def generate_triage(ticket: TicketInput):
    prompt = prepare_prompt(ticket)

    start_time = time.perf_counter()
    response = generate_with_retry(prompt)
    latency = time.perf_counter() - start_time

    suggestion = parse_response(response)
    metrics = collect_metrics(response, latency)

    return suggestion, metrics

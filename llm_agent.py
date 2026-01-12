import requests
import json
import re

from openapi_utils import get_allowed_query_params

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"

# Load allowed parameters directly from the OpenAPI spec
ALLOWED_PARAMS = get_allowed_query_params("/v2/query/metadata/")

SYSTEM_PROMPT = f"""
You are an AI agent that prepares query parameters for the
NASA OSDR Biological Data API.

You may ONLY use the following query parameters:
{sorted(ALLOWED_PARAMS)}

Rules:
- Return ONLY valid JSON
- No markdown, no explanations
- organism_regex MUST be wrapped in forward slashes (e.g. /Saccharomyces/)
- include_spaceflight must be true or false
- Do not invent parameters

Return JSON with keys:
- organism_regex
- exclude_strain
- include_spaceflight
"""


def _extract_json(text: str) -> dict:
    if not text or not text.strip():
        raise ValueError("LLM returned empty response")

    text = re.sub(r"```json|```", "", text, flags=re.IGNORECASE).strip()
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError(f"No JSON found in LLM output:\n{text}")

    return json.loads(match.group(0))


def nl_to_query(user_prompt: str) -> dict:
    payload = {
        "model": MODEL,
        "prompt": SYSTEM_PROMPT + "\n\nUser request:\n" + user_prompt,
        "stream": False,
    }

    response = requests.post(
        OLLAMA_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=60,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Ollama error {response.status_code}: {response.text}"
        )

    raw_text = response.json().get("response", "").strip()
    parsed = _extract_json(raw_text)

    # ----------------------------
    # Spec-driven validation
    # ----------------------------
    expected_keys = {
        "organism_regex",
        "exclude_strain",
        "include_spaceflight",
    }

    unknown_keys = set(parsed) - expected_keys
    if unknown_keys:
        raise ValueError(
            f"LLM returned keys not allowed by spec: {unknown_keys}"
        )

    return parsed

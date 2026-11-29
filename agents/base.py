import json
import math
import re
from pathlib import Path

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def load_prompt(name: str) -> str:
    path = PROMPTS_DIR / f"{name}.md"
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Model JSON contains a duplicate object key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("Model JSON contains a non-finite number")


def _finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Model JSON contains a non-finite number")
    return number


def extract_json(raw: str):
    """Parse the complete response, optionally inside one complete JSON fence.

    Partial findings, surrounding prose and a second JSON value are errors:
    salvaging a prefix cannot establish a completed assessment.
    """
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Model response must be non-empty JSON text")
    raw = raw.strip()
    match = re.fullmatch(r"```(?:json)?\s*\n?(.*?)```", raw, re.DOTALL)
    if match:
        raw = match.group(1).strip()
    return json.loads(raw, object_pairs_hook=_unique_object, parse_constant=_reject_constant,
                      parse_float=_finite_float)


def extract_json_list(raw: str) -> list:
    """Like extract_json, but always returns a list of records.
    A bare object is wrapped; an object holding a "findings" list is unwrapped."""
    data = extract_json(raw)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        if isinstance(data.get("findings"), list):
            return data["findings"]
        return [data]
    raise ValueError(f"Expected a JSON array or object, got {type(data).__name__}")

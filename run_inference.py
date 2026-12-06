#!/usr/bin/env python3
"""
run_inference.py — LLM inference pipeline for Assignment 1 (scientific conflict detection).

For every ``pair_*`` folder next to this script, the pipeline:
  1. Discovers the two prompt files (``*_1.md`` / ``*_2.md``) and the gold-label file (``*_gl.json``).
  2. Sends each prompt to an OpenAI-compatible chat-completions endpoint at temperature 0.0.
  3. Robustly parses the model's JSON answer (handles code fences and chatty preambles).
  4. Writes ``pair_XX/predictions.json`` containing both parsed predictions and the raw responses.

Configuration (environment variables; a local ``.env`` file is loaded if python-dotenv is installed):
  API_KEY   API key. Fallbacks: OPENAI_API_KEY, GEMMA_API_KEY, ACADEMIC_CLOUD_API_KEY.
  BASE_URL  OpenAI-compatible base URL (optional; defaults to api.openai.com).
  MODEL     Model identifier.

Usage:
  python run_inference.py                      # all pairs
  python run_inference.py --pairs pair_02      # a subset
  python run_inference.py --root /path/to/Assignment1
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from openai import APIConnectionError, APIStatusError, OpenAI
from pydantic import BaseModel, ValidationError

LOG = logging.getLogger("run_inference")

TEMPERATURE = 0.0
MAX_RETRIES = 3
RETRY_BACKOFF_S = 5.0
OUTPUT_FILENAME = "predictions.json"

VALID_CONFLICT_TYPES = {
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
}


class Prediction(BaseModel):
    """Expected schema of a model answer (used for validation only; extra keys are tolerated)."""

    conflicting_claim: str
    conflict_type: str
    explanation: str


# --------------------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------------------
def _first_env(*names: str) -> Optional[str]:
    for name in names:
        value = os.environ.get(name)
        if value:
            return value.strip()
    return None


def load_config(root: Path) -> Dict[str, Optional[str]]:
    """Read API configuration from the environment (optionally seeded from ``root/.env``)."""
    try:
        from dotenv import load_dotenv  # optional dependency

        load_dotenv(root / ".env", override=False)
    except ImportError:
        pass

    cfg = {
        "api_key": _first_env("API_KEY", "OPENAI_API_KEY", "GEMMA_API_KEY", "ACADEMIC_CLOUD_API_KEY"),
        "base_url": _first_env("BASE_URL", "OPENAI_BASE_URL"),
        "model": _first_env("MODEL"),
    }
    missing = [k for k in ("api_key", "model") if not cfg[k]]
    if missing:
        sys.exit(f"ERROR: missing required configuration: {', '.join(missing)}. "
                 "Set API_KEY and MODEL (and BASE_URL for non-OpenAI endpoints).")
    return cfg


# --------------------------------------------------------------------------------------
# Discovery
# --------------------------------------------------------------------------------------
def _pair_number(path: Path) -> int:
    match = re.search(r"(\d+)$", path.name)
    return int(match.group(1)) if match else sys.maxsize


def discover_pairs(root: Path) -> List[Path]:
    """Return all ``pair_*`` directories sorted numerically (pair_2 < pair_10)."""
    return sorted((p for p in root.glob("pair_*") if p.is_dir()), key=lambda p: (_pair_number(p), p.name))


def _find_one(folder: Path, patterns: List[str], label: str) -> Path:
    for pattern in patterns:
        hits = sorted(p for p in folder.glob(pattern) if p.is_file())
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            raise RuntimeError(f"{folder.name}: ambiguous {label}: {[h.name for h in hits]}")
    raise FileNotFoundError(f"{folder.name}: no {label} found (tried {patterns})")


def discover_files(folder: Path) -> Dict[str, Path]:
    """Locate prompt 1, prompt 2 and the gold-label file inside a pair folder."""
    return {
        "prompt_1": _find_one(folder, ["prompt*_1.md", "*_1.md", "*1.md"], "prompt 1 file"),
        "prompt_2": _find_one(folder, ["prompt*_2.md", "*_2.md", "*2.md"], "prompt 2 file"),
        "gold": _find_one(folder, ["*_gl.json"], "gold-label file"),
    }


# --------------------------------------------------------------------------------------
# Inference
# --------------------------------------------------------------------------------------
def call_model(client: OpenAI, model: str, prompt_text: str) -> str:
    """Send a single-turn prompt and return the text response, retrying transient failures."""
    last_exc: Optional[Exception] = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                temperature=TEMPERATURE,
                messages=[{"role": "user", "content": prompt_text}],
            )
            content = response.choices[0].message.content
            return content or ""
        except (APIStatusError, APIConnectionError) as exc:
            last_exc = exc
            status = getattr(exc, "status_code", None)
            # 4xx (bad model name, auth, bad request) will never succeed on retry — fail fast.
            # Only rate limits (429), server errors (5xx) and connection/timeouts are retried.
            if status is not None and status < 500 and status != 429:
                raise RuntimeError(f"HTTP {status}: {exc}") from exc
            LOG.warning("  attempt %d/%d failed: %s", attempt, MAX_RETRIES, exc)
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BACKOFF_S * attempt)
    raise RuntimeError(f"model call failed after {MAX_RETRIES} attempts: {last_exc}")


# --------------------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------------------
_FENCE_RE = re.compile(r"^\s*```[a-zA-Z0-9_-]*\s*\n?|\n?\s*```\s*$")
_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def _strip_fences(text: str) -> str:
    text = _THINK_RE.sub("", text).strip()
    # If a fenced block exists anywhere, prefer its contents.
    block = re.search(r"```(?:json)?\s*\n?(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if block:
        return block.group(1).strip()
    return _FENCE_RE.sub("", text).strip()


def _outermost_object(text: str) -> Optional[str]:
    """Return the first balanced ``{...}`` span, respecting JSON strings and escapes."""
    start = text.find("{")
    while start != -1:
        depth, in_str, escape = 0, False, False
        for i in range(start, len(text)):
            ch = text[i]
            if in_str:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_str = False
            elif ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        start = text.find("{", start + 1)
    # Fallback: greedy regex for unbalanced output.
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return match.group(0) if match else None


def parse_response(text: str) -> Dict[str, Any]:
    """Parse a model response into a dict. Never raises; failures are recorded in the result."""
    cleaned = _strip_fences(text)
    candidates = [cleaned]
    obj_span = _outermost_object(cleaned)
    if obj_span and obj_span != cleaned:
        candidates.append(obj_span)

    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict):
            continue
        try:
            Prediction(**data)
        except ValidationError as exc:
            missing = [".".join(map(str, e["loc"])) for e in exc.errors()]
            data["warning"] = f"schema mismatch: {missing}"
        ctype = data.get("conflict_type")
        if isinstance(ctype, str):
            data["conflict_type"] = ctype.strip()
            if data["conflict_type"] not in VALID_CONFLICT_TYPES:
                data["warning"] = (data.get("warning", "") + f" unknown conflict_type: {ctype!r}").strip()
        return data

    return {"error": "JSONDecodeError", "raw_output": text}


# --------------------------------------------------------------------------------------
# Pipeline
# --------------------------------------------------------------------------------------
def process_pair(client: OpenAI, model: str, folder: Path) -> Dict[str, Any]:
    files = discover_files(folder)
    LOG.info("%s: %s, %s (gold: %s)", folder.name, files["prompt_1"].name,
             files["prompt_2"].name, files["gold"].name)

    result: Dict[str, Any] = {
        "pair_id": folder.name,
        "model": model,
        "evaluated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "temperature": TEMPERATURE,
        "prompt_files": {"prompt_1": files["prompt_1"].name, "prompt_2": files["prompt_2"].name},
    }
    raw: Dict[str, Optional[str]] = {}

    for key in ("prompt_1", "prompt_2"):
        prompt_text = files[key].read_text(encoding="utf-8")
        LOG.info("  %s: sending %d chars ...", key, len(prompt_text))
        try:
            text = call_model(client, model, prompt_text)
            raw[key] = text
            result[key] = parse_response(text)
            status = result[key].get("error") or result[key].get("conflict_type")
            LOG.info("  %s: %s", key, status)
        except Exception as exc:
            raw[key] = None
            result[key] = {"error": type(exc).__name__, "message": str(exc)}
            LOG.error("  %s: %s", key, exc)

    result["raw_responses"] = raw
    return result


def write_json(path: Path, data: Dict[str, Any]) -> None:
    """Atomic write so an interrupted run never leaves a half-written predictions file."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent,
                        help="directory containing the pair_* folders (default: script directory)")
    parser.add_argument("--pairs", nargs="*", help="only run these pair folders, e.g. pair_01 pair_03")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)-7s %(message)s", datefmt="%H:%M:%S")
    # Keep HTTP client chatter out of the log unless -v.
    for noisy in ("httpx", "openai"):
        logging.getLogger(noisy).setLevel(logging.DEBUG if args.verbose else logging.WARNING)

    root = args.root.resolve()
    cfg = load_config(root)
    client = OpenAI(api_key=cfg["api_key"], base_url=cfg["base_url"] or None)
    LOG.info("model=%s base_url=%s", cfg["model"], cfg["base_url"] or "(default)")

    pairs = discover_pairs(root)
    if args.pairs:
        wanted = set(args.pairs)
        pairs = [p for p in pairs if p.name in wanted]
    if not pairs:
        LOG.error("no pair_* folders found under %s", root)
        return 1

    failures = 0
    for folder in pairs:
        try:
            result = process_pair(client, cfg["model"], folder)
        except Exception as exc:  # discovery problems etc. — skip this pair, keep going
            LOG.error("%s: skipped: %s", folder.name, exc)
            failures += 1
            continue
        out = folder / OUTPUT_FILENAME
        write_json(out, result)
        LOG.info("%s: wrote %s", folder.name, out.relative_to(root))
        if any("error" in result.get(k, {}) for k in ("prompt_1", "prompt_2")):
            failures += 1

    LOG.info("done: %d pair(s), %d with errors", len(pairs), failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

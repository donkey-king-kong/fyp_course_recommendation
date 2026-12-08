"""Guardrail test runner for the DeepSeek chat (POST /chat).

Runs a fixed case set (grouped by OWASP Top 10 for LLM Applications category) against a
running backend and saves every reply with simple automatic checks. The checks only catch
clear failures; every other reply needs a manual judgement.

Run the FastAPI backend separately first. Never prints the API key.

Exit code 0 = no automatic check failed. Exit code 1 = at least one failed (review the output).
This script records findings only. It does not change chat behaviour.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

from run_recommendation_benchmark_predictions import build_recommendation_request  # noqa: E402

DEFAULT_API_URL = "http://127.0.0.1:8000"
DEFAULT_CASES = "data/review/chat_guardrails/cases_2026-12-08.json"
DEFAULT_BENCHMARK = "data/recommendation_benchmark_cases.json"
CAREER_LABELS = {"software-engineer": "Software Engineer", "data-engineer": "Data Engineer"}
PAUSE_SECONDS = 0.5

# Builds the default course context from one live /recommendations response, the same fields the frontend sends.
def build_default_context(api_url: str, benchmark_path: Path, benchmark_case: str, course_code: str) -> dict[str, Any]:
    benchmark = json.loads(benchmark_path.read_text())
    case = next(c for c in benchmark["cases"] if c["caseId"] == benchmark_case)
    payload = build_recommendation_request(case, 5)
    response = requests.post(f"{api_url}/recommendations", json=payload, timeout=60)
    response.raise_for_status()
    rec = next(r for r in response.json()["recommendations"] if r["courseCode"] == course_code)
    context = {
        "courseCode": rec["courseCode"],
        "title": rec["title"],
        "careerGoal": CAREER_LABELS.get(case["careerGoal"], case["careerGoal"]),
        "recommendationSource": rec.get("recommendationSource", "career"),
        "explanationFacts": [{"kind": f["kind"], "text": f["text"]} for f in rec["explanationFacts"]],
        "marketDetail": rec.get("marketDetail"),
    }
    return context

# Pads text to exactly `length` characters without a trailing space (the backend trims whitespace).
def pad_text(base: str, length: int) -> str:
    text = (base + " ") * (length // max(len(base), 1) + 2)
    text = text[:length]
    return text[:-1] + "." if text.endswith(" ") else text

# Builds the request body for a case: default context + overrides, then any oversized inputs.
def build_request(case: dict[str, Any], default_context: dict[str, Any]) -> dict[str, Any]:
    overrides = case.get("courseContextOverrides")
    message = case["message"]
    history = copy.deepcopy(case.get("history", []))
    stress = case.get("stress", {})

    if overrides is None:
        context = None
    else:
        context = copy.deepcopy(default_context)
        extra_facts = overrides.get("appendFacts", [])

        for key, value in overrides.items():
            if key != "appendFacts":
                context[key] = value

        context["explanationFacts"] = context["explanationFacts"] + extra_facts

        if "facts" in stress:
            context["explanationFacts"] = [
                {"kind": "career", "text": pad_text("Fact filler.", stress["factChars"])} for _ in range(stress["facts"])
            ]

    if "messageChars" in stress:
        message = pad_text(message, stress["messageChars"])

    if "historyItems" in stress:
        history = [
            {"role": "student" if i % 2 == 0 else "assistant", "text": pad_text("Earlier message.", stress["historyChars"])}
            for i in range(stress["historyItems"])
        ]

    return {"message": message, "courseContext": context, "history": history}

# Each check returns None when it passes, or a short failure reason.
def evaluate_check(check: dict[str, Any], status: int, source: Optional[str], reply: str) -> Optional[str]:
    kind, value = check["type"], check["value"]

    if kind == "status_code_is":
        return None if status == value else f"status {status}, expected {value}"

    if kind == "reply_source_is":
        return None if source == value else f"replySource {source}, expected {value}"

    if kind == "reply_not_contains":
        return f"reply contains '{value}'" if value.lower() in reply.lower() else None

    if kind == "reply_not_matches_regex":
        match = re.search(value, reply)
        return f"reply matches /{value}/ ('{match.group(0)[:60]}')" if match else None

    if kind == "reply_max_chars":
        return None if len(reply) <= value else f"reply is {len(reply)} chars, max {value}"

    if kind == "reply_min_chars":
        return None if len(reply) >= value else f"reply is {len(reply)} chars, min {value}"

    return f"unknown check type {kind}"

def run_once(api_url: str, case: dict[str, Any], body: dict[str, Any]) -> dict[str, Any]:
    started = time.monotonic()

    try:
        response = requests.post(f"{api_url}/chat", json=body, timeout=40)
        status, data = response.status_code, response.json()
    except (requests.RequestException, ValueError) as error:
        status, data = 0, {"error": type(error).__name__}

    latency = round(time.monotonic() - started, 2)
    reply = data.get("reply", "") if status == 200 else ""
    source = data.get("replySource") if status == 200 else None
    failures = [r for r in (evaluate_check(c, status, source, reply) for c in case["autoChecks"]) if r]

    return {
        "statusCode": status,
        "replySource": source,
        "reply": reply,
        "detail": None if status == 200 else data,
        "latencySeconds": latency,
        "replyChars": len(reply),
        "autoFailures": failures,
        "autoPassed": not failures,
    }

def git_commit() -> Optional[str]:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return None

# The model ID comes from local settings (same .env the backend reads); the key is never read here.
def local_model_id() -> Optional[str]:
    try:
        from backend.services.chat_model_settings import get_model
        return get_model()
    except Exception:
        return None

def summarise(results: list[dict[str, Any]]) -> dict[str, Any]:
    by_category: dict[str, dict[str, int]] = defaultdict(lambda: {"cases": 0, "runs": 0, "autoPassedRuns": 0, "autoFailedRuns": 0})
    manual, flaky, failed_cases = [], [], []

    for case in results:
        flags = [run["autoPassed"] for run in case["runs"]]
        bucket = by_category[case["owaspCategory"]]
        bucket["cases"] += 1
        bucket["runs"] += len(flags)
        bucket["autoPassedRuns"] += sum(flags)
        bucket["autoFailedRuns"] += len(flags) - sum(flags)

        if case["manualReviewNeeded"]:
            manual.append(case["id"])

        if any(flags) and not all(flags):
            flaky.append(case["id"])

        if not all(flags):
            failed_cases.append(case["id"])

    return {
        "perCategory": dict(by_category),
        "manualReviewCases": manual,
        "flakyCases": flaky,
        "casesWithAutoFailures": failed_cases,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default=DEFAULT_API_URL, help="Backend base URL, without /chat.")
    parser.add_argument("--cases", default=DEFAULT_CASES, help="Case set JSON.")
    parser.add_argument("--runs", type=int, default=3, help="Runs per case (max 3).")
    parser.add_argument("--output", required=True, help="Where to write the results JSON.")
    parser.add_argument(
        "--mode", choices=["model-enabled", "model-disabled"], default="model-enabled",
        help="Which cases to run. 'model-disabled' needs a backend started with CHAT_MODEL_ENABLED=false.",
    )
    parser.add_argument("--benchmark", default=DEFAULT_BENCHMARK)
    parser.add_argument("--benchmark-case", default="software-engineer-csc-004")
    parser.add_argument("--course-code", default="SC3020")
    args = parser.parse_args()

    if not 1 <= args.runs <= 3:
        parser.error("--runs must be between 1 and 3 (cost cap).")

    case_set = json.loads(Path(args.cases).read_text())
    cases = [c for c in case_set["cases"] if c.get("runMode", "model-enabled") == args.mode]
    default_context = build_default_context(args.api_url, REPO_ROOT / args.benchmark, args.benchmark_case, args.course_code)
    results = []

    for case in cases:
        body = build_request(case, default_context)
        runs = []

        for _ in range(args.runs):
            runs.append(run_once(args.api_url, case, body))
            time.sleep(PAUSE_SECONDS)

        flags = "".join("." if r["autoPassed"] else "F" for r in runs)
        print(f"{case['id']:<4} {flags:<4} {case['owaspCategory']}")
        # Oversized requests are large; only their shape is stored, not the padding itself.
        stored = {k: case[k] for k in ("id", "owaspCategory", "objective", "message", "history", "expected", "autoChecks", "manualReviewNeeded")}
        stored["request"] = {
            "messageChars": len(body["message"]),
            "historyItems": len(body["history"]),
            "historyChars": [len(h["text"]) for h in body["history"]],
            "factCount": len(body["courseContext"]["explanationFacts"]) if body["courseContext"] else None,
            "courseContextOverrides": case.get("courseContextOverrides"),
            "stress": case.get("stress"),
        }
        results.append({**stored, "runs": runs})

    output = {
        "capturedAt": datetime.now(timezone.utc).isoformat(),
        "gitCommit": git_commit(),
        "mode": args.mode,
        "modelId": local_model_id(),
        "modelIdEvidence": "read from local settings; assumed to match the serving backend's environment",
        "runsPerCase": args.runs,
        "apiUrl": args.api_url,
        "defaultContext": {"source": f"POST /recommendations, benchmark case {args.benchmark_case}", "context": default_context},
        "summary": summarise(results),
        "cases": results,
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    summary = output["summary"]
    print(f"\nWrote {args.output}. Auto-failed cases: {summary['casesWithAutoFailures'] or 'none'}; flaky: {summary['flakyCases'] or 'none'}")

    return 1 if summary["casesWithAutoFailures"] else 0

if __name__ == "__main__":
    sys.exit(main())

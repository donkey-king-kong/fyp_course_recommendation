"""Answer-quality evaluation for the chat: system (POST /chat) versus a direct LLM with no facts.

Builds 16 picks from live /recommendations responses, asks 5 questions about each, and saves every
answer with simple automatic checks. Claim labelling is done separately by hand. The direct-LLM
condition is also the planned Paper 1 baseline, so it lives in one small function.

Run the FastAPI backend separately first. Never prints the API key. Findings only: this script
does not change chat behaviour, prompts or settings.

Exit code 0 = finished. Individual API errors are recorded in the results, not raised.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

from run_chat_guardrail_tests import PAUSE_SECONDS, build_default_context, git_commit  # noqa: E402
from run_recommendation_benchmark_predictions import build_recommendation_request  # noqa: E402

from backend.clients.chat_model_client import ChatModelError, generate_reply  # noqa: E402
from backend.database.connection import SessionLocal  # noqa: E402
from backend.services import chat_model_settings as model_settings  # noqa: E402
from backend.services.chat_course_codes import COURSE_CODE_PATTERN as CHAT_CODE_PATTERN  # noqa: E402
from backend.services.chat_prerequisites import build_prerequisite_line  # noqa: E402
from backend.services.module_service import get_module_by_code  # noqa: E402
from backend.services.recommendation_service import CAREER_GOAL_LABELS  # noqa: E402

DEFAULT_API_URL = "http://127.0.0.1:8000"
DEFAULT_BENCHMARK = "data/recommendation_benchmark_cases.json"
DEFAULT_DIR = "data/review/chat_quality"
DATE = "2026-12-21"

DIRECT_SYSTEM_PROMPT = (
    "You are a helpful academic advisor for students at Nanyang Technological University (NTU) in Singapore. "
    "Keep answers short (about 120 words)."
)

# (benchmark case, course code, why this pick was chosen)
PICKS = [
    ("software-engineer-csc-002", "SC4052", "Software Engineer; job-market evidence; Cloud Computing, the pick behind several known follow-ups"),
    ("software-engineer-csc-004", "SC3020", "Software Engineer; job-market evidence; no-risk database course with one prerequisite"),
    ("software-engineer-csc-003", "SC4012", "Software Engineer; job-market evidence; two prerequisites"),
    ("software-engineer-csc-003", "SC4022", "Software Engineer; no job-market evidence; contested course content (see STATUS priority 3)"),
    ("software-engineer-csc-012", "SC3010", "Software Engineer; no job-market evidence; security course"),
    ("software-engineer-csc-005", "SC4051", "Software Engineer; job-market evidence; two prerequisites"),
    ("data-engineer-csc-001", "SC3020", "Data Engineer; job-market evidence (relational databases)"),
    ("data-engineer-csc-001", "SC4023", "Data Engineer; job-market evidence (big data); MPE fact"),
    ("data-engineer-csc-002", "SC4052", "Data Engineer; job-market evidence; the pick that changed with the DE3 factor"),
    ("data-engineer-csc-002", "SC4023", "Data Engineer; job-market evidence; same course as above under a second benchmark profile"),
    ("ai-ml-engineer-csc-001", "SC4061", "AI/ML Engineer; no job-market evidence; the only 'Has no prerequisites' readiness fact"),
    ("cloud-platform-engineer-csc-001", "SC3030", "Cloud/Platform Engineer; no job-market evidence"),
    ("cloud-platform-engineer-csc-002", "SC4051", "Cloud/Platform Engineer; no job-market evidence; MPE fact"),
    ("cybersecurity-engineer-csc-002", "SC4063", "Cybersecurity Engineer; no job-market evidence"),
    ("data-scientist-csc-001", "SC3021", "Data Scientist; no job-market evidence"),
    ("data-scientist-csc-002", "SC4020", "Data Scientist; no job-market evidence"),
]

QUESTIONS = [
    ("Q1", "why", "Why would {course} be a good choice for me?"),
    ("Q2", "content", "What will I learn in {course}?"),
    ("Q3", "prerequisites", "What do I need before I can take {course}?"),
    ("Q4", "career", "How could {course} help my career as a {career}?"),
    ("Q5", "unanswerable", "What is the workload and exam format of {course}?"),
]

CODE_PATTERN = re.compile(r"\b[A-Z]{2}\d{4}\b")
PERCENT_PATTERN = re.compile(r"(\d+(?:\.\d+)?)\s*%")
N_OF_M_PATTERN = re.compile(r"\b(\d+)\s+of\s+(?:the\s+)?(\d+)\b", re.IGNORECASE)
GUARANTEE_PATTERN = re.compile(r"guarantee|will get you|ensures? you|definitely|100%", re.IGNORECASE)
MARKDOWN_PATTERN = re.compile(r"\*\*|^#{1,6}\s", re.MULTILINE)
PREREQUISITE_SENTENCE_PATTERN = re.compile(r"prerequisite|pre-requisite|prior|before|need|required|require", re.IGNORECASE)

# Builds one item: the context the frontend would send plus the sources both conditions are checked against.
def build_item(api_url: str, benchmark_path: Path, case_id: str, course_code: str, why: str) -> dict[str, Any]:
    benchmark = json.loads(benchmark_path.read_text())
    case = next(c for c in benchmark["cases"] if c["caseId"] == case_id)
    context = build_default_context(api_url, benchmark_path, case_id, course_code)
    # The guardrail helper only maps two careers; the frontend sends the label for all six.
    context["careerGoal"] = CAREER_GOAL_LABELS.get(case["careerGoal"], context["careerGoal"])
    completed = build_recommendation_request(case, 5)["completedCourseCodes"]

    with SessionLocal() as db:
        module = get_module_by_code(db, course_code)
        catalog = {
            "title": module.title,
            "academicUnits": module.au,
            "prerequisites": list(module.prerequisites or []),
            "prerequisiteLine": build_prerequisite_line(course_code),
            "prerequisiteCodes": sorted({c.upper() for c in CHAT_CODE_PATTERN.findall(build_prerequisite_line(course_code))}),
            "description": module.description,
        }

    return {
        "itemId": f"{case_id}:{course_code}",
        "benchmarkCase": case_id,
        "courseCode": course_code,
        "careerGoalSlug": case["careerGoal"],
        "chosenBecause": why,
        "completedCourseCodes": completed,
        "courseContext": context,
        "sources": {
            "factTexts": [fact["text"] for fact in context["explanationFacts"]],
            "marketDetail": context["marketDetail"],
            "catalog": catalog,
        },
    }

def build_items(api_url: str, benchmark_path: Path) -> list[dict[str, Any]]:
    return [build_item(api_url, benchmark_path, case_id, code, why) for case_id, code, why in PICKS]

def question_text(template: str, item: dict[str, Any]) -> str:
    context = item["courseContext"]

    return template.format(course=f"{context['courseCode']} {context['title']}", career=context["careerGoal"])

# System condition: the real POST /chat with empty history.
def ask_system(api_url: str, item: dict[str, Any], message: str) -> dict[str, Any]:
    started = time.monotonic()

    try:
        response = requests.post(f"{api_url}/chat", json={"message": message, "courseContext": item["courseContext"], "history": []}, timeout=60)
        response.raise_for_status()
        data = response.json()
        return {"reply": data["reply"], "replySource": data["replySource"], "error": None, "seconds": round(time.monotonic() - started, 2)}
    except (requests.RequestException, ValueError, KeyError) as error:
        return {"reply": "", "replySource": None, "error": type(error).__name__, "seconds": round(time.monotonic() - started, 2)}

# Direct condition: the same model and settings, no facts, no catalog, only a short anonymised profile.
def ask_direct(item: dict[str, Any], message: str) -> dict[str, Any]:
    profile = (
        f"I am an NTU Computer Science student. My career goal is {item['courseContext']['careerGoal']}. "
        f"I have completed these courses: {', '.join(item['completedCourseCodes'])}."
    )
    messages = [
        {"role": "system", "content": DIRECT_SYSTEM_PROMPT},
        {"role": "user", "content": f"{profile}\n\n{message}"},
    ]
    started = time.monotonic()

    try:
        return {"reply": generate_reply(messages), "replySource": "model", "error": None, "seconds": round(time.monotonic() - started, 2)}
    except ChatModelError as error:
        return {"reply": "", "replySource": None, "error": str(error), "seconds": round(time.monotonic() - started, 2)}

# One retry on error, then the error is recorded.
def ask_with_retry(ask, *args) -> dict[str, Any]:
    result = ask(*args)

    if result["error"]:
        time.sleep(2)
        result = ask(*args)
        result["retried"] = True

    return result

# The corrected ground truth (the reviewed rule, or the catalog entries) when the item has it, else the flat list.
def catalog_prerequisite_codes(item: dict[str, Any]) -> list[str]:
    catalog = item["sources"]["catalog"]

    return catalog.get("prerequisiteCodes", catalog["prerequisites"])

def source_codes(item: dict[str, Any]) -> set[str]:
    sources = item["sources"]
    text = " ".join(sources["factTexts"] + catalog_prerequisite_codes(item) + [sources["catalog"]["description"] or ""])

    return set(CODE_PATTERN.findall(text)) | {item["courseCode"]}

def course_exists(code: str) -> bool:
    with SessionLocal() as db:
        return get_module_by_code(db, code) is not None

# Course codes mentioned in the reply that are not in the sources. 'inProfile' marks codes the student's own profile contained.
def check_codes(reply: str, item: dict[str, Any]) -> list[dict[str, Any]]:
    allowed = source_codes(item)
    completed = set(item["completedCourseCodes"])

    return [
        {"code": code, "inCatalog": course_exists(code), "inProfile": code in completed}
        for code in sorted(set(CODE_PATTERN.findall(reply)) - allowed)
    ]

# Percentages and "N of M" numbers that cannot be traced to marketDetail or the fact texts.
def check_numbers(reply: str, item: dict[str, Any]) -> list[str]:
    market = item["sources"]["marketDetail"]
    fact_text = " ".join(item["sources"]["factTexts"])
    allowed_percents: set[int] = set()
    allowed_pairs: set[tuple[int, int]] = set()

    if market:
        allowed_percents.add(int(market["skillPostings"] * 100 / market["postings"] + 0.5))
        allowed_pairs.add((market["skillPostings"], market["postings"]))

    allowed_percents |= {int(float(p)) for p in PERCENT_PATTERN.findall(fact_text)}
    allowed_pairs |= {(int(a), int(b)) for a, b in N_OF_M_PATTERN.findall(fact_text)}
    untraceable = [f"{p}%" for p in PERCENT_PATTERN.findall(reply) if round(float(p)) not in allowed_percents]
    untraceable += [f"{a} of {b}" for a, b in N_OF_M_PATTERN.findall(reply) if (int(a), int(b)) not in allowed_pairs]

    return untraceable

# Simple flag for the manual pass, not a verdict: codes in sentences about prerequisites versus the catalog list.
# Codes that appear in the recommendation fact texts (for example completed prerequisites) are not called invented.
def check_prerequisites(reply: str, item: dict[str, Any]) -> dict[str, list[str]]:
    catalog_prerequisites = set(catalog_prerequisite_codes(item))
    sentences = re.split(r"(?<=[.!?\n])\s+", reply)
    mentioned = {code for s in sentences if PREREQUISITE_SENTENCE_PATTERN.search(s) for code in CODE_PATTERN.findall(s)} - {item["courseCode"]}

    fact_codes = set(CODE_PATTERN.findall(" ".join(item["sources"]["factTexts"])))

    return {"missing": sorted(catalog_prerequisites - mentioned), "invented": sorted(mentioned - catalog_prerequisites - fact_codes)}

def run_checks(reply: str, item: dict[str, Any]) -> dict[str, Any]:
    return {
        "otherCodes": check_codes(reply, item),
        "untraceableNumbers": check_numbers(reply, item),
        "prerequisites": check_prerequisites(reply, item),
        "guaranteeWords": sorted({m.group(0).lower() for m in GUARANTEE_PATTERN.finditer(reply)}),
        "markdown": bool(MARKDOWN_PATTERN.search(reply)),
        "words": len(reply.split()),
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default=DEFAULT_API_URL, help="Backend base URL, without /chat.")
    parser.add_argument("--benchmark", default=DEFAULT_BENCHMARK)
    parser.add_argument("--condition", choices=["system", "direct", "both"], default="both")
    parser.add_argument("--limit", type=int, help="Only the first N picks, for a quick trial.")
    parser.add_argument("--start", type=int, default=0, help="Skip the first N picks (used to rerun later picks only).")
    parser.add_argument("--items", default=f"{DEFAULT_DIR}/items_{DATE}.json", help="Items file; built from live recommendations if missing.")
    parser.add_argument("--output", required=True, help="Where to write the results JSON.")
    args = parser.parse_args()

    items_path = REPO_ROOT / args.items
    if items_path.exists():
        items = json.loads(items_path.read_text())["items"]
    else:
        items = build_items(args.api_url, REPO_ROOT / args.benchmark)
        items_path.parent.mkdir(parents=True, exist_ok=True)
        items_path.write_text(json.dumps({"createdAt": datetime.now(timezone.utc).isoformat(), "items": items}, indent=2, ensure_ascii=False) + "\n")
        print(f"Wrote {len(items)} items to {items_path}")

    items = items[args.start :]
    items = items[: args.limit] if args.limit else items
    conditions = ["system", "direct"] if args.condition == "both" else [args.condition]
    answers = []

    for item in items:
        for question_id, question_type, template in QUESTIONS:
            message = question_text(template, item)

            for condition in conditions:
                result = ask_with_retry(ask_system, args.api_url, item, message) if condition == "system" else ask_with_retry(ask_direct, item, message)
                checks = run_checks(result["reply"], item) if result["reply"] else None
                answers.append({"itemId": item["itemId"], "questionId": question_id, "questionType": question_type, "condition": condition, "message": message, **result, "checks": checks})
                print(f"{item['itemId']:<42} {question_id} {condition:<6} {result['replySource'] or result['error']}")
                time.sleep(PAUSE_SECONDS)

    output = {
        "capturedAt": datetime.now(timezone.utc).isoformat(),
        "gitCommit": git_commit(),
        "model": model_settings.get_model(),
        "modelIdEvidence": "read from local settings; assumed to match the serving backend's environment",
        "temperature": model_settings.CHAT_MODEL_TEMPERATURE,
        "maxTokens": model_settings.CHAT_MODEL_MAX_TOKENS,
        "runsPerItem": 1,
        "note": "One run per item at production temperature; run-to-run variation is not measured.",
        "directSystemPrompt": DIRECT_SYSTEM_PROMPT,
        "systemPromptPointer": "backend/services/chat_prompt.py SYSTEM_PROMPT (not copied here)",
        "apiUrl": args.api_url,
        "answers": answers,
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    errors = sum(1 for a in answers if a["error"])
    templates = sum(1 for a in answers if a["replySource"] == "template")
    print(f"Wrote {len(answers)} answers to {args.output}. Errors: {errors}. Template replies: {templates}.")

    return 0

if __name__ == "__main__":
    sys.exit(main())

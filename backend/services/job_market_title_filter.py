from __future__ import annotations

import re
from typing import Any

# Bump when the rules change, so runs filtered with different rules never pool together.
TITLE_FILTER_VERSION = "t1"

# Drafted from the titles in the first Software Engineer and Data Engineer runs
# (see docs/evaluation/Job_Market_Title_Filter_Review_2026-12-10.md).
# A posting is on-topic when its title matches at least one include rule and no exclude rule.
CAREER_TITLE_RULES: dict[str, dict[str, list[str]]] = {
    "software-engineer": {
        "include": [
            r"\bsoftware\b.*\b(engineer|engineers|developer|developers|programmer)\b",
            r"\bdevelopers?\b",
            r"\bprogrammer\b",
            r"\bfull[\s-]?stack\b|\bfullstack\b",
            r"\b(back[\s-]?end|front[\s-]?end)\b.*\bengineer",
            r"\bdevops\b|\bsite reliability\b|\bsre\b",
            r"\bplatform engineer",
            r"\b(mobile|ios|android)\b.*\b(engineer|developer)",
            r"(python|java|\.net|c\+\+|c#|react(\.js)?)\s.*\b(engineer|developer)",
            r"\bforward deployed\b.*\bengineer",
        ],
        "exclude": [
            r"\bdata\s+(engineer|scientist|analyst)",
            r"\bmachine learning\b|\bml engineer",
            r"\b(mechanical|electrical|civil|hvac|process|project|quality|validation)\b",
            r"\bfield application\b|\bdeskside\b|\bdesktop\b|\bhelpdesk\b",
            r"\b(it|technical) support\b|\bsupport (engineer|technician)\b",
            r"\btechnician\b|\bdraft",
            r"\bbim\b|\bautocad\b|\bconstruction\b",
            r"\bsales\b",
            r"\banalyst\b(?!\s*programmer)",
        ],
    },
    "data-engineer": {
        "include": [
            r"\bdata\b.*\bengineer",
            r"\bdata engineering\b",
            r"\bdata (platform|infrastructure|warehouse)",
            r"\betl\b|\bbig data\b|\banalytics engineer",
            r"\bdatabricks\b",
            r"\bdata integration\b",
        ],
        "exclude": [
            r"\bdata\s*cent(er|re)s?\b",
            r"^(?!.*\bdata engineer).*\banalyst\b",
            r"\bdata scien",
            r"\bmachine learning\b|\bml engineer",
            r"\bcoordinator\b|\bdata entry\b",
            r"\bcustomer engineer\b",
            r"\bcloud platform engineer\b",
            r"\bforward deploy",
        ],
    },
}

COMPILED_RULES = {
    career: {
        kind: [re.compile(rule, re.IGNORECASE) for rule in rules[kind]]
        for kind in ("include", "exclude")
    }
    for career, rules in CAREER_TITLE_RULES.items()
}

def has_title_rules(career: str) -> bool:
    return career in COMPILED_RULES

def is_on_topic(career: str, title: str | None) -> bool:
    rules = COMPILED_RULES[career]
    title = title or ""
    included = any(rule.search(title) for rule in rules["include"])

    return included and not any(rule.search(title) for rule in rules["exclude"])

# Returns (kept, dropped). Raw postings are never changed; the filter only decides what is counted.
def filter_on_topic(career: str, postings: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    kept: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []

    for posting in postings:
        (kept if is_on_topic(career, posting.get("title")) else dropped).append(posting)

    return kept, dropped

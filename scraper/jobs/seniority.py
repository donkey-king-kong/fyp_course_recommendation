from __future__ import annotations

import re

SENIOR_TITLE = re.compile(
    r"\b(senior|sr\.?|lead|principal|staff|manager|head|director|architect)\b|\b(iii|iv)\b",
    re.IGNORECASE,
)
SENIOR_DESCRIPTION = re.compile(r"\b([5-9]|1[0-9])\+?\s*(years|yrs)", re.IGNORECASE)
ENTRY_TITLE = re.compile(r"\b(junior|jr\.?|graduate|entry|intern|trainee|fresh)\b", re.IGNORECASE)
ENTRY_DESCRIPTION = re.compile(
    r"fresh graduate|new grad|\b(0|1)\s*(-|to)\s*(2|3)\s*(years|yrs)",
    re.IGNORECASE,
)
MID_DESCRIPTION = re.compile(r"\b([2-4])\+?\s*(years|yrs)", re.IGNORECASE)

# First-pass heuristic. Rules run in order, so a posting that looks both senior and entry is labelled senior.
def classify_seniority(title: str | None, description: str | None) -> str:
    title = title or ""
    description = description or ""

    if SENIOR_TITLE.search(title) or SENIOR_DESCRIPTION.search(description):
        return "senior"
    if ENTRY_TITLE.search(title) or ENTRY_DESCRIPTION.search(description):
        return "entry"
    if MID_DESCRIPTION.search(description):
        return "mid"
    return "unknown"

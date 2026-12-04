from __future__ import annotations

import re
from collections import Counter
from typing import Any

SENIORITY_LEVELS = ("entry", "mid", "senior", "unknown")

# The exact matching rule from the job market plan (Step 2): plain \b boundaries fail on c++, c#, .net and ci/cd.
def build_skill_patterns(dictionary: dict[str, Any]) -> list[tuple[str, re.Pattern]]:
    patterns = []
    for skill in dictionary["skills"]:
        alternatives = "|".join(re.escape(synonym) for synonym in skill["synonyms"])
        patterns.append((skill["id"], re.compile(f"(?<![a-z0-9+#.])(?:{alternatives})(?![a-z0-9+#])", re.IGNORECASE)))
    return patterns

def match_skills(text: str, patterns: list[tuple[str, re.Pattern]]) -> set[str]:
    return {skill_id for skill_id, pattern in patterns if pattern.search(text)}

# A posting counts at most once per skill because match_skills returns a set.
def count_skills_by_seniority(postings: list[dict[str, Any]], patterns: list[tuple[str, re.Pattern]]) -> dict[tuple[str, str], int]:
    counts: Counter = Counter()
    for posting in postings:
        text = f"{posting.get('title') or ''}\n{posting.get('description') or ''}"
        for skill_id in match_skills(text, patterns):
            counts[(skill_id, posting["seniority"])] += 1
    return dict(counts)

def count_postings_by_seniority(postings: list[dict[str, Any]]) -> dict[str, int]:
    counts = {level: 0 for level in SENIORITY_LEVELS}
    for posting in postings:
        counts[posting["seniority"]] += 1
    return counts

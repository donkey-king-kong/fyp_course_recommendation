import json
from pathlib import Path
from typing import Optional

from backend.services.chat_course_codes import COURSE_CODE_PATTERN
from backend.services.prerequisite_rules import (
    UNRESOLVED_PREREQUISITE_COURSES,
    PrerequisiteGroups,
    get_reviewed_prerequisite_groups,
)

COURSE_CATALOG_JSON_PATH = Path(__file__).resolve().parents[2] / "data" / "course_catalog.json"

def load_catalog_prerequisites() -> dict[str, list[str]]:
    courses = json.loads(COURSE_CATALOG_JSON_PATH.read_text(encoding="utf-8"))

    return {course["code"].upper(): course.get("prerequisites") or [] for course in courses if course.get("code")}

# Read once per backend process, like the other static data files.
CATALOG_PREREQUISITES = load_catalog_prerequisites()

# OR between groups, AND inside a group. A reviewed empty group means no course prerequisite.
def format_prerequisite_groups(groups: PrerequisiteGroups) -> str:
    texts = [" and ".join(group) for group in groups if group]

    return ", or ".join(texts) if texts else "none"

# Catalog entries that contain no course code, such as "Year 3 standing", kept as written.
def find_other_conditions(entries: list[str]) -> list[str]:
    return [entry for entry in entries if not COURSE_CODE_PATTERN.search(entry)]

# The prerequisite line the chat shows the model. It follows the recommender's rules: a pending course
# says so, a reviewed rule is written in words, and anything else shows the official entries unparsed.
def build_prerequisite_line(course_code: str, catalog: Optional[dict[str, list[str]]] = None) -> str:
    code = course_code.upper()
    entries = (CATALOG_PREREQUISITES if catalog is None else catalog).get(code)

    if code in UNRESOLVED_PREREQUISITE_COURSES:
        return "Prerequisites: pending approval in the official listing; check the official NTU course page."

    groups = get_reviewed_prerequisite_groups(code)

    if groups is not None:
        line = f"Prerequisites (reviewed): {format_prerequisite_groups(groups)}."
        others = find_other_conditions(entries or [])

        return f"{line} Other catalog conditions: {'; '.join(others)}." if others else line

    if entries is None:
        return "Prerequisites: not listed"

    if not entries:
        return "Prerequisites (official catalog entries, not reviewed): none listed"

    return f'Prerequisites (official catalog entries, not reviewed; "OR" marks an alternative): {"; ".join(entries)}'

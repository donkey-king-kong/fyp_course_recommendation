import json
from dataclasses import dataclass, field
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

# One course's prerequisites as the recommender understands them. `source` is "pending",
# "reviewed", "catalog" or "not-listed"; only the fields that fit that source are filled.
@dataclass(frozen=True)
class PrerequisiteDescription:
    source: str
    groups: PrerequisiteGroups = ()
    other_conditions: list[str] = field(default_factory=list)
    catalog_entries: list[str] = field(default_factory=list)

# Catalog entries that contain no course code, such as "Year 3 standing", kept as written.
def find_other_conditions(entries: list[str]) -> list[str]:
    return [entry for entry in entries if not COURSE_CODE_PATTERN.search(entry)]

# Shared by the chat and the modules API. Order of precedence: pending, then a reviewed rule,
# then the official catalog entries unparsed, then not listed.
def describe_prerequisites(course_code: str, catalog: Optional[dict[str, list[str]]] = None) -> PrerequisiteDescription:
    code = course_code.upper()
    entries = (CATALOG_PREREQUISITES if catalog is None else catalog).get(code)

    if code in UNRESOLVED_PREREQUISITE_COURSES:
        return PrerequisiteDescription(source="pending")

    groups = get_reviewed_prerequisite_groups(code)

    if groups is not None:
        return PrerequisiteDescription(source="reviewed", groups=groups, other_conditions=find_other_conditions(entries or []))

    if entries is None:
        return PrerequisiteDescription(source="not-listed")

    return PrerequisiteDescription(source="catalog", catalog_entries=list(entries))

# One plain-English line for display, for example "SC1004 or MH2802" or "SC1007 and SC2000, or SC1007 and MH2500".
def summarise_prerequisites(description: PrerequisiteDescription) -> str:
    if description.source == "pending":
        return "Pending approval in the official listing"

    if description.source == "not-listed":
        return "Not listed"

    if description.source == "catalog":
        return "; ".join(description.catalog_entries) if description.catalog_entries else "None listed"

    texts = [" and ".join(group) for group in description.groups if group]

    # A comma before "or" only helps when a group itself contains "and".
    separator = ", or " if any(len(group) > 1 for group in description.groups) else " or "

    return separator.join(texts) if texts else "None"

from typing import Optional

from backend.services.prerequisite_description import describe_prerequisites
from backend.services.prerequisite_rules import PrerequisiteGroups

# OR between groups, AND inside a group. A reviewed empty group means no course prerequisite.
def format_prerequisite_groups(groups: PrerequisiteGroups) -> str:
    texts = [" and ".join(group) for group in groups if group]

    return ", or ".join(texts) if texts else "none"

# The prerequisite line the chat shows the model. It follows the recommender's rules: a pending course
# says so, a reviewed rule is written in words, and anything else shows the official entries unparsed.
def build_prerequisite_line(course_code: str, catalog: Optional[dict[str, list[str]]] = None) -> str:
    description = describe_prerequisites(course_code, catalog)

    if description.source == "pending":
        return "Prerequisites: pending approval in the official listing; check the official NTU course page."

    if description.source == "reviewed":
        line = f"Prerequisites (reviewed): {format_prerequisite_groups(description.groups)}."
        others = description.other_conditions

        return f"{line} Other catalog conditions: {'; '.join(others)}." if others else line

    if description.source == "not-listed":
        return "Prerequisites: not listed"

    if not description.catalog_entries:
        return "Prerequisites (official catalog entries, not reviewed): none listed"

    return f'Prerequisites (official catalog entries, not reviewed; "OR" marks an alternative): {"; ".join(description.catalog_entries)}'

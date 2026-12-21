import re

from backend.services.prerequisite_rules import PREREQUISITE_EQUIVALENTS

MAX_TYPED_CODES = 5

# 2-3 letters, 3-4 digits and an optional letter, with no space inside, so "in 2024" or "Python 3.12"
# are not read as codes. About 95% of the catalog's codes match; rarer shapes such as AAA08A are missed.
COURSE_CODE_PATTERN = re.compile(r"\b[A-Za-z]{2,3}\d{3,4}[A-Za-z]?\b")

# Course codes typed in the student's message, upper-cased, without duplicates or the course in focus.
def find_typed_course_codes(message: str, focus_code: str) -> list[str]:
    codes: list[str] = []

    for match in COURSE_CODE_PATTERN.findall(message):
        code = match.upper()

        if code != focus_code.upper() and code not in codes:
            codes.append(code)

    return codes[:MAX_TYPED_CODES]

def looks_like_course_code(text: str) -> bool:
    return COURSE_CODE_PATTERN.fullmatch(text.strip()) is not None

# Course codes in the reply that the model was not given anywhere in its messages. The partner of a
# reviewed old/new code pair is allowed, because the two codes name the same course.
def find_unknown_course_codes(reply: str, messages: list[dict]) -> list[str]:
    given = {code.upper() for message in messages for code in COURSE_CODE_PATTERN.findall(message["content"])}
    given |= {PREREQUISITE_EQUIVALENTS[code] for code in given if code in PREREQUISITE_EQUIVALENTS}
    mentioned = {code.upper() for code in COURSE_CODE_PATTERN.findall(reply)}

    return sorted(mentioned - given)

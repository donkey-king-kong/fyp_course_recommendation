import logging
from typing import Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.clients.chat_model_client import ChatModelError, generate_reply
from backend.schemas.chat import ChatCourseContext, ChatRequest, ChatResponse
from backend.services.chat_course_codes import find_typed_course_codes, find_unknown_course_codes, looks_like_course_code
from backend.services.chat_model_settings import can_use_chat_model
from backend.services.chat_prerequisites import build_prerequisite_line
from backend.services.chat_prompt import CatalogDetails, OtherCourse, build_messages
from backend.services.module_service import get_module_by_code
from backend.services.recommendation_service import CAREER_GOAL_LABELS

logger = logging.getLogger(__name__)

NO_CONTEXT_REPLY = (
    "I can currently explain why a course is recommended. Open a recommended course in your "
    "roadmap and press \"Why is this recommended?\". Free-form questions without a course are not supported yet."
)
NO_FACTS_REPLY = (
    "I don't have the reasons for {code} {title} because these recommendations were saved "
    "before explanations were added. Please regenerate your recommendations, then ask again."
)
UNKNOWN_FOCUS_REPLY = (
    "I couldn't find {course} in the NTU course catalog, so I can't explain it. "
    "Please regenerate your recommendations and ask again."
)
UNKNOWN_TYPED_REPLY = (
    "I couldn't find {codes} in the NTU course catalog, so I can't tell you about {pronoun}. "
    "Please check the code on the official NTU course pages. I'm happy to talk about {focus}."
)

# The stub only re-emits the fact texts the browser sent. Nothing in the request is
# interpreted or executed, because the browser state is student-controlled.
def build_course_reply(context: ChatCourseContext) -> str:
    if not context.explanationFacts:
        return NO_FACTS_REPLY.format(code=context.courseCode, title=context.title)

    course = f"{context.courseCode} {context.title}"

    if context.recommendationSource == "interest":
        header = f"{course} is an interest alternative, picked from the topics you selected:"
    else:
        header = f"Here's why {course} is recommended for your {context.careerGoal} goal:"

    bullets = [f"- {fact.text}" for fact in context.explanationFacts]

    return "\n".join([header] + bullets)

# Official catalog details come from the database by course code, not from the browser.
# None means the course is not in the catalog. A database error is raised for the caller to handle.
def find_catalog_details(db: Session, course_code: str) -> Optional[CatalogDetails]:
    module = get_module_by_code(db, course_code)

    if module is None:
        return None

    return CatalogDetails(
        title=module.title,
        academic_units=module.au,
        prerequisite_line=build_prerequisite_line(module.code),
        description=module.description,
    )

# The browser's careerGoal is free text, so only a known label or slug reaches the model.
def verified_career_goal(career_goal: str) -> str:
    if career_goal in CAREER_GOAL_LABELS.values():
        return career_goal

    return CAREER_GOAL_LABELS.get(career_goal, "not provided")

# The model gets the catalog title and a verified career goal instead of the browser's text.
def build_model_context(context: ChatCourseContext, catalog: CatalogDetails) -> ChatCourseContext:
    return context.model_copy(update={"title": catalog.title, "careerGoal": verified_career_goal(context.careerGoal)})

# Shows the unknown focus course's code only when it looks like a code, never the browser's title.
def build_unknown_focus_reply(course_code: str) -> str:
    course = course_code.strip().upper() if looks_like_course_code(course_code) else "this course"

    return UNKNOWN_FOCUS_REPLY.format(course=course)

# Joins codes as "A", "A and B" or "A, B and C".
def join_codes(codes: list[str]) -> str:
    return codes[0] if len(codes) == 1 else ", ".join(codes[:-1]) + " and " + codes[-1]

MAX_COMPARED_COURSES = 2

# Splits typed codes into real courses and codes not in the catalog. Only the first two real courses
# keep their full catalog text; the rest stay code and title only so the prompt stays bounded.
def look_up_typed_courses(db: Session, codes: list[str]) -> tuple[list[OtherCourse], list[str]]:
    found: list[OtherCourse] = []
    missing: list[str] = []

    for code in codes:
        details = find_catalog_details(db, code)

        if details is None:
            missing.append(code)
        else:
            found.append(OtherCourse(code=code, title=details.title, details=details if len(found) < MAX_COMPARED_COURSES else None))

    return found, missing

# The model is called only for a course in focus that is in the catalog, and only when every code
# the student typed is too. Unknown codes get a fixed reply; a database error or model failure falls
# back to the fact template, so the browser's text never reaches the model unverified.
def answer_chat(request: ChatRequest, db: Session) -> ChatResponse:
    context = request.courseContext

    if context is None:
        return ChatResponse(reply=NO_CONTEXT_REPLY, replySource="template")

    if not (context.explanationFacts and can_use_chat_model()):
        return ChatResponse(reply=build_course_reply(context), replySource="template")

    try:
        catalog = find_catalog_details(db, context.courseCode)

        if catalog is None:
            logger.warning("Course in focus not found in the catalog; using the template reply.")
            return ChatResponse(reply=build_unknown_focus_reply(context.courseCode), replySource="template")

        typed_codes = find_typed_course_codes(request.message, context.courseCode)
        other_courses, missing = look_up_typed_courses(db, typed_codes)
    except SQLAlchemyError:
        logger.warning("Catalog lookup failed; using the template reply.")
        return ChatResponse(reply=build_course_reply(context), replySource="template")

    if missing:
        focus = f"{context.courseCode.upper()} {catalog.title}"
        return ChatResponse(reply=UNKNOWN_TYPED_REPLY.format(codes=join_codes(missing), pronoun="it" if len(missing) == 1 else "them", focus=focus), replySource="template")

    try:
        messages = build_messages(build_model_context(context, catalog), request.history, request.message, catalog, other_courses)
        reply = generate_reply(messages)
    except ChatModelError as error:
        logger.warning("Chat model call failed (%s); using template reply.", error)
        return ChatResponse(reply=build_course_reply(context), replySource="template")

    # The model may only name course codes it was given. The count is logged, never the codes or the text.
    unknown_codes = find_unknown_course_codes(reply, messages)

    if unknown_codes:
        logger.warning("Chat reply named %d course code(s) the model was not given; using template reply.", len(unknown_codes))
        return ChatResponse(reply=build_course_reply(context), replySource="template")

    return ChatResponse(reply=reply, replySource="model")

import logging
from typing import Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.clients.chat_model_client import ChatModelError, generate_reply
from backend.schemas.chat import ChatCourseContext, ChatRequest, ChatResponse
from backend.services.chat_model_settings import can_use_chat_model
from backend.services.chat_prompt import CatalogDetails, build_messages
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
# None means the course is unknown or the lookup failed; the caller then skips the model.
def load_catalog_details(db: Session, course_code: str) -> Optional[CatalogDetails]:
    try:
        module = get_module_by_code(db, course_code)
    except SQLAlchemyError:
        logger.warning("Catalog lookup failed; using the template reply.")
        return None

    if module is None:
        logger.warning("Course not found in the catalog; using the template reply.")
        return None

    return CatalogDetails(
        title=module.title,
        academic_units=module.au,
        prerequisites=module.prerequisites,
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

# The model only explains the facts it is given. It is called only for a course found in the
# catalog; an unknown course, a failed lookup or any model failure falls back to the template reply.
def answer_chat(request: ChatRequest, db: Session) -> ChatResponse:
    context = request.courseContext

    if context is None:
        return ChatResponse(reply=NO_CONTEXT_REPLY, replySource="template")

    if context.explanationFacts and can_use_chat_model():
        catalog = load_catalog_details(db, context.courseCode)

        if catalog is not None:
            try:
                messages = build_messages(build_model_context(context, catalog), request.history, request.message, catalog)
                return ChatResponse(reply=generate_reply(messages), replySource="model")
            except ChatModelError as error:
                logger.warning("Chat model call failed (%s); using template reply.", error)

    return ChatResponse(reply=build_course_reply(context), replySource="template")

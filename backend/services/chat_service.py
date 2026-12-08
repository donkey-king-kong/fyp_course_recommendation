import logging
from typing import Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.clients.chat_model_client import ChatModelError, generate_reply
from backend.schemas.chat import ChatCourseContext, ChatRequest, ChatResponse
from backend.services.chat_model_settings import can_use_chat_model
from backend.services.chat_prompt import CatalogDetails, build_messages
from backend.services.module_service import get_module_by_code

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
# If the lookup fails or finds nothing, the model still answers from the fact sheet alone.
def load_catalog_details(db: Session, course_code: str) -> Optional[CatalogDetails]:
    try:
        module = get_module_by_code(db, course_code)
    except SQLAlchemyError:
        logger.warning("Catalog lookup failed; answering without the course description.")
        return None

    if module is None:
        logger.warning("Course not found in the catalog; answering without the course description.")
        return None

    return CatalogDetails(
        title=module.title,
        academic_units=module.au,
        prerequisites=module.prerequisites,
        description=module.description,
    )

# The model only explains the facts it is given. Any failure falls back to the template reply.
def answer_chat(request: ChatRequest, db: Session) -> ChatResponse:
    context = request.courseContext

    if context is None:
        return ChatResponse(reply=NO_CONTEXT_REPLY, replySource="template")

    if context.explanationFacts and can_use_chat_model():
        try:
            catalog = load_catalog_details(db, context.courseCode)
            messages = build_messages(context, request.history, request.message, catalog)
            return ChatResponse(reply=generate_reply(messages), replySource="model")
        except ChatModelError as error:
            logger.warning("Chat model call failed (%s); using template reply.", error)

    return ChatResponse(reply=build_course_reply(context), replySource="template")

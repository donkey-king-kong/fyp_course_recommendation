from backend.schemas.chat import ChatCourseContext, ChatRequest, ChatResponse

NO_CONTEXT_REPLY = (
    "I can currently explain why a course is recommended. Open a recommended course in your "
    "roadmap and press \"Why is this recommended?\". Free-form questions will be answered "
    "after the AI model is connected."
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

def answer_chat(request: ChatRequest) -> ChatResponse:
    if request.courseContext is None:
        return ChatResponse(reply=NO_CONTEXT_REPLY, replySource="template")

    return ChatResponse(reply=build_course_reply(request.courseContext), replySource="template")

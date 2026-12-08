from openai import OpenAI

from backend.services import chat_model_settings as settings

class ChatModelError(Exception):
    """Raised when the chat model call fails or returns nothing usable."""

# The only file that knows about DeepSeek or the openai package.
# Thinking is disabled so the 400-token budget is spent on the visible answer.
def generate_reply(messages: list[dict]) -> str:
    try:
        client = OpenAI(
            api_key=settings.get_api_key(),
            base_url=settings.get_base_url(),
            timeout=settings.CHAT_MODEL_TIMEOUT_SECONDS,
            max_retries=0,
        )
        response = client.chat.completions.create(
            model=settings.get_model(),
            messages=messages,
            max_tokens=settings.CHAT_MODEL_MAX_TOKENS,
            temperature=settings.CHAT_MODEL_TEMPERATURE,
            stream=False,
            extra_body={"thinking": {"type": "disabled"}},
        )
        text = (response.choices[0].message.content or "").strip()
    except Exception as error:
        # Only the exception type is kept, so no message content or key can leak.
        raise ChatModelError(type(error).__name__) from None

    if not text:
        raise ChatModelError("EmptyReply")

    return text

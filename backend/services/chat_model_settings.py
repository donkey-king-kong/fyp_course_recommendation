import os

from dotenv import load_dotenv

load_dotenv()

# Fixed design values for the chat model call.
CHAT_MODEL_TIMEOUT_SECONDS = 20
CHAT_MODEL_MAX_TOKENS = 400
CHAT_MODEL_TEMPERATURE = 0.3
CHAT_MODEL_MAX_HISTORY = 6

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-flash"

# All values are read at call time so a restarted backend picks up a changed environment.
def get_api_key() -> str:
    return os.getenv("DEEPSEEK_API_KEY", "").strip()

def get_base_url() -> str:
    return os.getenv("DEEPSEEK_BASE_URL", "").strip() or DEFAULT_BASE_URL

def get_model() -> str:
    return os.getenv("DEEPSEEK_MODEL", "").strip() or DEFAULT_MODEL

# On by default; only the value "false" turns the model off.
def is_chat_model_enabled() -> bool:
    return os.getenv("CHAT_MODEL_ENABLED", "true").strip().lower() != "false"

def can_use_chat_model() -> bool:
    return is_chat_model_enabled() and bool(get_api_key())

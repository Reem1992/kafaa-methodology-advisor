import os
from dotenv import load_dotenv

load_dotenv()

APP_TITLE = "Kafaa Methodology Advisor"
APP_ICON = "📘"

PRIMARY_RED = "#C40000"
SECONDARY_RED = "#D32F2F"
BG_COLOR = "#E9E9E9"
CARD_COLOR = "#F7F7F7"
TEXT_COLOR = "#111111"
MUTED_TEXT = "#666666"
BORDER_COLOR = "#D0D0D0"

LOGO_PATH = "logo.png"
CSV_PATH = "methodologies.csv"

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
TOP_K_CANDIDATES = int(os.getenv("TOP_K_CANDIDATES", "8"))
LOCAL_MATCH_THRESHOLD = float(os.getenv("LOCAL_MATCH_THRESHOLD", "0.18"))
MAX_KEYWORDS_TO_SHOW = int(os.getenv("MAX_KEYWORDS_TO_SHOW", "8"))

REQUIRED_COLUMNS = [
    "Slide",
    "Name",
    "Name in Arabic",
    "Product",
    "Keywords_EN",
    "Keywords_AR",
    "Steps",
]

OPTIONAL_COLUMNS = []

def get_openai_api_key(streamlit_secrets=None):
    env_key = os.getenv("OPENAI_API_KEY")
    if env_key:
        return env_key

    if streamlit_secrets is not None:
        try:
            secret_key = streamlit_secrets.get("OPENAI_API_KEY")
            if secret_key:
                return secret_key
        except Exception:
            pass

    return None
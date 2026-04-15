from config import (
    PRIMARY_RED,
    SECONDARY_RED,
    BG_COLOR,
    CARD_COLOR,
    TEXT_COLOR,
    MUTED_TEXT,
    BORDER_COLOR,
)

def get_css() -> str:
    return f"""
    <style>
        .stApp {{
            background-color: {BG_COLOR};
            color: {TEXT_COLOR};
        }}

        .main-title {{
            font-size: 34px;
            font-weight: 800;
            color: {TEXT_COLOR};
            margin-bottom: 6px;
        }}

        .sub-title {{
            font-size: 16px;
            color: {MUTED_TEXT};
            margin-bottom: 22px;
        }}

        .brand-bar {{
            background: linear-gradient(90deg, {PRIMARY_RED}, {SECONDARY_RED});
            height: 10px;
            border-radius: 999px;
            margin-bottom: 22px;
        }}

        .result-card {{
            background-color: {CARD_COLOR};
            border: 1px solid {BORDER_COLOR};
            border-left: 8px solid {PRIMARY_RED};
            border-radius: 18px;
            padding: 20px 22px;
            margin-top: 14px;
            margin-bottom: 16px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.04);
        }}

        .result-title {{
            font-size: 24px;
            font-weight: 800;
            color: {TEXT_COLOR};
            margin-bottom: 6px;
        }}

        .result-ar {{
            font-size: 20px;
            font-weight: 700;
            color: {PRIMARY_RED};
            margin-bottom: 14px;
        }}

        .label {{
            font-size: 13px;
            font-weight: 700;
            color: {MUTED_TEXT};
            margin-bottom: 4px;
            text-transform: uppercase;
        }}

        .value {{
            font-size: 16px;
            color: {TEXT_COLOR};
            margin-bottom: 12px;
        }}

        .pill {{
            display: inline-block;
            padding: 6px 12px;
            border-radius: 999px;
            margin: 4px 6px 4px 0;
            background-color: #ffffff;
            border: 1px solid {BORDER_COLOR};
            font-size: 13px;
            color: {TEXT_COLOR};
        }}

        .confidence-high {{
            color: #0f7b0f;
            font-weight: 700;
        }}

        .confidence-medium {{
            color: #b26a00;
            font-weight: 700;
        }}

        .confidence-low {{
            color: #a30000;
            font-weight: 700;
        }}

        .section-title {{
            font-size: 20px;
            font-weight: 800;
            margin-top: 12px;
            margin-bottom: 10px;
            color: {TEXT_COLOR};
        }}

        .small-muted {{
            color: {MUTED_TEXT};
            font-size: 13px;
        }}

        div[data-testid="stTextArea"] textarea {{
            background-color: #ffffff !important;
            color: {TEXT_COLOR} !important;
            border-radius: 14px !important;
            border: 1px solid {BORDER_COLOR} !important;
        }}

        div[data-testid="stButton"] button {{
            background-color: {PRIMARY_RED};
            color: white;
            border: none;
            border-radius: 12px;
            font-weight: 700;
            padding: 0.6rem 1rem;
        }}

        div[data-testid="stButton"] button:hover {{
            background-color: {SECONDARY_RED};
            color: white;
        }}
    </style>
    """
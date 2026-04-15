import streamlit as st
import pandas as pd
import re


def clean_text(text):
    if not text:
        return ""
    text = re.sub(r"<.*?>", "", str(text))
    return text.strip()


from config import (
    APP_TITLE,
    APP_ICON,
    LOGO_PATH,
    CSV_PATH,
    OPENAI_MODEL,
    TOP_K_CANDIDATES,
    LOCAL_MATCH_THRESHOLD,
    MAX_KEYWORDS_TO_SHOW,
    get_openai_api_key,
)
from styles import get_css
from data_loader import load_methodologies, validate_dataframe
from matcher import find_top_candidates, confidence_label
from llm_ranker import rank_candidates_with_llm

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")
st.markdown(get_css(), unsafe_allow_html=True)


@st.cache_data
def cached_load_data(path: str) -> pd.DataFrame:
    return load_methodologies(path)


def split_keywords(text: str, max_items: int = 8) -> list[str]:
    if not text:
        return []
    parts = [x.strip() for x in str(text).replace("|", ",").replace(";", ",").split(",")]
    parts = [p for p in parts if p]
    return parts[:max_items]


def render_keyword_pills(keywords: list[str]):
    if not keywords:
        st.caption("No keywords available")
        return

    pills_html = "".join([f'<span class="pill">{kw}</span>' for kw in keywords])
    st.markdown(pills_html, unsafe_allow_html=True)


def split_steps(steps: str) -> list[str]:
    if not steps:
        return []

    steps = clean_text(steps)

    if "→" in steps:
        parts = steps.split("→")
    elif "|" in steps:
        parts = steps.split("|")
    elif ";" in steps:
        parts = steps.split(";")
    elif "," in steps:
        parts = steps.split(",")
    else:
        # Fallback: split phrases by capital letters, e.g.
        # "Identify need Draft policy Review Approve Implement"
        parts = re.findall(r"[A-Z][^A-Z]*", steps)
        if not parts:
            parts = [steps]

    return [p.strip() for p in parts if p.strip()]


def render_best_match(result: dict, local_top_score: float):
    conf = confidence_label(local_top_score)

    best_en = clean_text(result.get("best_methodology_en", ""))
    best_ar = clean_text(result.get("best_methodology_ar", ""))
    slide_number = clean_text(result.get("slide_number", ""))
    product = clean_text(result.get("product", ""))
    why_it_fits = clean_text(result.get("why_it_fits", ""))
    steps = clean_text(result.get("steps", ""))

    keywords_en = result.get("keywords_en", [])
    keywords_ar = result.get("keywords_ar", [])

    if isinstance(keywords_en, str):
        keywords_en = split_keywords(keywords_en, MAX_KEYWORDS_TO_SHOW)
    if isinstance(keywords_ar, str):
        keywords_ar = split_keywords(keywords_ar, MAX_KEYWORDS_TO_SHOW)

    st.subheader("Best Match")
    st.markdown(f"## {best_en}")
    st.markdown(f"### :red[{best_ar}]")

    with st.container(border=True):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Slide Number**")
            st.write(slide_number)

            st.markdown("**Product**")
            st.write(product)

        with col2:
            st.markdown("**Confidence**")
            st.write(conf)

        st.markdown("**Why It Fits**")
        st.write(why_it_fits)

    kw1, kw2 = st.columns(2)

    with kw1:
        st.markdown("**Main Keywords (EN)**")
        render_keyword_pills(keywords_en[:MAX_KEYWORDS_TO_SHOW])

    with kw2:
        st.markdown("**Main Keywords (AR)**")
        render_keyword_pills(keywords_ar[:MAX_KEYWORDS_TO_SHOW])

    st.markdown("### Steps")
    steps_list = split_steps(steps)

    if steps_list:
        for step in steps_list:
            st.write(f"- {step}")
    else:
        st.write("No steps available.")


def render_local_candidates(candidates: list[dict]):
    if not candidates:
        return

    st.markdown("### Top Local Candidates")

    for item in candidates:
        title = f"{item.get('Name', '')} | {item.get('Name in Arabic', '')} — Score: {item.get('score', 0):.2f}"
        with st.expander(title):
            c1, c2 = st.columns(2)

            with c1:
                st.write(f"**Slide:** {item.get('Slide', '')}")
                st.write(f"**Product:** {item.get('Product', '')}")
                st.write(f"**Name:** {item.get('Name', '')}")
                st.write(f"**Arabic Name:** {item.get('Name in Arabic', '')}")

            with c2:
                st.write(f"**Keywords EN:** {item.get('Keywords_EN', '')}")
                st.write(f"**Keywords AR:** {item.get('Keywords_AR', '')}")
                st.write(f"**Steps:** {item.get('Steps', '')}")


def main():
    header_col1, header_col2 = st.columns([1, 6])

    with header_col1:
        try:
            st.image(LOGO_PATH, width=120)
        except Exception:
            st.empty()

    with header_col2:
        st.markdown(f'<div class="main-title">{APP_TITLE}</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="sub-title">Enter Arabic or English keywords. The bot will find the closest methodology, slide number, and key terms.</div>',
            unsafe_allow_html=True
        )

    st.markdown('<div class="brand-bar"></div>', unsafe_allow_html=True)

    try:
        df = cached_load_data(CSV_PATH)
    except Exception as e:
        st.error(f"Could not load CSV: {e}")
        st.stop()

    validation_issues = validate_dataframe(df)
    if validation_issues:
        with st.sidebar:
            st.warning("Data quality issues found:")
            for issue in validation_issues[:15]:
                st.markdown(f"- {issue}")

    query = st.text_area(
        "Project description or keywords",
        placeholder="Example: PDCA | stakeholder management | أحتاج منهجية لتحسين الإجراءات"
    )

    with st.sidebar:
        st.markdown("### Settings")
        threshold = st.slider(
            "Local match threshold",
            min_value=0.00,
            max_value=1.00,
            value=LOCAL_MATCH_THRESHOLD,
            step=0.01
        )
        top_k = st.slider(
            "Top candidates to retrieve",
            min_value=3,
            max_value=15,
            value=TOP_K_CANDIDATES,
            step=1
        )
        st.markdown("---")
        st.markdown(f"**Rows in database:** {len(df)}")
        if "Product" in df.columns:
            st.markdown(f"**Products:** {df['Product'].nunique()}")

    if st.button("Find Best Methodology"):
        if not query.strip():
            st.warning("Please enter a query.")
            st.stop()

        candidates = find_top_candidates(
            query=query,
            df=df,
            threshold=threshold,
            top_k=top_k
        )

        if not candidates:
            st.error("No strong local matches found. Lower the threshold or enrich your CSV keywords.")
            st.stop()

        api_key = get_openai_api_key(st.secrets)
        if not api_key:
            st.error("OpenAI API key not found. Add it in .env or .streamlit/secrets.toml.")
            st.stop()

        with st.spinner("Ranking best methodology..."):
            try:
                result = rank_candidates_with_llm(
                    api_key=api_key,
                    model=OPENAI_MODEL,
                    user_query=query,
                    candidates=candidates
                )
            except Exception as e:
                st.error(f"LLM ranking failed: {e}")
                st.stop()

        if not result.get("best_match_found", False):
            st.warning("No strong methodology match found from the candidate set.")
            render_local_candidates(candidates)
            st.stop()

        top_candidate = candidates[0]

        result["best_methodology_en"] = clean_text(result.get("best_methodology_en", "")) or top_candidate.get("Name", "")
        result["best_methodology_ar"] = clean_text(result.get("best_methodology_ar", "")) or top_candidate.get("Name in Arabic", "")
        result["product"] = clean_text(result.get("product", "")) or top_candidate.get("Product", "")
        result["slide_number"] = clean_text(result.get("slide_number", "")) or top_candidate.get("Slide", "")
        result["why_it_fits"] = clean_text(result.get("why_it_fits", ""))
        result["steps"] = clean_text(result.get("steps", "")) or top_candidate.get("Steps", "")

        render_best_match(result, local_top_score=top_candidate["score"])

        st.markdown("---")
        render_local_candidates(candidates)


if __name__ == "__main__":
    main()
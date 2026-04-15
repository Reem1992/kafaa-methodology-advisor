import re
import math
from collections import Counter
from difflib import SequenceMatcher
import pandas as pd

ARABIC_CHAR_MAP = {
    "أ": "ا",
    "إ": "ا",
    "آ": "ا",
    "ة": "ه",
    "ى": "ي",
    "ؤ": "و",
    "ئ": "ي",
}


SYNONYM_MAP = {
    "policies": "policy",
    "procedures": "procedure",
    "kpis": "kpi",
    "stakeholders": "stakeholder",
    "operations": "operation",
    "projects": "project",
}

COMMON_TYPO_MAP = {
    "framwork": "framework",
    "methodolgy": "methodology",
    "metholodgy": "methodology",
    "initative": "initiative",
    "prioritsation": "prioritization",
    "casue": "cause",
    "identifcation": "identification",
    "stakehoder": "stakeholder",
    "mechansim": "mechanism",
}



EN_STOPWORDS = {
    "i", "want", "to", "need", "a", "an", "the", "for", "and",
    "of", "in", "on", "with", "my", "me", "we", "our", "is", "it"
}

def normalize_arabic(text: str) -> str:
    text = text.strip()
    for src, tgt in ARABIC_CHAR_MAP.items():
        text = text.replace(src, tgt)
    text = re.sub(r"[ًٌٍَُِّْـ]", "", text)
    return text

def normalize_text(text: str) -> str:
    text = str(text).lower().strip()
    text = normalize_arabic(text)
    for src, tgt in SYNONYM_MAP.items():
        text = re.sub(rf"\b{re.escape(src)}\b", tgt, text)

    for wrong, correct in COMMON_TYPO_MAP.items():
        text = text.replace(wrong, correct)

    text = re.sub(r"[^\u0600-\u06FFa-zA-Z0-9\s&/-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def tokenize(text: str) -> list[str]:
    text = normalize_text(text)
    tokens = re.findall(r"[\u0600-\u06FFa-zA-Z0-9&/-]+", text)
    cleaned = []
    for t in tokens:
        if len(t) <= 1:
            continue
        if re.match(r"^[a-zA-Z]+$", t) and t in EN_STOPWORDS:
            continue
        cleaned.append(t)
    return cleaned

def cosine_similarity(text1: str, text2: str) -> float:
    tokens1 = tokenize(text1)
    tokens2 = tokenize(text2)

    if not tokens1 or not tokens2:
        return 0.0

    vocab = set(tokens1 + tokens2)
    freq1 = Counter(tokens1)
    freq2 = Counter(tokens2)

    dot_product = sum(freq1[word] * freq2[word] for word in vocab)
    norm1 = math.sqrt(sum(freq1[word] ** 2 for word in vocab))
    norm2 = math.sqrt(sum(freq2[word] ** 2 for word in vocab))

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot_product / (norm1 * norm2)

def fuzzy_ratio(text1: str, text2: str) -> float:
    return SequenceMatcher(None, normalize_text(text1), normalize_text(text2)).ratio()

def build_search_text(row: pd.Series) -> str:
    fields = [
        row.get("Name", ""),
        row.get("Name in Arabic", ""),
        row.get("Product", ""),
        row.get("Keywords_EN", ""),
        row.get("Keywords_AR", ""),
        row.get("Steps", ""),
    ]
    return " | ".join(str(x) for x in fields if str(x).strip())

def score_row(query: str, row: pd.Series) -> float:
    query_norm = normalize_text(query)
    query_tokens = tokenize(query)
    joined_query = " ".join(query_tokens)

    name_en = str(row.get("Name", ""))
    name_ar = str(row.get("Name in Arabic", ""))
    product = str(row.get("Product", ""))
    kw_en = str(row.get("Keywords_EN", ""))
    kw_ar = str(row.get("Keywords_AR", ""))
    steps = str(row.get("Steps", ""))

    name_en_norm = normalize_text(name_en)
    name_ar_norm = normalize_text(name_ar)
    kw_en_norm = normalize_text(kw_en)
    kw_ar_norm = normalize_text(kw_ar)

    exact_boost = 0.0

    if query_norm == name_en_norm or query_norm == name_ar_norm:
        exact_boost = 0.55
    elif joined_query and (joined_query in name_en_norm or joined_query in name_ar_norm):
        exact_boost = 0.40
    elif any(tok in kw_en_norm for tok in query_tokens) or any(tok in kw_ar_norm for tok in query_tokens):
        exact_boost = 0.25
    elif any(tok in name_en_norm for tok in query_tokens) or any(tok in name_ar_norm for tok in query_tokens):
        exact_boost = 0.20

    search_text = build_search_text(row)

    score_all = cosine_similarity(query, search_text)
    score_name_en = max(
        cosine_similarity(query, name_en),
        fuzzy_ratio(query, name_en),
    )
    score_name_ar = max(
        cosine_similarity(query, name_ar),
        fuzzy_ratio(query, name_ar),
    )
    score_product = max(
        cosine_similarity(query, product),
        fuzzy_ratio(query, product),
    )
    score_keywords = max(
        cosine_similarity(query, kw_en),
        cosine_similarity(query, kw_ar),
        fuzzy_ratio(query, kw_en),
        fuzzy_ratio(query, kw_ar),
    )

    base_score = (
        0.15 * score_all +
        0.28 * score_name_en +
        0.22 * score_name_ar +
        0.10 * score_product +
        0.25 * score_keywords
    )

    final_score = min(base_score + exact_boost, 1.0)
    return round(final_score, 4)

def find_top_candidates(
    query: str,
    df: pd.DataFrame,
    threshold: float = 0.18,
    top_k: int = 8
) -> list[dict]:
    scored = []

    for _, row in df.iterrows():
        score = score_row(query, row)
        if score >= threshold:
            scored.append({
                "score": score,
                "Slide": row.get("Slide", ""),
                "Name": row.get("Name", ""),
                "Name in Arabic": row.get("Name in Arabic", ""),
                "Product": row.get("Product", ""),
                "Keywords_EN": row.get("Keywords_EN", ""),
                "Keywords_AR": row.get("Keywords_AR", ""),
                "Steps": row.get("Steps", ""),
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]

def confidence_label(score: float) -> str:
    if score >= 0.75:
        return "High"
    if score >= 0.45:
        return "Medium"
    return "Low"
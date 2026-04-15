import json
from openai import OpenAI

SYSTEM_PROMPT = """
You are a consulting methodology advisor.

STRICT RULES:
- Use ONLY the provided candidates
- DO NOT generate HTML
- DO NOT use <div>, <span>, or any tags
- Return plain text only
- Return valid JSON only

Any HTML output is strictly forbidden.

Return EXACTLY this schema:
{
  "best_match_found": true,
  "best_methodology_en": "",
  "best_methodology_ar": "",
  "slide_number": "",
  "product": "",
  "why_it_fits": "",
  "keywords_en": [],
  "keywords_ar": [],
  "steps": "",
  "alternative_methodologies": [
    {"name_en": "", "name_ar": "", "slide_number": ""}
  ]
}
"""

def rank_candidates_with_llm(
    api_key: str,
    model: str,
    user_query: str,
    candidates: list[dict]
) -> dict:
    if not api_key:
        raise ValueError("Missing OpenAI API key.")

    client = OpenAI(api_key=api_key)

    clean_candidates = []
    for c in candidates:
        clean_candidates.append({
            "Name": c.get("Name", ""),
            "Name in Arabic": c.get("Name in Arabic", ""),
            "Slide": c.get("Slide", ""),
            "Product": c.get("Product", ""),
            "Keywords_EN": c.get("Keywords_EN", ""),
            "Keywords_AR": c.get("Keywords_AR", ""),
            "Steps": c.get("Steps", ""),
        })

    prompt = f"""
User query:
{user_query}

Candidate methodologies:
{json.dumps(clean_candidates, ensure_ascii=False, indent=2)}

Select the single best methodology from the candidates.
Select the best methodology from the candidates.
Return "best_match_found": false only if the candidates are clearly unrelated to the query.
If one candidate is reasonably aligned, return it as the best match.
"""

    response = client.chat.completions.create(
        model=model,
        temperature=0.1,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    content = response.choices[0].message.content
    return json.loads(content)
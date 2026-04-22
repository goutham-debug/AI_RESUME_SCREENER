import google.generativeai as genai
import json
import re
import os
from dotenv import load_dotenv

load_dotenv()

_FALLBACK = {
    "score": 0, "grade": "N/A", "match_percentage": 0,
    "candidate_name": "Unknown", "experience_level": "Unknown",
    "recommendation": "Maybe", "strengths": [], "gaps": ["Analysis unavailable"],
    "skills_matched": [], "skills_missing": [], "years_experience": "Unknown",
    "summary": "Could not generate analysis. Check your API key and try again.",
}


def _parse_json(raw: str) -> dict:
    cleaned = re.sub(r"```(?:json)?", "", raw).replace("```", "").strip()
    match = re.search(r"\{[\s\S]*\}", cleaned)
    if match:
        return json.loads(match.group())
    raise ValueError("No JSON found in model response")


def score_resume(resume_text: str, job_description: str, api_key: str = None) -> dict:
    key = api_key or os.getenv("GEMINI_API_KEY", "")
    if not key:
        raise Exception("No Gemini API key provided. Enter it in the sidebar.")

    genai.configure(api_key=key)
    model = genai.GenerativeModel(
        "gemini-1.5-flash-latest",
        generation_config=genai.GenerationConfig(temperature=0.1, max_output_tokens=1024),
    )

    prompt = f"""You are a senior HR professional and ATS expert. Evaluate the resume against the job description.

JOB DESCRIPTION:
{job_description[:3000]}

RESUME:
{resume_text[:4000]}

Reply ONLY with a valid JSON object. No markdown fences, no extra text.
{{
  "score": <0-100>,
  "grade": "<A+|A|B+|B|C+|C|D>",
  "match_percentage": <0-100>,
  "candidate_name": "<name or Unknown>",
  "experience_level": "<Fresher|Junior|Mid-Level|Senior>",
  "recommendation": "<Shortlist|Maybe|Reject>",
  "strengths": ["<s1>","<s2>","<s3>"],
  "gaps": ["<g1>","<g2>"],
  "skills_matched": ["<sk1>","<sk2>","<sk3>","<sk4>"],
  "skills_missing": ["<sk1>","<sk2>","<sk3>"],
  "years_experience": "<e.g. 2>",
  "summary": "<2-3 sentence assessment>"
}}"""

    try:
        result = _parse_json(model.generate_content(prompt).text)
        for k, v in _FALLBACK.items():
            result.setdefault(k, v)
        return result
    except Exception as e:
        raise Exception(f"AI scoring error: {str(e)}")

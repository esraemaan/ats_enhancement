import re
from ats_enhancement.constants import DEFAULT_EXPERIENCE_WEIGHT, DEFAULT_SKILL_WEIGHT
from ats_enhancement.utils.skill_extractor import extract_skills

DEFAULT_TARGET_EXPERIENCE_YEARS = 5.0

def extract_years_experience(text: str) -> float:
    """Extract maximum years of experience mentioned in resume text."""
    if not text or not isinstance(text, str):
        return 0.0
    matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", text, flags=re.IGNORECASE)
    return max((float(m) for m in matches), default=0.0)

def calculate_score(text: str, job_requirements: dict) -> float:
    """Compute a 0-100 score weighted 50% on required skills match and 50% on years of experience."""
    if not text or not isinstance(text, str) or not job_requirements:
        return 0.0

    required = [s.strip() for s in job_requirements.get("skills", []) if s and isinstance(s, str)]
    target_years = float(job_requirements.get("min_experience", DEFAULT_TARGET_EXPERIENCE_YEARS))

    if not required and target_years <= 0:
        return 0.0

    skills_found = extract_skills(text, skills_list=required) if required else []
    skill_score = (len(set(skills_found) & set(required)) / max(len(required), 1)) if required else 0.0

    years = extract_years_experience(text)
    exp_score = min(years / target_years, 1.0) if (years > 0 and target_years > 0) else 0.0

    raw_score = ((skill_score * DEFAULT_SKILL_WEIGHT) + (exp_score * DEFAULT_EXPERIENCE_WEIGHT)) * 100
    return round(min(max(raw_score, 0.0), 100.0), 1)

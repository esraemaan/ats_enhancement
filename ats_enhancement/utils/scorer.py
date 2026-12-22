from ats_enhancement.constants import DEFAULT_EXPERIENCE_WEIGHT, DEFAULT_SKILL_WEIGHT
from ats_enhancement.utils.parser import parse_resume


def calculate_score(resume_text: str, job_requirements: dict) -> float:
    if not resume_text or not job_requirements:
        return 0.0

    required_skills = [s.lower() for s in job_requirements.get("skills", []) if s]
    min_exp = float(job_requirements.get("min_experience", 0.0))

    if not required_skills and min_exp <= 0:
        return 0.0

    parsed = parse_resume(resume_text)
    matched = set(parsed.skills).intersection(required_skills)

    skill_ratio = (len(matched) / len(required_skills)) if required_skills else 1.0
    exp_ratio = min(parsed.years_of_experience / min_exp, 1.0) if min_exp > 0 else 1.0

    if not required_skills:
        raw_score = exp_ratio * 100
    elif min_exp <= 0:
        raw_score = skill_ratio * 100
    else:
        raw_score = ((skill_ratio * DEFAULT_SKILL_WEIGHT) + (exp_ratio * DEFAULT_EXPERIENCE_WEIGHT)) * 100

    return round(raw_score, 2)

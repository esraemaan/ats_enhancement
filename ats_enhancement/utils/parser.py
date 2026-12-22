import re
from ats_enhancement.constants import KNOWN_SKILLS
from ats_enhancement.dto import ParsedResumeDTO


def extract_skills(text: str) -> list[str]:
    if not text or not isinstance(text, str):
        return []
    lowered = text.lower()
    found = [
        skill for skill in KNOWN_SKILLS
        if re.search(rf"\b{re.escape(skill)}\b", lowered)
    ]
    return sorted(set(found))


def extract_experience(text: str) -> float:
    if not text or not isinstance(text, str):
        return 0.0
    matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", text.lower())
    return max((float(m) for m in matches), default=0.0)


def parse_resume(text: str) -> ParsedResumeDTO:
    return ParsedResumeDTO(
        raw_text=text or "",
        skills=extract_skills(text),
        years_of_experience=extract_experience(text),
    )

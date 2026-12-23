import re

SKILLS_LIST = [
    "Python",
    "SQL",
    "Java",
    "JavaScript",
    "TypeScript",
    "React",
    "Node.js",
    "Machine Learning",
    "Data Analysis",
    "AWS",
    "Docker",
    "Git",
    "Frappe",
    "ERPNext",
    "HTML",
    "CSS",
]

def extract_skills(text: str, skills_list: list[str] | None = None) -> list[str]:
    """Match resume text against predefined skills using word-boundary regexes."""
    if not text or not isinstance(text, str):
        return []

    target_skills = skills_list if skills_list is not None else SKILLS_LIST
    matched = []
    for skill in target_skills:
        if not skill:
            continue
        pattern = rf"(?<![A-Za-z0-9_]){re.escape(skill)}(?![A-Za-z0-9_])"
        if re.search(pattern, text, flags=re.IGNORECASE):
            matched.append(skill)

    return matched

from dataclasses import dataclass, field
from typing import List


@dataclass
class ParsedResumeDTO:
    raw_text: str
    skills: List[str] = field(default_factory=list)
    years_of_experience: float = 0.0


@dataclass
class JobRequirementDTO:
    skills: List[str] = field(default_factory=list)
    min_experience: float = 0.0


@dataclass
class ScoreResultDTO:
    total_score: float
    matched_skills: List[str]
    missing_skills: List[str]

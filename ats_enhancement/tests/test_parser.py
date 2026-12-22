import unittest
from ats_enhancement.utils.parser import extract_experience, extract_skills, parse_resume


class TestParser(unittest.TestCase):
    def test_extract_skills_happy_path(self):
        text = "Experienced in Python, SQL, and Frappe development."
        self.assertEqual(extract_skills(text), ["frappe", "python", "sql"])

    def test_extract_skills_empty_and_none(self):
        self.assertEqual(extract_skills(""), [])
        self.assertEqual(extract_skills(None), [])

    def test_extract_skills_no_partial_word_false_positives(self):
        self.assertEqual(extract_skills("I enjoy pythonic code"), [])

    def test_extract_experience_happy_path(self):
        self.assertEqual(extract_experience("Software engineer with 3.5 years of experience"), 3.5)
        self.assertEqual(extract_experience("2 yrs internship, 4+ years full-time"), 4.0)

    def test_extract_experience_empty_or_missing(self):
        self.assertEqual(extract_experience(""), 0.0)
        self.assertEqual(extract_experience("Fresher graduate"), 0.0)

    def test_parse_resume_returns_dto(self):
        dto = parse_resume("Backend dev: Python, Git, 2 years")
        self.assertEqual(dto.skills, ["git", "python"])
        self.assertEqual(dto.years_of_experience, 2.0)

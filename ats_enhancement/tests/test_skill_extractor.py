import unittest
from ats_enhancement.utils.skill_extractor import SKILLS_LIST, extract_skills

class TestSkillExtractor(unittest.TestCase):
    def test_extract_skills_happy_path(self):
        resume = "Experienced in Python, SQL, React, Node.js, Machine Learning, and AWS."
        matched = extract_skills(resume)
        self.assertEqual(matched, ["Python", "SQL", "React", "Node.js", "Machine Learning", "AWS"])

    def test_case_insensitivity_and_deduplication(self):
        resume = "Worked with python, PYTHON, docker, and git."
        self.assertEqual(extract_skills(resume), ["Python", "Docker", "Git"])

    def test_no_false_positive_java_in_javascript(self):
        resume = "Frontend engineer specializing in JavaScript and HTML."
        matched = extract_skills(resume)
        self.assertIn("JavaScript", matched)
        self.assertNotIn("Java", matched)

    def test_empty_and_invalid_inputs(self):
        self.assertEqual(extract_skills(""), [])
        self.assertEqual(extract_skills(None), [])
        self.assertEqual(extract_skills("No technical keywords here"), [])

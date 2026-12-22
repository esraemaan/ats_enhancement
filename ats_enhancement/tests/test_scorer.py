import unittest
from ats_enhancement.utils.scorer import calculate_score


class TestScorer(unittest.TestCase):
    def test_zero_score_empty(self):
        self.assertEqual(calculate_score("", {"skills": ["Python"]}), 0)
        self.assertEqual(calculate_score("Python developer", {}), 0)
        self.assertEqual(calculate_score("Python developer", {"skills": [], "min_experience": 0}), 0)

    def test_full_skill_match_without_experience_req(self):
        score = calculate_score("Skilled in Python and SQL", {"skills": ["Python", "SQL"]})
        self.assertEqual(score, 100.0)

    def test_partial_skill_match(self):
        score = calculate_score("Skilled in Python", {"skills": ["Python", "SQL"]})
        self.assertEqual(score, 50.0)

    def test_weighted_skill_and_experience_match(self):
        resume = "Developer with Python, SQL and 2 years experience"
        reqs = {"skills": ["Python", "SQL"], "min_experience": 4}
        self.assertEqual(calculate_score(resume, reqs), 85.0)

    def test_experience_capped_at_100_percent(self):
        resume = "Senior dev with 10 years experience"
        reqs = {"min_experience": 3}
        self.assertEqual(calculate_score(resume, reqs), 100.0)

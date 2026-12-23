import unittest
from ats_enhancement.utils.scorer import calculate_score, extract_years_experience

class TestScorer(unittest.TestCase):
    def test_three_sample_resumes_0_to_100(self):
        job_reqs = {"skills": ["Python", "SQL", "React", "Docker"], "min_experience": 5}

        # 1. Strong senior candidate: 4/4 skills (100% * 0.5 = 50) + 6 yrs >= 5 (100% * 0.5 = 50) => 100.0
        resume_senior = "Senior Full Stack Developer with 6 years of experience in Python, SQL, React, and Docker."
        self.assertEqual(calculate_score(resume_senior, job_reqs), 100.0)

        # 2. Mid-level candidate: 2/4 skills (50% * 0.5 = 25) + 2.5 yrs / 5 (50% * 0.5 = 25) => 50.0
        resume_mid = "Backend Engineer with 2.5 years experience building APIs with Python and SQL."
        self.assertEqual(calculate_score(resume_mid, job_reqs), 50.0)

        # 3. Fresher candidate: 1/4 skills (25% * 0.5 = 12.5) + 0 yrs (0) => 12.5
        resume_junior = "Computer Science graduate skilled in React seeking entry-level opportunities."
        self.assertEqual(calculate_score(resume_junior, job_reqs), 12.5)

    def test_case_insensitive_skill_matching(self):
        score = calculate_score("5 yrs in python and sql", {"skills": ["Python", "SQL"], "min_experience": 5})
        self.assertEqual(score, 100.0)

    def test_edge_cases_empty_and_zero_requirements(self):
        self.assertEqual(calculate_score("", {"skills": ["Python"]}), 0.0)
        self.assertEqual(calculate_score(None, {"skills": ["Python"]}), 0.0)
        self.assertEqual(calculate_score("Python developer with 3 years", {}), 0.0)
        self.assertEqual(calculate_score("Python developer with 3 years", {"skills": [], "min_experience": 0}), 0.0)

    def test_extract_years_experience_helper(self):
        self.assertEqual(extract_years_experience("2 yrs internship, 4+ years full-time"), 4.0)
        self.assertEqual(extract_years_experience("No experience listed"), 0.0)

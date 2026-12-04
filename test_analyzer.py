import pytest

from analyzer import analyze, extract_text, find_skills

JOB = "Looking for a Python developer with SQL, Docker and machine learning."
RESUME = """me@example.com
Education
B.Tech Computer Science
Skills
Python, SQL, machine learning
Projects
Built a classifier that improved accuracy by 12%
"""


def test_skill_boundaries():
    assert find_skills("JavaScript and C++") == {"JavaScript", "C++"}


def test_matched_and_missing():
    result = analyze(RESUME, JOB)
    assert result["matched"] == ["Machine Learning", "Python", "SQL"]
    assert result["missing"] == ["Docker"]
    assert 0 <= result["score"] <= 100


def test_better_resume_scores_higher():
    assert analyze(RESUME + "Docker", JOB)["score"] > analyze(RESUME, JOB)["score"]


def test_bad_input():
    with pytest.raises(ValueError):
        analyze("", JOB)
    with pytest.raises(ValueError):
        extract_text("resume.png", b"")

from pathlib import Path

from backend.app.agents.fit_scoring import JobFitScoringAgent, load_resume_text
from backend.app.agents.job_discovery import MockJobAdapter
from backend.app.schemas.job import DiscoveryFilters


def test_fit_scoring_returns_required_format():
    job = MockJobAdapter().fetch_recent(DiscoveryFilters())[0]
    resume = load_resume_text(Path("data/resume.tex"))

    result = JobFitScoringAgent().score(job, resume)

    assert 0 <= result.score <= 100
    assert result.estimated_application_priority in {"High", "Medium", "Low"}
    assert result.component_scores["technical_skill_match"] >= 0
    assert isinstance(result.matching_skills, list)
    assert result.suggested_resume_angle


from __future__ import annotations

from pathlib import Path

from backend.app.agents.fit_scoring import JobFitScoringAgent, load_resume_text
from backend.app.agents.job_discovery import MockJobAdapter, deduplicate_jobs
from backend.app.agents.outreach import ColdEmailAgent, OutreachMessageAgent
from backend.app.agents.research import CompanyResearchAgent, LinkedInPeopleResearchAgent
from backend.app.agents.resume_tailor import ResumeTailoringAgent
from backend.app.schemas.job import DiscoveryFilters


class WorkflowService:
    def __init__(self, resume_path: Path = Path("data/resume.tex"), voice_path: Path = Path("voice/example.md")) -> None:
        self.resume_path = resume_path
        self.discovery = MockJobAdapter()
        self.scorer = JobFitScoringAgent()
        self.tailor = ResumeTailoringAgent()
        self.company_research = CompanyResearchAgent()
        self.people = LinkedInPeopleResearchAgent()
        self.outreach = OutreachMessageAgent(voice_path)
        self.email = ColdEmailAgent()

    def run_demo(self) -> dict:
        jobs = deduplicate_jobs(self.discovery.fetch_recent(DiscoveryFilters()))
        if not jobs:
            raise RuntimeError("No jobs discovered.")
        job = jobs[0].job
        resume_text = load_resume_text(self.resume_path)
        fit = self.scorer.score(job, resume_text)
        resume = self.tailor.tailor(self.resume_path, job)
        company = self.company_research.research(job)
        people = self.people.find_people(job.company, job.title)
        messages = [
            {
                "person": person.model_dump(),
                "linkedin_messages": self.outreach.generate_linkedin(job, person),
                "cold_emails": self.email.generate(job, person, email_available=False),
            }
            for person in people[:3]
        ]
        return {
            "job": job.model_dump(mode="json"),
            "fit_score": fit.model_dump(),
            "resume": resume.model_dump(),
            "company_research": company.model_dump(),
            "people": [p.model_dump() for p in people],
            "outreach": messages,
            "review_status": "pending_human_approval",
        }


from __future__ import annotations

from fastapi import APIRouter

from backend.app.agents.fit_scoring import JobFitScoringAgent, load_resume_text
from backend.app.agents.job_discovery import MockJobAdapter, deduplicate_jobs
from backend.app.agents.outreach import OutreachMessageAgent
from backend.app.agents.research import LinkedInPeopleResearchAgent
from backend.app.core.config import get_settings
from backend.app.schemas.job import DiscoveryFilters, JobCreate
from backend.app.services.workflow import WorkflowService

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/jobs/discover")
def discover_jobs(filters: DiscoveryFilters) -> dict:
    settings = get_settings()
    jobs = deduplicate_jobs(MockJobAdapter().fetch_recent(filters, settings.max_jobs_per_source))
    return {"jobs": [j.model_dump(mode="json") for j in jobs]}


@router.post("/jobs/score")
def score_job(job: JobCreate) -> dict:
    settings = get_settings()
    result = JobFitScoringAgent().score(job, load_resume_text(settings.resume_path))
    return result.model_dump()


@router.get("/people/search")
def people_search(company: str, role: str) -> dict:
    return {"people": [p.model_dump() for p in LinkedInPeopleResearchAgent().find_people(company, role)]}


@router.post("/outreach/linkedin")
def linkedin_messages(job: JobCreate) -> dict:
    person = LinkedInPeopleResearchAgent().find_people(job.company, job.title)[0]
    return {"person": person.model_dump(), "messages": OutreachMessageAgent().generate_linkedin(job, person)}


@router.post("/workflow/demo")
def demo_workflow() -> dict:
    settings = get_settings()
    return WorkflowService(settings.resume_path, settings.voice_examples_path).run_demo()


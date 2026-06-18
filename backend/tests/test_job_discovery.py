from backend.app.agents.job_discovery import MockJobAdapter, deduplicate_jobs, normalize_job
from backend.app.schemas.job import DiscoveryFilters, JobCreate, JobSource


def test_job_normalization_extracts_fingerprint_and_skills():
    job = JobCreate(
        external_id="1",
        title="Backend Engineer",
        company="Acme",
        location="Remote",
        job_url="https://example.com/job",
        source=JobSource.mock,
        description="Python FastAPI service with Postgres.",
    )

    normalized = normalize_job(job)

    assert normalized.fingerprint
    assert "python" in normalized.job.required_skills
    assert "fastapi" in normalized.job.required_skills


def test_deduplication_keeps_one_job_for_same_company_title_location():
    jobs = MockJobAdapter().fetch_recent(DiscoveryFilters())
    duplicate = jobs[0].model_copy(update={"external_id": "duplicate"})

    deduped = deduplicate_jobs([jobs[0], duplicate, jobs[1]])

    assert len(deduped) == 2


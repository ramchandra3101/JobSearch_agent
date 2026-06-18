from __future__ import annotations

import hashlib
import re
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone

from backend.app.schemas.job import DiscoveryFilters, JobCreate, JobSource, NormalizedJob


SKILL_TERMS = [
    "python", "typescript", "react", "fastapi", "postgres", "sql", "aws", "gcp",
    "kubernetes", "docker", "terraform", "redis", "celery", "distributed systems",
    "llm", "agents", "rag", "platform", "observability", "sre", "go", "java",
]


class JobAdapter(ABC):
    source: JobSource

    @abstractmethod
    def fetch_recent(self, filters: DiscoveryFilters, limit: int = 25) -> list[JobCreate]:
        raise NotImplementedError


def extract_skills(text: str) -> list[str]:
    lower = text.lower()
    return sorted({term for term in SKILL_TERMS if term in lower})


def normalize_title(title: str) -> str:
    return re.sub(r"\s+", " ", title.strip()).lower()


def make_fingerprint(job: JobCreate) -> str:
    key = "|".join([
        normalize_title(job.title),
        job.company.strip().lower(),
        (job.location or "").strip().lower(),
    ])
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]


def normalize_job(job: JobCreate) -> NormalizedJob:
    raw = job.raw_text or job.description
    required = job.required_skills or extract_skills(raw)
    normalized = job.model_copy(update={"required_skills": required, "raw_text": raw})
    return NormalizedJob(fingerprint=make_fingerprint(normalized), job=normalized)


def deduplicate_jobs(jobs: list[JobCreate]) -> list[NormalizedJob]:
    seen: dict[str, NormalizedJob] = {}
    for job in jobs:
        normalized = normalize_job(job)
        existing = seen.get(normalized.fingerprint)
        if not existing:
            seen[normalized.fingerprint] = normalized
            continue
        existing_date = existing.job.posted_date or datetime.min.replace(tzinfo=timezone.utc)
        candidate_date = normalized.job.posted_date or datetime.min.replace(tzinfo=timezone.utc)
        if candidate_date > existing_date:
            seen[normalized.fingerprint] = normalized
    return list(seen.values())


class MockJobAdapter(JobAdapter):
    source = JobSource.mock

    def fetch_recent(self, filters: DiscoveryFilters, limit: int = 25) -> list[JobCreate]:
        now = datetime.now(timezone.utc)
        jobs = [
            JobCreate(
                external_id="mock-platform-1",
                title="Backend Platform Engineer",
                company="Northstar AI",
                location="New York, NY",
                remote_policy="hybrid",
                salary="$150k-$190k",
                job_url="https://example.com/jobs/backend-platform",
                source=self.source,
                posted_date=now - timedelta(days=1),
                description=(
                    "Build Python/FastAPI services, Postgres data models, Docker-based developer "
                    "tooling, observability, and LLM agent workflows for enterprise customers."
                ),
                required_skills=["python", "fastapi", "postgres", "docker", "llm", "agents"],
                preferred_skills=["kubernetes", "terraform", "observability"],
                seniority="mid-senior",
                sponsorship_hints="not specified",
                application_url="https://example.com/apply/backend-platform",
            ),
            JobCreate(
                external_id="mock-fullstack-1",
                title="Full-Stack AI Engineer",
                company="Atlas Workflow",
                location="Remote US",
                remote_policy="remote",
                salary="$140k-$180k",
                job_url="https://example.com/jobs/fullstack-ai",
                source=self.source,
                posted_date=now - timedelta(days=3),
                description=(
                    "Own React/TypeScript UX, FastAPI backend APIs, Postgres, prompt evaluation, "
                    "and human-in-the-loop agent review workflows."
                ),
                required_skills=["typescript", "react", "python", "fastapi", "postgres", "agents"],
                preferred_skills=["tailwind", "evals"],
                seniority="mid",
                sponsorship_hints="US work authorization preferred",
                application_url="https://example.com/apply/fullstack-ai",
            ),
            JobCreate(
                external_id="mock-sre-1",
                title="Infrastructure Reliability Engineer",
                company="Harbor Data",
                location="San Francisco, CA",
                remote_policy="hybrid",
                salary=None,
                job_url="https://example.com/jobs/infra-reliability",
                source=self.source,
                posted_date=now - timedelta(days=8),
                description=(
                    "Improve Kubernetes reliability, service observability, incident response, "
                    "Terraform modules, and backend platform automation."
                ),
                required_skills=["kubernetes", "terraform", "observability", "python", "platform"],
                preferred_skills=["sre", "aws"],
                seniority="mid-senior",
                sponsorship_hints="not specified",
                application_url="https://example.com/apply/infra-reliability",
            ),
        ]
        filtered = [j for j in jobs if j.company.lower() not in {c.lower() for c in filters.excluded_companies}]
        if filters.keywords:
            words = [w.lower() for w in filters.keywords]
            filtered = [j for j in filtered if any(w in (j.title + " " + j.description).lower() for w in words)]
        return filtered[:limit]


class PlaceholderPublicBoardAdapter(JobAdapter):
    def __init__(self, source: JobSource) -> None:
        self.source = source

    def fetch_recent(self, filters: DiscoveryFilters, limit: int = 25) -> list[JobCreate]:
        return []


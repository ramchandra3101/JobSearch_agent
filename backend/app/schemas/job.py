from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field, HttpUrl


class ApplicationStatus(str, Enum):
    discovered = "discovered"
    shortlisted = "shortlisted"
    resume_tailored = "resume_tailored"
    outreach_ready = "outreach_ready"
    applied = "applied"
    referral_requested = "referral_requested"
    interview = "interview"
    rejected = "rejected"
    archived = "archived"


class JobSource(str, Enum):
    wellfound = "wellfound"
    yc = "yc_work_at_startup"
    linkedin = "linkedin_jobs"
    welcome_to_the_jungle = "welcome_to_the_jungle"
    hiringcafe = "hiringcafe"
    greenhouse = "greenhouse"
    mock = "mock"


class JobCreate(BaseModel):
    external_id: str
    title: str
    company: str
    location: str | None = None
    remote_policy: str | None = None
    salary: str | None = None
    job_url: str
    source: JobSource
    posted_date: datetime | None = None
    description: str
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    seniority: str | None = None
    sponsorship_hints: str | None = None
    application_url: str | None = None
    raw_text: str | None = None


class JobRead(JobCreate):
    id: int
    status: ApplicationStatus = ApplicationStatus.discovered
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DiscoveryFilters(BaseModel):
    role_types: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    remote_policy: str | None = None
    visa_sponsorship: bool | None = None
    experience_level: str | None = None
    keywords: list[str] = Field(default_factory=list)
    excluded_companies: list[str] = Field(default_factory=list)


class NormalizedJob(BaseModel):
    fingerprint: str
    job: JobCreate


from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import JSON, Column, DateTime, Integer, String, Text, UniqueConstraint
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Company(SQLModel, table=True):
    __tablename__ = "companies"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    website: str | None = None
    summary: str | None = None
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class JobSourceRecord(SQLModel, table=True):
    __tablename__ = "job_sources"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    source_type: str = "adapter"
    enabled: bool = True


class Job(SQLModel, table=True):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("fingerprint", name="uq_jobs_fingerprint"),)

    id: int | None = Field(default=None, primary_key=True)
    fingerprint: str = Field(index=True)
    external_id: str = Field(index=True)
    title: str = Field(index=True)
    company: str = Field(index=True)
    location: str | None = None
    remote_policy: str | None = None
    salary: str | None = None
    job_url: str
    source: str = Field(index=True)
    posted_date: datetime | None = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    description: str = Field(sa_column=Column(Text))
    required_skills: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    preferred_skills: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    seniority: str | None = None
    sponsorship_hints: str | None = None
    application_url: str | None = None
    raw_text: str | None = Field(default=None, sa_column=Column(Text))
    status: str = Field(default="discovered", index=True)
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class FitScore(SQLModel, table=True):
    __tablename__ = "fit_scores"

    id: int | None = Field(default=None, primary_key=True)
    job_id: int = Field(index=True, foreign_key="jobs.id")
    score: int
    explanation: dict = Field(default_factory=dict, sa_column=Column(JSON))
    model_used: str = "deterministic-v1"
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class ResumeVersion(SQLModel, table=True):
    __tablename__ = "resume_versions"

    id: int | None = Field(default=None, primary_key=True)
    job_id: int = Field(index=True, foreign_key="jobs.id")
    tex_path: str
    pdf_path: str | None = None
    diff_summary: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    truth_check_flags: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    approval_status: str = "pending"
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class Person(SQLModel, table=True):
    __tablename__ = "people"

    id: int | None = Field(default=None, primary_key=True)
    company: str = Field(index=True)
    name: str | None = None
    title: str
    linkedin_url: str
    reason_to_contact: str
    recommended_outreach_type: str
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class OutreachMessage(SQLModel, table=True):
    __tablename__ = "outreach_messages"

    id: int | None = Field(default=None, primary_key=True)
    person_id: int | None = Field(default=None, foreign_key="people.id")
    job_id: int = Field(index=True, foreign_key="jobs.id")
    channel: str = "linkedin"
    variant: str
    body: str = Field(sa_column=Column(Text))
    approval_status: str = "pending"
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class ColdEmail(SQLModel, table=True):
    __tablename__ = "cold_emails"

    id: int | None = Field(default=None, primary_key=True)
    person_id: int | None = Field(default=None, foreign_key="people.id")
    job_id: int = Field(index=True, foreign_key="jobs.id")
    variant: str
    subject: str
    body: str = Field(sa_column=Column(Text))
    approval_status: str = "pending"
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class Application(SQLModel, table=True):
    __tablename__ = "applications"

    id: int | None = Field(default=None, primary_key=True)
    job_id: int = Field(index=True, foreign_key="jobs.id")
    status: str = "discovered"
    notes: str | None = Field(default=None, sa_column=Column(Text))
    updated_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class UserNote(SQLModel, table=True):
    __tablename__ = "user_notes"

    id: int | None = Field(default=None, primary_key=True)
    entity_type: str
    entity_id: int
    body: str = Field(sa_column=Column(Text))
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class AgentRun(SQLModel, table=True):
    __tablename__ = "agent_runs"

    id: int | None = Field(default=None, primary_key=True)
    agent_name: str = Field(index=True)
    input: dict = Field(default_factory=dict, sa_column=Column(JSON))
    output: dict = Field(default_factory=dict, sa_column=Column(JSON))
    model_used: str
    confidence: float
    errors: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    human_approval_status: str = "pending"
    timestamp: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"

    id: int | None = Field(default=None, primary_key=True)
    actor: str = "system"
    action: str
    entity_type: str
    entity_id: int | None = None
    payload: dict = Field(default_factory=dict, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))


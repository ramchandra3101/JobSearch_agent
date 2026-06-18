from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class Priority(str, Enum):
    high = "High"
    medium = "Medium"
    low = "Low"


class ApprovalStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class FitScoreResult(BaseModel):
    score: int = Field(ge=0, le=100)
    matching_skills: list[str]
    missing_skills: list[str]
    strong_resume_evidence: list[str]
    weak_areas: list[str]
    estimated_application_priority: Priority
    suggested_resume_angle: str
    component_scores: dict[str, int]
    confidence: float = Field(ge=0, le=1)


class ResumeTailorResult(BaseModel):
    output_tex_path: str
    output_pdf_path: str | None = None
    tailored_latex: str
    diff_summary: list[str]
    truth_check_flags: list[str]
    requires_approval: bool = True


class CompanyResearchResult(BaseModel):
    company: str
    summary: str
    product_area: str
    engineering_relevance: str
    why_interesting: str
    recent_news: list[str] = Field(default_factory=list)
    outreach_hooks: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1, default=0.55)


class PersonCandidate(BaseModel):
    name: str | None = None
    title: str
    linkedin_url: str
    reason_to_contact: str
    recommended_outreach_type: str


class OutreachBundle(BaseModel):
    person: PersonCandidate
    linkedin_messages: dict[str, str]
    cold_emails: dict[str, str] = Field(default_factory=dict)


class AgentRunRecord(BaseModel):
    agent_name: str
    input: dict
    output: dict
    model_used: str
    confidence: float
    errors: list[str] = Field(default_factory=list)
    human_approval_status: ApprovalStatus = ApprovalStatus.pending
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


from __future__ import annotations

import re
from pathlib import Path

from backend.app.agents.job_discovery import extract_skills
from backend.app.schemas.agents import FitScoreResult, Priority
from backend.app.schemas.job import JobCreate


def load_resume_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _sentences_with_terms(text: str, terms: list[str], limit: int = 4) -> list[str]:
    chunks = re.split(r"(?<=[.!?])\s+|\\\\item\s+", text)
    hits = []
    for chunk in chunks:
        clean = re.sub(r"\s+", " ", chunk).strip(" -{}\n\t")
        if clean and any(term.lower() in clean.lower() for term in terms):
            hits.append(clean[:220])
    return hits[:limit]


class JobFitScoringAgent:
    model_used = "deterministic-fit-v1"

    def score(self, job: JobCreate, resume_text: str) -> FitScoreResult:
        resume_skills = set(extract_skills(resume_text))
        job_skills = set(job.required_skills or extract_skills(job.description))
        preferred = set(job.preferred_skills)
        matching = sorted((job_skills | preferred) & resume_skills)
        missing = sorted(job_skills - resume_skills)

        skill_score = int(30 * (len(matching) / max(len(job_skills | preferred), 1)))
        domain_terms = ["agent", "llm", "platform", "backend", "cloud", "distributed", "sre", "governance", "safety"]
        domain_hits = [term for term in domain_terms if term in job.description.lower() and term in resume_text.lower()]
        domain_score = min(20, len(domain_hits) * 5)
        seniority_score = 12 if (job.seniority or "").lower() in {"mid", "mid-senior", "senior"} else 9
        evidence = _sentences_with_terms(resume_text, matching or list(job_skills))
        evidence_score = min(15, len(evidence) * 4)
        practicality_score = 10 if "remote" in (job.remote_policy or "").lower() or "new york" in (job.location or "").lower() else 7
        recency_score = 9 if job.posted_date else 6
        score = min(100, skill_score + domain_score + seniority_score + evidence_score + practicality_score + recency_score)

        if score >= 75:
            priority = Priority.high
        elif score >= 55:
            priority = Priority.medium
        else:
            priority = Priority.low

        angle = "Lead with backend/platform depth, then connect AI-agent or cloud evidence to the role."
        if "react" in matching or "typescript" in matching:
            angle = "Position as full-stack with strong backend ownership and product-quality AI workflow experience."
        if "observability" in matching or "kubernetes" in matching:
            angle = "Emphasize platform reliability, automation, and backend systems work."

        return FitScoreResult(
            score=score,
            matching_skills=matching,
            missing_skills=missing,
            strong_resume_evidence=evidence,
            weak_areas=[f"No explicit resume evidence found for {s}" for s in missing[:4]],
            estimated_application_priority=priority,
            suggested_resume_angle=angle,
            component_scores={
                "technical_skill_match": skill_score,
                "domain_project_relevance": domain_score,
                "seniority_fit": seniority_score,
                "resume_evidence_strength": evidence_score,
                "location_work_authorization": practicality_score,
                "recency_company_attractiveness": recency_score,
            },
            confidence=0.72 if resume_text else 0.35,
        )


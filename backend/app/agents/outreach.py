from __future__ import annotations

from pathlib import Path

from backend.app.schemas.agents import PersonCandidate
from backend.app.schemas.job import JobCreate


BANNED_PHRASES = [
    "i hope this message finds you well",
    "i am impressed by your background",
    "pick your brain",
    "synergy",
    "passionate about innovation",
]


class OutreachMessageAgent:
    model_used = "deterministic-outreach-v1"

    def __init__(self, voice_path: Path = Path("voice/example.md")) -> None:
        fallback = Path("voice/examples.md")
        self.voice_path = voice_path if voice_path.exists() else fallback

    def generate_linkedin(self, job: JobCreate, person: PersonCandidate) -> dict[str, str]:
        name = person.name or "there"
        skill = (job.required_skills or ["backend"])[0]
        variants = {
            "direct_referral": (
                f"Hi {name}, I saw {job.company} is hiring for {job.title}. My work lines up with "
                f"{skill} and backend/AI systems. Would you be open to a referral if the fit looks right?"
            ),
            "soft_networking": (
                f"Hi {name}, I’m looking at {job.company}'s {job.title} role. The {skill} angle is close "
                f"to work I’ve done. Open to a quick 10-15 min chat?"
            ),
            "role_specific": (
                f"Hi {name}, the {job.title} role at {job.company} caught my eye, especially the {skill} work. "
                f"Could I ask what the team values most for this hire?"
            ),
        }
        return {key: self._clean_under_limit(value, 300) for key, value in variants.items()}

    def _clean_under_limit(self, message: str, limit: int) -> str:
        cleaned = " ".join(message.split())
        lower = cleaned.lower()
        for phrase in BANNED_PHRASES:
            if phrase in lower:
                cleaned = cleaned.replace(phrase, "")
        if len(cleaned) <= limit:
            return cleaned
        return cleaned[: limit - 1].rsplit(" ", 1)[0].rstrip(".,;") + "."


class ColdEmailAgent:
    model_used = "deterministic-cold-email-v1"

    def generate(self, job: JobCreate, person: PersonCandidate, email_available: bool = False) -> dict[str, str]:
        if not email_available:
            return {
                "manual_research_required": (
                    "Apollo API key or user-provided email is missing. Add contact email, then regenerate this variant."
                )
            }
        role_line = f"I saw {job.company} is hiring for {job.title}."
        fit_line = f"My background is closest to {', '.join((job.required_skills or [])[:3]) or 'backend/platform engineering'}."
        return {
            "recruiter": f"Subject: {job.title} at {job.company}\n\n{role_line}\n{fit_line}\nWould you be open to pointing me to the right process?\n\nBest,\nRam",
            "hiring_manager": f"Subject: Quick note on {job.title}\n\n{role_line}\n{fit_line}\nIf the team is open to it, I’d value a short chat about the role.\n\nBest,\nRam",
            "founder_ceo": f"Subject: {job.company} hiring\n\n{role_line}\n{fit_line}\nCould I send over a focused resume for the role?\n\nBest,\nRam",
        }


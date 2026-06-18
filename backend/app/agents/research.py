from __future__ import annotations

from urllib.parse import quote_plus

from backend.app.schemas.agents import CompanyResearchResult, PersonCandidate
from backend.app.schemas.job import JobCreate


class CompanyResearchAgent:
    model_used = "public-summary-placeholder-v1"

    def research(self, job: JobCreate) -> CompanyResearchResult:
        product_area = "software/product engineering"
        if "ai" in (job.company + " " + job.description).lower():
            product_area = "AI software and workflow automation"
        return CompanyResearchResult(
            company=job.company,
            summary=f"{job.company} is being evaluated from the public job description and user-provided context.",
            product_area=product_area,
            engineering_relevance=f"The role mentions {', '.join((job.required_skills or [])[:5]) or 'backend/platform work'}.",
            why_interesting="The role appears close to backend, platform, AI, or full-stack engineering work.",
            recent_news=[],
            outreach_hooks=[
                f"{job.company} is hiring for {job.title}",
                f"the role mentions {', '.join((job.required_skills or [])[:3])}",
            ],
        )


class LinkedInPeopleResearchAgent:
    model_used = "linkedin-search-url-v1"

    def find_people(self, company: str, role: str) -> list[PersonCandidate]:
        searches = [
            ("Software Engineer", "Peer engineer close to the role", "soft networking ask"),
            ("Engineering Manager", "Likely hiring manager or team lead", "role-specific ask"),
            ("Recruiter OR Talent Partner", "Recruiting contact for application routing", "direct referral ask"),
            ("Founder OR CEO", "Useful for startups or small teams", "founder startup email"),
        ]
        people: list[PersonCandidate] = []
        for title, reason, outreach_type in searches:
            query = quote_plus(f'site:linkedin.com/in "{company}" "{title}" "{role}"')
            people.append(
                PersonCandidate(
                    name=None,
                    title=title,
                    linkedin_url=f"https://www.google.com/search?q={query}",
                    reason_to_contact=reason,
                    recommended_outreach_type=outreach_type,
                )
            )
        return people


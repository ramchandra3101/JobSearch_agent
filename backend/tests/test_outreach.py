from backend.app.agents.job_discovery import MockJobAdapter
from backend.app.agents.outreach import BANNED_PHRASES, OutreachMessageAgent
from backend.app.agents.research import LinkedInPeopleResearchAgent
from backend.app.schemas.job import DiscoveryFilters


def test_linkedin_messages_stay_under_character_limit_and_avoid_banned_phrases():
    job = MockJobAdapter().fetch_recent(DiscoveryFilters())[0]
    person = LinkedInPeopleResearchAgent().find_people(job.company, job.title)[0]

    messages = OutreachMessageAgent().generate_linkedin(job, person)

    assert set(messages) == {"direct_referral", "soft_networking", "role_specific"}
    for message in messages.values():
        assert len(message) <= 300
        assert not any(phrase in message.lower() for phrase in BANNED_PHRASES)


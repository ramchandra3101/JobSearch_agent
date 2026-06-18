"""
draft_note.py — generate human-sounding LinkedIn connection notes (<=300 chars).

Phase 1 of the LinkedIn outreach agent: the message engine. Zero LinkedIn-ToS
risk — this only talks to the OpenAI API, not LinkedIn. It loads your voice/anti-AI
rules from ../voice/, takes a person + a job's "About the Job" text, and returns
3 note variants you pick from.

Model choice: writing a short, human note is a STYLE + instruction-following task,
not a logic task. So we use a flagship general model (GPT-5) with reasoning dialled
*down* (low). Heavy reasoning models (o3/o4-mini) write stiffer, more templated
prose — the exact "AI-made" feel we're avoiding. Swap MODEL below to "gpt-5-mini"
or "gpt-4.1" for a cheaper/faster option.

Usage:
    python src/draft_note.py \
        --person-name "Priya Sharma" \
        --person-headline "Eng Manager, Payments @ Acme" \
        --about-the-job "We're hiring a senior backend engineer to..." \
        [--note "anything extra you noticed about them"]

    python src/draft_note.py --input job.json    # same keys from a JSON file

    from draft_note import draft_notes            # importable
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import openai
from dotenv import load_dotenv
from pydantic import BaseModel

MODEL = "gpt-5"            # best prose+instruction-following; "gpt-5-mini"/"gpt-4.1" = cheaper
REASONING_EFFORT = "low"  # low/minimal beats high for natural writing (ignored by non-reasoning models)
CHAR_LIMIT = 300          # keep in sync with voice/anti_ai_rules.md ("Hard constraints")

VOICE_DIR = Path(__file__).resolve().parent.parent / "voice"


class Variants(BaseModel):
    notes: list[str]


def _supports_reasoning_effort(model: str) -> bool:
    return model.startswith("gpt-5") or model.startswith("o")


def _load_voice() -> dict[str, str]:
    """Read the three voice files. Missing files are tolerated (empty string)."""
    files = {
        "profile": VOICE_DIR / "voice_profile.md",
        "rules": VOICE_DIR / "anti_ai_rules.md",
        "examples": VOICE_DIR / "examples.md",
    }
    return {k: (p.read_text(encoding="utf-8") if p.exists() else "") for k, p in files.items()}


def _build_system(voice: dict[str, str]) -> str:
    return f"""You write short LinkedIn connection-request notes on behalf of a job seeker.
Your only job is to produce notes that sound like a real human wrote them quickly,
NOT like an AI or a cover letter. The reader is a recruiter or hiring manager.

=== THE SENDER'S VOICE PROFILE ===
{voice['profile']}

=== ANTI-AI RULES (follow every one) ===
{voice['rules']}

=== EXAMPLES OF THE SENDER'S REAL NOTES (match this rhythm and length) ===
{voice['examples']}

Produce exactly 3 distinct variants. Each MUST be <= {CHAR_LIMIT} characters
including spaces. Each must open differently from the others. Ground every note
in a concrete detail from the supplied person/job context — never generic praise."""


def _build_user(person_name, person_headline, about_the_job, extra_note) -> str:
    return f"""Write 3 connection-request notes for this target.

Person name: {person_name or "(unknown — keep it role-focused, no name guess)"}
Person headline/role: {person_headline or "(none given)"}
Extra thing I noticed about them: {extra_note or "(none)"}

The job's "About the Job" text (mine the most specific, concrete hook from here):
\"\"\"
{about_the_job or "(no job text provided — hook off the person's headline)"}
\"\"\"

Return 3 variants, each <= {CHAR_LIMIT} characters."""


def draft_notes(
    *,
    person_name: str = "",
    person_headline: str = "",
    about_the_job: str = "",
    extra_note: str = "",
    client: "openai.OpenAI | None" = None,
) -> list[str]:
    """Return up to 3 note variants. Each is guaranteed <= CHAR_LIMIT chars."""
    load_dotenv()
    client = client or openai.OpenAI()
    voice = _load_voice()

    kwargs = dict(
        model=MODEL,
        messages=[
            {"role": "system", "content": _build_system(voice)},
            {"role": "user", "content": _build_user(person_name, person_headline, about_the_job, extra_note)},
        ],
        response_format=Variants,
    )
    if _supports_reasoning_effort(MODEL):
        kwargs["reasoning_effort"] = REASONING_EFFORT

    completion = client.beta.chat.completions.parse(**kwargs)
    msg = completion.choices[0].message

    if getattr(msg, "refusal", None):
        raise RuntimeError(f"Model refused: {msg.refusal}")

    notes = msg.parsed.notes if msg.parsed else []
    cleaned = []
    for n in notes:
        n = n.strip()
        if len(n) > CHAR_LIMIT:
            n = n[:CHAR_LIMIT].rstrip()  # hard trim; flagged in CLI output
        cleaned.append(n)
    return cleaned


def main() -> int:
    ap = argparse.ArgumentParser(description="Draft LinkedIn connection notes.")
    ap.add_argument("--input", help="JSON file with person_name/person_headline/about_the_job/extra_note")
    ap.add_argument("--person-name", default="")
    ap.add_argument("--person-headline", default="")
    ap.add_argument("--about-the-job", default="")
    ap.add_argument("--note", dest="extra_note", default="", help="anything extra you noticed about them")
    ap.add_argument("--json", action="store_true", help="emit {\"notes\":[...]} only (pipe into check_quality.py)")
    args = ap.parse_args()

    kwargs = {
        "person_name": args.person_name,
        "person_headline": args.person_headline,
        "about_the_job": args.about_the_job,
        "extra_note": args.extra_note,
    }
    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        for k in kwargs:
            kwargs[k] = data.get(k, kwargs[k])

    if not any([kwargs["person_name"], kwargs["person_headline"], kwargs["about_the_job"]]):
        ap.error("give at least one of --person-name / --person-headline / --about-the-job (or --input)")

    try:
        notes = draft_notes(**kwargs)
    except openai.AuthenticationError:
        print("No/invalid OPENAI_API_KEY. Copy .env.example to .env and set it.", file=sys.stderr)
        return 1

    if not notes:
        print("No notes returned. Check your voice files and try again.", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"notes": notes}))
        return 0

    print(f"\n{len(notes)} variants ({MODEL}, limit {CHAR_LIMIT} chars):\n")
    for i, n in enumerate(notes, 1):
        flag = "  ⚠ OVER LIMIT (trimmed)" if len(n) >= CHAR_LIMIT else ""
        print(f"[{i}] ({len(n)} chars){flag}\n    {n}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

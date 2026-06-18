"""
check_quality.py — score draft notes before you send them.

Two layers:
  1. Deterministic lint (free, instant): char limit, banned phrases, em dashes,
     exclamation marks. Catches the obvious AI tells with zero API cost.
  2. LLM-as-judge (--judge, one API call): a second model rates each note on
     human-sounding / specificity / voice-match and lists any AI tells.

Feed it notes any of these ways:
    python src/check_quality.py --input out.json        # {"notes":[...]} or [...]
    python src/check_quality.py "note one" "note two"    # positional
    python src/draft_note.py --input job.json --json | python src/check_quality.py -   # (see note)

Add --judge to also run the LLM scorer:
    python src/check_quality.py --input out.json --judge

Calibrate the judge: run it on a few of YOUR real notes (voice/examples.md). If it
scores them low, the judge is miscalibrated — trust your eye over the numbers.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import openai
from dotenv import load_dotenv
from pydantic import BaseModel

from draft_note import CHAR_LIMIT, _load_voice  # stay in sync with the engine

JUDGE_MODEL = "gpt-5-mini"   # cheap is fine for scoring; swap to "gpt-5" for a stricter judge

# Mirrors the hard bans in voice/anti_ai_rules.md (minus the allowed "would love to connect").
BANNED = [
    "i hope this message finds you well", "i hope you're doing well", "i hope this finds you well",
    "i am reaching out", "i wanted to reach out", "reaching out regarding",
    "i came across your profile", "i stumbled upon",
    "passionate about", "leverage", "synergy", "spearheaded", "results-driven", "results driven",
    "fast-paced", "fast paced", "cutting-edge", "cutting edge", "thrilled",
    "excited about the opportunity", "pick your brain", "wealth of experience", "drive impact",
    "in today's ever-evolving", "delve", "resonate", "align with",
]


class NoteScore(BaseModel):
    human_sounding: int   # 1-5
    specificity: int      # 1-5 (grounded in a concrete detail vs generic)
    voice_match: int      # 1-5 (matches the sender's example notes)
    ai_tells: list[str]
    critique: str         # one line, actionable


class Judged(BaseModel):
    scores: list[NoteScore]


def lint(note: str) -> list[str]:
    """Return a list of deterministic problems with a single note."""
    problems = []
    if len(note) > CHAR_LIMIT:
        problems.append(f"over limit: {len(note)} > {CHAR_LIMIT} chars")
    low = note.lower()
    hits = [p for p in BANNED if p in low]
    if hits:
        problems.append("banned phrase(s): " + ", ".join(hits))
    if "—" in note:
        problems.append("contains an em dash (—)")
    if "!" in note:
        problems.append("contains '!' (avoid unless your real notes use it)")
    return problems


def judge(notes: list[str], client: openai.OpenAI) -> list[NoteScore]:
    voice = _load_voice()
    system = (
        "You are a tough reviewer of LinkedIn connection notes. Score how well each "
        "note would land with a recruiter and how human (not AI-written) it sounds. "
        "Be honest and specific; a generic, AI-sounding note should score 1-2 on "
        "human_sounding.\n\n"
        f"=== THE SENDER'S VOICE PROFILE ===\n{voice['profile']}\n\n"
        f"=== THE SENDER'S REAL NOTES (the voice to match) ===\n{voice['examples']}"
    )
    numbered = "\n".join(f"{i+1}. {n}" for i, n in enumerate(notes))
    user = (
        "Score each note 1-5 on human_sounding, specificity, and voice_match. List "
        "any concrete AI tells, and give a one-line actionable critique. Return scores "
        f"in the same order as the notes.\n\nNOTES:\n{numbered}"
    )
    completion = client.beta.chat.completions.parse(
        model=JUDGE_MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        response_format=Judged,
    )
    return completion.choices[0].message.parsed.scores


def _read_notes(args) -> list[str]:
    use_stdin = (
        args.input == "-"
        or args.notes == ["-"]                                   # lone positional dash
        or (not args.input and not args.notes and not sys.stdin.isatty())
    )
    if use_stdin:
        data = sys.stdin.read().strip()
        try:
            parsed = json.loads(data)
            return parsed["notes"] if isinstance(parsed, dict) else parsed
        except json.JSONDecodeError:
            return [ln.strip() for ln in data.splitlines() if ln.strip()]
    if args.input:
        parsed = json.loads(Path(args.input).read_text(encoding="utf-8"))
        return parsed["notes"] if isinstance(parsed, dict) else parsed
    return args.notes


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint and (optionally) score draft notes.")
    ap.add_argument("notes", nargs="*", help="note text(s) as positional args")
    ap.add_argument("--input", help="JSON file or '-' for stdin ({\"notes\":[...]} or [...])")
    ap.add_argument("--judge", action="store_true", help="also run the LLM-as-judge scorer (1 API call)")
    args = ap.parse_args()

    notes = _read_notes(args)
    if not notes:
        ap.error("no notes given (positional, --input FILE, or pipe to --input -)")

    scores = None
    if args.judge:
        load_dotenv()
        try:
            scores = judge(notes, openai.OpenAI())
        except openai.AuthenticationError:
            print("No/invalid OPENAI_API_KEY for --judge.", file=sys.stderr)
            return 1

    clean = True
    for i, note in enumerate(notes):
        problems = lint(note)
        status = "PASS" if not problems else "FLAG"
        if problems:
            clean = False
        print(f"\n[{i+1}] ({len(note)} chars) {status}")
        print(f"    {note}")
        for p in problems:
            print(f"    ⚠ {p}")
        if scores and i < len(scores):
            s = scores[i]
            print(f"    judge: human {s.human_sounding}/5 · specific {s.specificity}/5 · voice {s.voice_match}/5")
            if s.ai_tells:
                print(f"    ai tells: {', '.join(s.ai_tells)}")
            print(f"    critique: {s.critique}")

    print("\n" + ("All notes passed the deterministic lint." if clean else "Some notes were flagged above."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

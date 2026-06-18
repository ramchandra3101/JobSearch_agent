# Repository Guidelines

## Project Structure & Module Organization
This is a small Python CLI project for drafting and checking LinkedIn outreach notes.

- `src/draft_note.py` generates three note variants from a person/job context.
- `src/check_quality.py` lints notes and can run an LLM-based judge with `--judge`.
- `voice/` contains editable prompt inputs: `voice_profile.md`, `anti_ai_rules.md`, and `examples.md`.
- `sample_job.json` is a runnable example payload for the drafting CLI.
- `.env.example` documents required local configuration; `.env` contains secrets and must stay untracked.

There is currently no dedicated `tests/` directory.

## Build, Test, and Development Commands
Set up a local environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Run the main draft flow:

```bash
python src/draft_note.py --input sample_job.json
```

Emit JSON and check quality in one pipeline:

```bash
python src/draft_note.py --input sample_job.json --json | python src/check_quality.py -
```

Run deterministic lint on saved notes:

```bash
python src/check_quality.py --input notes.json
```

Add `--judge` only when `OPENAI_API_KEY` is configured and an API call is intended.

## Coding Style & Naming Conventions
Use Python 3 with 4-space indentation, type hints for public helpers, and `pathlib.Path` for filesystem access. Keep CLI entry points guarded by `if __name__ == "__main__":`. Use snake_case for functions, variables, and JSON keys, matching existing keys such as `person_name`, `person_headline`, and `about_the_job`.

Keep prompt constants and model settings near the top of each module. If the note character limit changes, update both `CHAR_LIMIT` in `src/draft_note.py` and the hard constraints in `voice/anti_ai_rules.md`.

## Testing Guidelines
No test framework is currently configured. Before submitting changes, run the sample CLI commands above and verify both human-readable and `--json` output paths. For quality-rule changes, test at least one passing note and one intentionally flagged note through `src/check_quality.py`.

If adding automated tests, prefer `pytest`, place files under `tests/`, and name them `test_*.py`.

## Commit & Pull Request Guidelines
This directory does not currently expose Git history, so use clear, imperative commit messages such as `Add quality lint for banned phrases` or `Update voice examples`.

Pull requests should include a short summary, the commands run for verification, and notes about any prompt, model, or environment-variable changes. Include screenshots only for future browser or UI phases.

## Security & Configuration Tips
Never commit `.env` or API keys. Keep LinkedIn sending human-in-the-loop; this repository should draft and stage messages, not automate sending.

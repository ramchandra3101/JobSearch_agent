# Agentic Job Application Platform

Local-first MVP for discovering jobs, scoring fit against a source-of-truth resume, tailoring LaTeX resumes without fabricating experience, finding referral contacts, and drafting human-approved outreach.

The current implementation is intentionally deterministic and mock-data driven. It establishes the production boundaries, data model, review queue, tests, and integration points before adding real portal/API adapters.

## Guardrails

- No invented experience, companies, metrics, projects, or skills.
- Resume tailoring only reorders or emphasizes truthful content from `data/resume.tex`.
- No auto-submit, auto-connect, or auto-send behavior.
- LinkedIn support generates search URLs and drafts only.
- Apollo.io is API-only; without `APOLLO_API_KEY`, email fields stay in manual-research mode.
- Every generated artifact is editable and pending human approval.

## Project Structure

```text
backend/app/
  agents/          deterministic MVP agents and integration interfaces
  api/             FastAPI routes
  core/            settings
  db/              SQLModel session setup
  models/          database tables
  schemas/         validated API and agent contracts
  services/        workflow orchestration
backend/tests/     unit and integration tests
data/resume.tex    source-of-truth resume
voice/example.md   source-of-truth writing examples
frontend/          React + TypeScript + Tailwind workspace
output/resumes/    generated tailored LaTeX resumes
seed/              demo data
```

Legacy CLI files remain in `src/` for the earlier note-generation workflow.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Run the API:

```bash
uvicorn backend.app.main:app --reload
```

Run the frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend calls `http://localhost:8000/api`.

## Docker Compose

```bash
docker compose up --build
```

This starts Postgres using the `pgvector/pgvector` image, FastAPI on port `8000`, and Vite on port `5173`.

## Tests

```bash
pytest backend/tests
```

Covered boundaries:

- job normalization
- job deduplication
- fit scoring response format
- LinkedIn message character limits
- resume truth-checking
- LaTeX output generation
- full workflow: discovered job -> scored -> tailored resume -> people found -> messages generated -> review queue

## Current Agents

- `Job Discovery Agent`: mock adapter plus adapter interface for Wellfound, YC Work at a Startup, LinkedIn Jobs, Welcome to the Jungle, HiringCafe, Greenhouse, and future sources.
- `Job Fit Scoring Agent`: deterministic weighted scorer using resume evidence, skills, domain relevance, seniority, practicality, and recency.
- `Resume Tailoring Agent`: reorders LaTeX bullet points and flags unsupported technology or metric additions.
- `Company Research Agent`: safe placeholder summarization from job context.
- `LinkedIn People Research Agent`: compliant search URL generation.
- `Outreach Message Agent`: generates three LinkedIn variants under 300 characters.
- `Cold Email Agent`: produces manual-research placeholders unless contact email/API data is available.

## Configuration

See `.env.example`:

```text
DATABASE_URL=sqlite:///./job_agent.db
LLM_PROVIDER=mock
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
APOLLO_API_KEY=
RESUME_PATH=data/resume.tex
VOICE_EXAMPLES_PATH=voice/example.md
MAX_JOBS_PER_SOURCE=25
MINIMUM_FIT_SCORE=65
```

## Real Adapter TODOs

- Greenhouse: fetch public board JSON endpoints by configured company board token.
- Lever: add public posting adapter under the same `JobAdapter` interface.
- YC Work at a Startup, Wellfound, HiringCafe, Welcome to the Jungle: prefer official/public endpoints or user exports.
- LinkedIn Jobs: use browser-assisted or user-export workflows only; do not add aggressive scraping.
- Apollo.io: add API client gated by `APOLLO_API_KEY`, rate limits, caching, and audit logs.
- LLM providers: implement OpenAI/Anthropic structured-output clients behind `LLMClient`.

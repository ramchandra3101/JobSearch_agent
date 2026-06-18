from __future__ import annotations

import difflib
import re
from pathlib import Path

from backend.app.agents.job_discovery import extract_skills
from backend.app.schemas.agents import ResumeTailorResult
from backend.app.schemas.job import JobCreate


class ResumeTailoringAgent:
    model_used = "deterministic-resume-tailor-v1"

    def tailor(self, resume_path: Path, job: JobCreate, output_dir: Path = Path("output/resumes")) -> ResumeTailorResult:
        source = resume_path.read_text(encoding="utf-8") if resume_path.exists() else self._fallback_resume()
        job_terms = set(job.required_skills + job.preferred_skills + extract_skills(job.description))
        tailored = self._reorder_items(source, job_terms)
        flags = self.truth_check(source, tailored)
        slug = self._slug(f"{job.company}_{job.title}")
        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"{slug}_resume.tex"
        out_path.write_text(tailored, encoding="utf-8")
        diff = self._diff_summary(source, tailored)
        return ResumeTailorResult(
            output_tex_path=str(out_path),
            tailored_latex=tailored,
            diff_summary=diff,
            truth_check_flags=flags,
            requires_approval=True,
        )

    def truth_check(self, original: str, tailored: str) -> list[str]:
        flags: list[str] = []
        original_lower = original.lower()
        tailored_lower = tailored.lower()
        tech_terms = set(extract_skills(tailored_lower)) - set(extract_skills(original_lower))
        if tech_terms:
            flags.append("Potential invented technologies: " + ", ".join(sorted(tech_terms)))
        new_metrics = set(re.findall(r"\b\d+%|\$\d+[kKmM]?|\b\d+x\b", tailored)) - set(
            re.findall(r"\b\d+%|\$\d+[kKmM]?|\b\d+x\b", original)
        )
        if new_metrics:
            flags.append("Potential inflated or invented metrics: " + ", ".join(sorted(new_metrics)))
        if len(tailored) > len(original) * 1.15:
            flags.append("Tailored resume grew by more than 15%; review for unsupported additions.")
        return flags

    def _reorder_items(self, latex: str, terms: set[str]) -> str:
        lines = latex.splitlines()
        item_indexes = [i for i, line in enumerate(lines) if line.lstrip().startswith(r"\item")]
        if len(item_indexes) < 2:
            return latex
        scored: list[tuple[int, int, str]] = []
        for idx in item_indexes:
            line = lines[idx]
            score = sum(1 for term in terms if term.lower() in line.lower())
            scored.append((idx, score, line))
        reordered = [line for _, _, line in sorted(scored, key=lambda row: row[1], reverse=True)]
        for idx, new_line in zip(item_indexes, reordered):
            lines[idx] = new_line
        return "\n".join(lines) + "\n"

    def _diff_summary(self, original: str, tailored: str) -> list[str]:
        diff = list(difflib.unified_diff(original.splitlines(), tailored.splitlines(), lineterm=""))
        moved = sum(1 for line in diff if line.startswith("+\\item") or line.startswith("-\\item"))
        return [f"Reordered resume bullet points based on job terms ({moved} changed diff lines)."]

    def _slug(self, value: str) -> str:
        return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")[:80]

    def _fallback_resume(self) -> str:
        return "\\documentclass{article}\n\\begin{document}\n\\section*{Experience}\n\\begin{itemize}\n\\item Backend engineer with Python, FastAPI, Postgres, cloud, and AI agent experience.\n\\end{itemize}\n\\end{document}\n"


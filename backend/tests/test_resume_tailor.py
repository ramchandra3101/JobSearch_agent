from pathlib import Path

from backend.app.agents.job_discovery import MockJobAdapter
from backend.app.agents.resume_tailor import ResumeTailoringAgent
from backend.app.schemas.job import DiscoveryFilters


def test_resume_truth_checker_flags_invented_technology():
    original = "\\item Built Python APIs."
    tailored = "\\item Built Python and Kubernetes APIs."

    flags = ResumeTailoringAgent().truth_check(original, tailored)

    assert any("Potential invented technologies" in flag for flag in flags)


def test_latex_output_generation(tmp_path):
    job = MockJobAdapter().fetch_recent(DiscoveryFilters())[0]
    result = ResumeTailoringAgent().tailor(Path("data/resume.tex"), job, tmp_path)

    output = Path(result.output_tex_path)
    assert output.exists()
    assert output.suffix == ".tex"
    assert "\\documentclass" in output.read_text(encoding="utf-8")
    assert result.diff_summary


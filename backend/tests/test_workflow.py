from pathlib import Path

from backend.app.services.workflow import WorkflowService


def test_complete_demo_workflow(tmp_path):
    service = WorkflowService(Path("data/resume.tex"), Path("voice/example.md"))

    result = service.run_demo()

    assert result["job"]["title"]
    assert result["fit_score"]["score"] >= 0
    assert Path(result["resume"]["output_tex_path"]).exists()
    assert result["people"]
    assert result["outreach"][0]["linkedin_messages"]
    assert result["review_status"] == "pending_human_approval"


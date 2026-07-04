from resume_writer.formatting import (
    format_list,
    render_feedback,
    render_final_plan,
    render_gap_analysis,
    render_jd_analysis,
    render_resume_plan,
)
from resume_writer.schemas import (
    Feedback,
    FinalResumePlan,
    GapAnalysis,
    JDAnalysis,
    ResumePlan,
)


def test_format_list_empty():
    assert format_list([]) == "None found."


def test_format_list_non_empty():
    assert format_list(["a", "b"]) == "- a\n- b"


def test_render_jd_analysis_has_headers():
    out = render_jd_analysis(JDAnalysis(hard_skills=["Python"]))
    assert "JOB DESCRIPTION ANALYSIS RESULT" in out
    assert "- Python" in out
    assert "None found." in out  # empty sections


def test_render_gap_analysis_sections():
    out = render_gap_analysis(GapAnalysis(strong_matches=["SQL depth"]))
    assert "Strong Matches" in out
    assert "- SQL depth" in out


def test_render_resume_plan_persona_header():
    out = render_resume_plan(ResumePlan(must_includes=["x"]), "CEO")
    assert "Resume creation plan from CEO" in out
    assert "- x" in out


def test_render_feedback_includes_rating_and_persona():
    out = render_feedback(Feedback(rating=87, best_things=["clear"]), "recruiter")
    assert "Feedback from recruiter" in out
    assert "87" in out
    assert "- clear" in out


def test_render_final_plan_zips_sections(capsys):
    plan = FinalResumePlan(
        sections=["Summary", "Skills"],
        sections_and_points=[["p1"], ["p2", "p3"]],
        must_includes=["m"],
    )
    out = render_final_plan(plan)
    assert "Summary" in out and "Skills" in out
    assert "- p1" in out and "- p3" in out
    assert "WARNING" not in capsys.readouterr().out


def test_render_final_plan_warns_on_mismatch(capsys):
    plan = FinalResumePlan(sections=["A", "B"], sections_and_points=[["p"]])
    render_final_plan(plan)
    assert "WARNING" in capsys.readouterr().out

from resume_writer.prompts.analysis import (
    gap_analysis_prompt,
    jd_analysis_prompt,
    profile_parsing_prompt,
)
from resume_writer.prompts.evaluation import (
    ceo_eval_prompt,
    recruiter_eval_prompt,
    senior_eval_prompt,
)
from resume_writer.prompts.planning import (
    ats_plan_prompt,
    ceo_plan_prompt,
    conflict_resolution_prompt,
    final_plan_prompt,
    recruiter_plan_prompt,
    senior_plan_prompt,
)
from resume_writer.prompts.writing import edit_resume_prompt, initial_write_prompt


def test_jd_analysis_prompt_interpolates():
    out = jd_analysis_prompt("JD-XYZ")
    assert "JD-XYZ" in out
    assert "JD Analyst" in out


def test_profile_parsing_prompt_includes_both_inputs():
    out = profile_parsing_prompt("JD-XYZ", "PROF-ABC")
    assert "JD-XYZ" in out and "PROF-ABC" in out


def test_gap_analysis_prompt():
    out = gap_analysis_prompt("JD", "PARSED")
    assert "JD" in out and "PARSED" in out


def test_planning_prompts_interpolate():
    args = ("JD", "PROF", "JDA", "GAP")
    for fn in (ceo_plan_prompt, senior_plan_prompt, recruiter_plan_prompt, ats_plan_prompt):
        out = fn(*args)
        assert all(tok in out for tok in ("JD", "PROF", "JDA", "GAP"))


def test_conflict_and_final_prompts():
    conflict = conflict_resolution_prompt("JD", "PROF", "CEO", "SR", "REC", "ATS")
    assert all(t in conflict for t in ("CEO", "SR", "REC", "ATS"))
    final = final_plan_prompt("JD", "PROF", "CONF", "CEO", "SR", "REC", "ATS")
    assert "CONF" in final and "ATS" in final


def test_writing_prompts():
    iw = initial_write_prompt("PROF", "JD", "PLAN", "JDA", "GAP", "FULL")
    assert "PLAN" in iw and "FULL" in iw
    ed = edit_resume_prompt("RES", "PROF", "JD", "RFB", "SFB", "CFB", "FULL", "JDA", "GAP")
    assert "RFB" in ed and "CFB" in ed


def test_eval_prompts_first_time_branch():
    out = recruiter_eval_prompt("RES", "JD", "JDA", "ToDo", 0)
    assert "No Previous Feedback" in out
    assert "first time" in out


def test_eval_prompts_with_previous_feedback():
    out = senior_eval_prompt("RES", "JD", "JDA", "prev-fb", 72)
    assert "prev-fb" in out
    assert "Previous Rating: 72" in out


def test_ceo_eval_prompt_branches():
    out = ceo_eval_prompt("RES", "JD", "JDA", "ToDo", 0)
    assert "No Previous Feedbacks" in out

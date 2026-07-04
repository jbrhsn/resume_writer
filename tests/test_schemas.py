from resume_writer.schemas import (
    Feedback,
    FinalResumePlan,
    GapAnalysis,
    JDAnalysis,
    ParsedProfile,
    PlanConflicts,
    ResumePlan,
)
from resume_writer.state import ResumeWriterState


def test_schemas_instantiate_with_defaults():
    assert JDAnalysis().hard_skills == []
    assert ParsedProfile().work_experience == []
    assert GapAnalysis().gaps == []
    assert ResumePlan().must_includes == []
    assert PlanConflicts().major_conflicts == []
    assert FinalResumePlan().sections == []
    assert Feedback().rating == 0


def test_state_requires_inputs_and_has_defaults():
    st = ResumeWriterState(job_description="jd", profile="p")
    assert st.jd_analysis == "ToDo"
    assert st.editing_cycles == 0
    assert st.recruiter_rating == 0


def test_state_field_names_stable():
    # Guards the partial-state merge contract used by nodes.
    fields = set(ResumeWriterState.model_fields)
    expected = {
        "job_description", "profile", "jd_analysis", "parsed_profile",
        "gap_analysis", "ceo_plan", "senior_plan", "recruiter_plan",
        "ats_plan", "planning_conflicts", "final_plan", "resume",
        "recruiter_feedback", "senior_feedback", "ceo_feedback",
        "recruiter_rating", "senior_rating", "ceo_rating", "editing_cycles",
    }
    assert fields == expected

import pytest

from resume_writer.nodes import analysis, evaluation, planning, writing

pytest.importorskip("langgraph")


def test_node_functions_return_expected_keys(base_state, deps):
    assert set(analysis.job_description_analysis(base_state, deps)) == {"jd_analysis"}
    assert set(analysis.profile_parsing(base_state, deps)) == {"parsed_profile"}
    assert set(analysis.analyzing_gaps(base_state, deps)) == {"gap_analysis"}

    assert set(planning.plan_by_ceo(base_state, deps)) == {"ceo_plan"}
    assert set(planning.plan_by_senior(base_state, deps)) == {"senior_plan"}
    assert set(planning.plan_by_recruiter(base_state, deps)) == {"recruiter_plan"}
    assert set(planning.plan_by_ats_expert(base_state, deps)) == {"ats_plan"}
    assert set(planning.plan_conflict_resolving(base_state, deps)) == {"planning_conflicts"}
    assert set(planning.final_plan_creation(base_state, deps)) == {"final_plan"}

    assert set(writing.initial_resume_write(base_state, deps)) == {"resume"}
    edit = writing.edit_resume(base_state, deps)
    assert set(edit) == {"resume", "editing_cycles"}
    assert edit["editing_cycles"] == 1

    assert set(evaluation.recruiter_evaluator(base_state, deps)) == {
        "recruiter_feedback",
        "recruiter_rating",
    }
    assert set(evaluation.senior_evaluator(base_state, deps)) == {
        "senior_feedback",
        "senior_rating",
    }
    assert set(evaluation.ceo_evaluator(base_state, deps)) == {
        "ceo_feedback",
        "ceo_rating",
    }


def test_graph_registers_expected_nodes(deps):
    from resume_writer.graph import ResumeWriter

    agent = ResumeWriter(deps=deps)
    nodes = set(agent.graph.get_graph().nodes)
    expected = {
        "analyze_jd", "parse_profile", "gap_analysis", "plan_ceo", "plan_senior",
        "plan_recruiter", "plan_ats", "plan_conflict_resolution", "final_plan",
        "initial_write", "evaluate_recruiter", "evaluate_senior", "evaluate_ceo",
        "edit_resume",
    }
    assert expected.issubset(nodes)


def test_graph_end_to_end_with_fake_llm(base_state, deps):
    from resume_writer.graph import ResumeWriter

    agent = ResumeWriter(deps=deps)
    # FakeLLM returns rating=0 -> would loop, but cycle cap stops at 3 edits.
    resume = agent.invoke(base_state.profile, base_state.job_description)
    assert resume == "FAKE RESUME"

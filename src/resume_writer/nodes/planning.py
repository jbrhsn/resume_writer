"""Planning nodes: the persona council plus conflict resolution and final plan."""

from __future__ import annotations

from ..formatting import render_final_plan, render_plan_conflicts, render_resume_plan
from ..prompts.planning import (
    ats_plan_prompt,
    ceo_plan_prompt,
    conflict_resolution_prompt,
    final_plan_prompt,
    recruiter_plan_prompt,
    senior_plan_prompt,
)
from ..schemas import FinalResumePlan, PlanConflicts, ResumePlan
from ..state import ResumeWriterState
from .deps import NodeDeps


def plan_by_ceo(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Resume-writing plan from a CEO / executive perspective."""
    print("Resume Writer: Asking a plan from CEO")

    llm = deps.get_llm(deps.models.ceo_planner)
    st_llm = llm.with_structured_output(ResumePlan)

    prompt = ceo_plan_prompt(
        state.job_description, state.parsed_profile, state.jd_analysis, state.gap_analysis
    )
    response = deps.safe_invoke(st_llm, prompt)

    return {"ceo_plan": render_resume_plan(response, "CEO")}


def plan_by_senior(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Resume-writing plan from a Senior Manager perspective."""
    print("Resume Writer: Asking plan from Senior")

    llm = deps.get_llm(deps.models.senior_planner)
    st_llm = llm.with_structured_output(ResumePlan)

    prompt = senior_plan_prompt(
        state.job_description, state.parsed_profile, state.jd_analysis, state.gap_analysis
    )
    response = deps.safe_invoke(st_llm, prompt)

    return {"senior_plan": render_resume_plan(response, "Senior Manager")}


def plan_by_recruiter(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Resume-writing plan from a Recruiter perspective."""
    print("Resume Writer: Asking plan from Recruiter")

    llm = deps.get_llm(deps.models.recruiter_planner)
    st_llm = llm.with_structured_output(ResumePlan)

    prompt = recruiter_plan_prompt(
        state.job_description, state.parsed_profile, state.jd_analysis, state.gap_analysis
    )
    response = deps.safe_invoke(st_llm, prompt)

    return {"recruiter_plan": render_resume_plan(response, "Recruiter")}


def plan_by_ats_expert(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Resume-writing plan from an ATS Expert perspective."""
    print("Resume Writer: Asking plan from ATS Expert")

    llm = deps.get_llm(deps.models.ats_planner)
    st_llm = llm.with_structured_output(ResumePlan)

    prompt = ats_plan_prompt(
        state.job_description, state.parsed_profile, state.jd_analysis, state.gap_analysis
    )
    response = deps.safe_invoke(st_llm, prompt)

    return {"ats_plan": render_resume_plan(response, "ATS Expert")}


def plan_conflict_resolving(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Ingest all four plans and resolve contradictions into unified instructions."""
    print("Resume Writer: Analyzing plans for conflicts")

    llm = deps.get_llm(deps.models.conflict_analysis)
    st_llm = llm.with_structured_output(PlanConflicts)

    prompt = conflict_resolution_prompt(
        state.job_description,
        state.parsed_profile,
        state.ceo_plan,
        state.senior_plan,
        state.recruiter_plan,
        state.ats_plan,
    )
    response = deps.safe_invoke(st_llm, prompt)

    return {"planning_conflicts": render_plan_conflicts(response)}


def final_plan_creation(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Consolidate all plans and resolutions into a single writing blueprint."""
    print("Resume Writer: Preparing the final plan")

    llm = deps.get_llm(deps.models.final_planner)
    st_llm = llm.with_structured_output(FinalResumePlan)

    prompt = final_plan_prompt(
        state.job_description,
        state.parsed_profile,
        state.planning_conflicts,
        state.ceo_plan,
        state.senior_plan,
        state.recruiter_plan,
        state.ats_plan,
    )
    response = deps.safe_invoke(st_llm, prompt)

    return {"final_plan": render_final_plan(response)}

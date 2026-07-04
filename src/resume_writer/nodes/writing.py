"""Writing nodes: initial draft and feedback-driven edit."""

from __future__ import annotations

from ..prompts.writing import edit_resume_prompt, initial_write_prompt
from ..state import ResumeWriterState
from .deps import NodeDeps


def initial_resume_write(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Draft the first version of the resume."""
    print("Resume Writer: Writing the resume")

    llm = deps.get_llm(deps.models.initial_writer)

    prompt = initial_write_prompt(
        state.parsed_profile,
        state.job_description,
        state.final_plan,
        state.jd_analysis,
        state.gap_analysis,
        state.profile,
    )
    response = deps.safe_invoke(llm, prompt)

    return {"resume": response.content}


def edit_resume(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Rewrite the resume incorporating the three evaluator feedbacks."""
    print("Resume Writer: Editing the resume according to feedback")

    llm = deps.get_llm(deps.models.resume_editor)

    prompt = edit_resume_prompt(
        state.resume,
        state.parsed_profile,
        state.job_description,
        state.recruiter_feedback,
        state.senior_feedback,
        state.ceo_feedback,
        state.profile,
        state.jd_analysis,
        state.gap_analysis,
    )
    response = deps.safe_invoke(llm, prompt)

    return {"resume": response.content, "editing_cycles": state.editing_cycles + 1}

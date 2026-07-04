"""Evaluation nodes plus the refinement-loop router."""

from __future__ import annotations

from typing import List

from ..config import (
    CEO_SCORE_THRESHOLD,
    MAX_EDITING_CYCLES,
    RECRUITER_SCORE_THRESHOLD,
    SENIOR_SCORE_THRESHOLD,
)
from ..formatting import render_feedback
from ..prompts.evaluation import (
    ceo_eval_prompt,
    recruiter_eval_prompt,
    senior_eval_prompt,
)
from ..schemas import Feedback
from ..state import ResumeWriterState
from .deps import NodeDeps


def recruiter_evaluator(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Evaluate the resume from a recruiter's perspective."""
    print("Resume Writer: Evaluation being done by Recruiter")

    prompt = recruiter_eval_prompt(
        state.resume,
        state.job_description,
        state.jd_analysis,
        state.recruiter_feedback,
        state.recruiter_rating,
    )

    llm = deps.get_llm(deps.models.recruiter_feedback)
    st_llm = llm.with_structured_output(Feedback)
    response = deps.safe_invoke(st_llm, prompt)

    return {
        "recruiter_feedback": render_feedback(response, "recruiter"),
        "recruiter_rating": response.rating,
    }


def senior_evaluator(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Evaluate the resume from a senior manager's perspective."""
    print("Resume Writer: Evaluation being done by Senior Mananger (MNC)")

    prompt = senior_eval_prompt(
        state.resume,
        state.job_description,
        state.jd_analysis,
        state.senior_feedback,
        state.senior_rating,
    )

    llm = deps.get_llm(deps.models.senior_feedback)
    st_llm = llm.with_structured_output(Feedback)
    response = deps.safe_invoke(st_llm, prompt)

    return {
        "senior_feedback": render_feedback(response, "Senior Manager"),
        "senior_rating": response.rating,
    }


def ceo_evaluator(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Evaluate the resume from a startup CEO's perspective."""
    print("Resume Writer: Evaluation being done by CEO of startup")

    prompt = ceo_eval_prompt(
        state.resume,
        state.job_description,
        state.jd_analysis,
        state.ceo_feedback,
        state.ceo_rating,
    )

    llm = deps.get_llm(deps.models.ceo_feedback)
    st_llm = llm.with_structured_output(Feedback)
    response = deps.safe_invoke(st_llm, prompt)

    return {
        "ceo_feedback": render_feedback(response, "CEO"),
        "ceo_rating": response.rating,
    }


def route_to_end(state: ResumeWriterState) -> List[str]:
    """Route back to under-threshold evaluators, or end the flow.

    Returns a list of labels (fan-out). Loop caps at MAX_EDITING_CYCLES.
    """
    print("Resume Writer: Routing to feedback loop")
    print(
        f"- Recruiter: {state.recruiter_rating}, "
        f"Senior: {state.senior_rating}, CEO: {state.ceo_rating}"
    )

    if state.editing_cycles >= MAX_EDITING_CYCLES:
        print("- Ending the flow because three edits already done")
        return ["end"]

    next_steps: List[str] = []
    if state.ceo_rating < CEO_SCORE_THRESHOLD:
        next_steps.append("ceo")
    if state.senior_rating < SENIOR_SCORE_THRESHOLD:
        next_steps.append("senior")
    if state.recruiter_rating < RECRUITER_SCORE_THRESHOLD:
        next_steps.append("recruiter")

    if not next_steps:
        next_steps = ["end"]

    print(f"Next steps: {next_steps}")
    return next_steps

"""Information-extraction nodes: JD analysis, profile parsing, gap analysis."""

from __future__ import annotations

from ..formatting import render_gap_analysis, render_jd_analysis, render_parsed_profile
from ..prompts.analysis import (
    gap_analysis_prompt,
    jd_analysis_prompt,
    profile_parsing_prompt,
)
from ..schemas import GapAnalysis, JDAnalysis, ParsedProfile
from ..state import ResumeWriterState
from .deps import NodeDeps


def job_description_analysis(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Analyze the JD for hard/soft skills, action verbs, hidden requirements, etc."""
    print("Resume Writer: Analyzing the Job Description Provided")

    llm = deps.get_llm(deps.models.jd_analysis)
    st_llm = llm.with_structured_output(JDAnalysis)

    prompt = jd_analysis_prompt(state.job_description)
    response = deps.safe_invoke(st_llm, prompt)

    return {"jd_analysis": render_jd_analysis(response)}


def profile_parsing(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Parse the profile into resume-ready points, prioritized against the JD."""
    print("Resume Writer: Analyzing profile to get points for resume")

    llm = deps.get_llm(deps.models.profile_parsing)
    st_llm = llm.with_structured_output(ParsedProfile)

    prompt = profile_parsing_prompt(state.job_description, state.profile)
    response = deps.safe_invoke(st_llm, prompt)

    return {"parsed_profile": render_parsed_profile(response)}


def analyzing_gaps(state: ResumeWriterState, deps: NodeDeps) -> dict:
    """Cross-analyze parsed profile against JD to map strengths and gaps."""
    print("Resume Writer: Analyzing parsed profile with Job Description")

    llm = deps.get_llm(deps.models.gap_analysis)
    st_llm = llm.with_structured_output(GapAnalysis)

    prompt = gap_analysis_prompt(state.job_description, state.parsed_profile)
    response = deps.safe_invoke(st_llm, prompt)

    return {"gap_analysis": render_gap_analysis(response)}

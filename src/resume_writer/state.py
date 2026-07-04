"""Graph state shared across all nodes.

Nodes return partial dicts that LangGraph merges into this state.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResumeWriterState(BaseModel):
    job_description: str = Field(description="The job description input by candidate")
    profile: str = Field(description="The complete profile input by candidate")

    jd_analysis: str = Field(
        description="The Job Description Analysis Result for hard skills, soft skills, hidden requirements, action verbs and company culture signals",
        default="ToDo",
    )
    parsed_profile: str = Field(
        description="The Parsed profile for the resume including all the important points",
        default="ToDo",
    )
    gap_analysis: str = Field(
        description="The result of gap analysis between parsed profile and job description",
        default="ToDo",
    )

    ceo_plan: str = Field(
        description="The plan for resume creation from CEO", default="ToDo"
    )
    senior_plan: str = Field(
        description="The plan for resume creation from Senior Manager", default="ToDo"
    )
    recruiter_plan: str = Field(
        description="The plan for resume creation from Recruiter", default="ToDo"
    )
    ats_plan: str = Field(
        description="The plan for resume creation from ATS expert", default="ToDo"
    )
    planning_conflicts: str = Field(
        description="The conflicts and resolutions in planning", default="ToDo"
    )
    final_plan: str = Field(
        description="Final plan for writing the resume", default="ToDo"
    )

    resume: str = Field(
        description="The resume text prepared in Markdown format", default="ToDo"
    )

    recruiter_feedback: str = Field(
        description="The feedback from recruiter after resume evaluation", default="ToDo"
    )
    senior_feedback: str = Field(
        description="The feedback from senior after resume evaluation", default="ToDo"
    )
    ceo_feedback: str = Field(
        description="The feedback from ceo of startup after resume evaluation",
        default="ToDo",
    )
    recruiter_rating: int = Field(
        description="The rating of resume from recruiter out of 100", default=0
    )
    senior_rating: int = Field(
        description="The rating of resume from senior manager (MNC) out of 100",
        default=0,
    )
    ceo_rating: int = Field(
        description="The rating of resume from ceo out of 100", default=0
    )

    editing_cycles: int = Field(
        description="How many resume refining cycles are gone", default=0
    )

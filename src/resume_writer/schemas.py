"""Structured-output schemas used with ``llm.with_structured_output(...)``.

To change a node's output shape, edit both the schema class here and the
matching render helper in :mod:`resume_writer.formatting`.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class JDAnalysis(BaseModel):
    hard_skills: List[str] = Field(
        description="List of all the must have skills according to the job description",
        default=[],
    )
    soft_skills: List[str] = Field(
        description="List of all the soft skills according to job description",
        default=[],
    )
    hidden_requirements: List[str] = Field(
        description="List of all implicit/hidden requirements according to job description",
        default=[],
    )
    action_verbs: List[str] = Field(
        description="List of all the action verbs to use in resume according to job description",
        default=[],
    )
    company_culture_signals: List[str] = Field(
        description="List of the company culture signals according to job description",
        default=[],
    )


class ParsedProfile(BaseModel):
    personal_details: List[str] = Field(
        description="List of all personal details including name and contact related points from the profile",
        default=[],
    )
    work_experience: List[str] = Field(
        description="List of all work experience related points from the profile",
        default=[],
    )
    skills: List[str] = Field(
        description="List of all skills related points from the profile", default=[]
    )
    education: List[str] = Field(
        description="List of all education related points from the profile", default=[]
    )
    certifications: List[str] = Field(
        description="List of certifications experience related points from the profile",
        default=[],
    )
    projects: List[str] = Field(
        description="List of all projects related points from the profile", default=[]
    )
    achievements: List[str] = Field(
        description="List of all achievements related points from the profile",
        default=[],
    )


class GapAnalysis(BaseModel):
    strong_matches: List[str] = Field(
        description="List of all strong matches between the profile and job description",
        default=[],
    )
    partial_matches: List[str] = Field(
        description="List of all partial matches to reframe between the profile and job description",
        default=[],
    )
    gaps: List[str] = Field(
        description="List of gaps to address strategically between the profile and job description",
        default=[],
    )
    irrelevant: List[str] = Field(
        description="List of irrelevant experience to deprioritize between the profile and job description",
        default=[],
    )


class ResumePlan(BaseModel):
    must_includes: List[str] = Field(
        description="List of all points that must be included in the resume", default=[]
    )
    nice_to_have: List[str] = Field(
        description="List of all points that is nice to have in the resume", default=[]
    )
    irrelevant: List[str] = Field(
        description="List of all points that should not be in the resume", default=[]
    )


class PlanConflicts(BaseModel):
    major_conflicts: List[str] = Field(
        description="List of the major conflicting points with resolution", default=[]
    )
    minor_conflicts: List[str] = Field(
        description="List of the minor conflicting points with resolution", default=[]
    )
    strong_aligned_points: List[str] = Field(
        description="List of strongly aligned points", default=[]
    )


class FinalResumePlan(BaseModel):
    sections: List[str] = Field(
        description="List of all sections to be included in the resume", default=[]
    )
    sections_and_points: List[List[str]] = Field(
        description="List of List of all points that must be included in each section in order",
        default=[],
    )
    must_includes: List[str] = Field(
        description="List of all points that is must to have in the resume", default=[]
    )
    nice_to_have: List[str] = Field(
        description="List of all points that is nice to have to have in the resume",
        default=[],
    )
    irrelevant: List[str] = Field(
        description="List of all points that should not be in the resume", default=[]
    )
    additional_info: List[str] = Field(
        description="List of all additional instructions/points for creating the resume",
        default=[],
    )


class Feedback(BaseModel):
    best_things: List[str] = Field(
        description="List of best things in the resume up to 5", default=[]
    )
    critical_changes: List[str] = Field(
        description="List of critical flaws/gaps in the resume up to 5", default=[]
    )
    additional_improvements: List[str] = Field(
        description="List of nice to have improvements in the resume up to 5", default=[]
    )
    rating: int = Field(description="Rating of the resume out of 100", default=0)

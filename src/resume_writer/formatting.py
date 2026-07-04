"""Rendering helpers that turn structured-output objects into Markdown blocks.

Each ``render_*`` function mirrors a schema in :mod:`resume_writer.schemas`.
Output strings are kept identical to the original inline node f-strings so
downstream prompts receive byte-for-byte the same context.
"""

from __future__ import annotations

from typing import Sequence

from .schemas import (
    Feedback,
    FinalResumePlan,
    GapAnalysis,
    JDAnalysis,
    ParsedProfile,
    PlanConflicts,
    ResumePlan,
)


def format_list(items: Sequence[str]) -> str:
    if not items:
        return "None found."
    return "- " + "\n- ".join(items)


def render_jd_analysis(response: JDAnalysis) -> str:
    return f"""
---
### JOB DESCRIPTION ANALYSIS RESULT

#### HARD SKILLS 
{format_list(response.hard_skills)}

#### SOFT SKILLS 
{format_list(response.soft_skills)}

#### IMPLICIT/HIDDEN REQUIREMENTS
{format_list(response.hidden_requirements)}

#### ACTION VERBS TO USE
{format_list(response.action_verbs)}

#### COMPANY CULTURE SIGNALS
{format_list(response.company_culture_signals)}

---
        """


def render_parsed_profile(response: ParsedProfile) -> str:
    return f"""
---
### Refined Profile of Candidate

#### Personal Details
{format_list(response.personal_details)}

#### Work Experience
{format_list(response.work_experience)}

#### Skills
{format_list(response.skills)}

#### Education
{format_list(response.education)}

#### Certifications
{format_list(response.certifications)}

#### Projects
{format_list(response.projects)}

#### Achievements
{format_list(response.achievements)}

---
        """


def render_gap_analysis(response: GapAnalysis) -> str:
    return f"""
---
### Profile vs Job Description Analysis

#### Strong Matches
{format_list(response.strong_matches)}

#### Partial Matches
{format_list(response.partial_matches)}

#### Gaps to address strategically
{format_list(response.gaps)}

#### Irrelevant Experience
{format_list(response.irrelevant)}

---
        """


def render_resume_plan(response: ResumePlan, persona: str) -> str:
    return f"""
---
### Resume creation plan from {persona}

#### Must have points
{format_list(response.must_includes)}

#### Nice to have points
{format_list(response.nice_to_have)}

#### Irrelevant points
{format_list(response.irrelevant)}

---
        """


def render_plan_conflicts(response: PlanConflicts) -> str:
    return f"""
---
### Conflict Resolution in Planning

#### Major conflicts and resolution
{format_list(response.major_conflicts)}

#### Minor conflicts and resolution
{format_list(response.minor_conflicts)}

#### Major points where all aligned
{format_list(response.strong_aligned_points)}

---
        """


def render_final_plan(response: FinalResumePlan) -> str:
    sections = response.sections
    section_points = response.sections_and_points

    if len(sections) != len(section_points):
        print(f"WARNING: sections({len(sections)}) != points({len(section_points)})")

    temp = ""
    for section, points in zip(sections, section_points):
        temp += f"""
        ** {section}
        {format_list(points)}

            """

    return f"""
---
### Plan for Resume

#### Sections and points
{temp}

#### Must Haves
{format_list(response.must_includes)}

#### Nice to haves
{format_list(response.nice_to_have)}

#### Irrelevant
{format_list(response.irrelevant)}

#### Additional Points
{format_list(response.additional_info)}
---
        """


def render_feedback(response: Feedback, persona: str) -> str:
    return f"""
---
## Feedback from {persona}
### Best things already have:
{format_list(response.best_things)}

### Critical Changes we need to do:
{format_list(response.critical_changes)}

### Additional nice to have:
{format_list(response.additional_improvements)}

### Rating of the resume:
{response.rating}
---
        """

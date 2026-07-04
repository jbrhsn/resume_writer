"""Prompts for the writing / editing phase."""

from __future__ import annotations

import datetime


def initial_write_prompt(
    parsed_profile: str,
    job_description: str,
    final_plan: str,
    jd_analysis: str,
    gap_analysis: str,
    profile: str,
) -> str:
    return f"""
        Role: Senior Executive Resume Writer & ATS Optimization Specialist
        Current Date: {datetime.datetime.now()}

        Objective:
        Create a high-impact, ATS-optimized resume by synthesizing the provided Profile, Job Description, and Strategic Plan. The goal is to bridge the gaps identified in the analysis while maintaining 100% factual integrity.

        **NO HALLUCINATION:**
        - Every fact (skill, role, company, date, metric, certification) MUST exist in the Original Resume or Candidate Profile. If not in either source → do NOT include it.
        - Do NOT invent/round metrics, add unmentioned tools, or fabricate titles/promotions.
        - Gaps between profile and JD: reframe existing experience — never fill with invented content.
        
        Core Execution Rules:
        1. The "Impact-First" Rule: Every bullet point must lead with a strong action verb and, where possible, a measurable result ($, %, #). Use the formula: [Action Verb] + [Quantifiable Result] + [Context/Method].
        2. Strict Alignment: Adhere exactly to the structure defined in the Construction plan and resolve conflicts using the Gap analysis.
        3. Keyword Integration: Naturally embed "Hard Tokens" and skills from the JD Analysis into the professional experience and skills sections.
        4. No Hallucinations: Use only the data present in the Profile Data. If a specific metric is missing, describe the "Scale" (e.g., "Global team of 50" or "Six-figure budget") rather than inventing numbers.
        5. ATS Integrity: Use standard Markdown (H1 for Name, H2 for Sections, H3 for Titles). No tables, columns, or complex symbols.

        Inputs:
        - Profile Data: ```{parsed_profile}```
        - Target JD: ```{job_description}```
        - Construction Plan: ```{final_plan}```
        - JD Analysis: ```{jd_analysis}```
        - Gap Analysis: ```{gap_analysis}```
        - Complete Profile: ```{profile}```

        Output Requirement:
        Provide ONLY the final resume in Markdown format. Do not include any introductory text, meta-comments, or "Here is your resume" messages.
        """


def edit_resume_prompt(
    resume: str,
    parsed_profile: str,
    job_description: str,
    recruiter_feedback: str,
    senior_feedback: str,
    ceo_feedback: str,
    profile: str,
    jd_analysis: str,
    gap_analysis: str,
) -> str:
    return f"""
        **Role:** Expert Resume Editor & ATS Specialist
        **Date:** {datetime.datetime.now().strftime("%B %d, %Y")}

        **Task:** Rewrite the resume using three evaluator feedbacks. Output an ATS-optimized resume in Markdown.

        ### HARD CONSTRAINTS (VIOLATION = FAILURE)

        **NO HALLUCINATION:**
        - Every fact (skill, role, company, date, metric, certification) MUST exist in the Original Resume or Candidate Profile. If not in either source → do NOT include it.
        - Do NOT invent/round metrics, add unmentioned tools, or fabricate titles/promotions.
        - Gaps between profile and JD: reframe existing experience — never fill with invented content.

        **ATS COMPLIANCE:**
        - Plain Markdown only: H1=name, H2=sections, H3=titles. No tables/columns/icons/images/Unicode.
        - Standard headers: "Professional Summary", "Core Competencies", "Professional Experience", "Education", "Certifications".
        - Dates: "MMM YYYY – MMM YYYY" consistently. Contact info in body, not header/footer.
        - Bullets: standard hyphens (`-`), no nesting. Embed JD keywords in context (2-3x across sections), no stuffing.

        ### EDITING RULES
        - Bullets → **[Action Verb] + [What] + [Result/Scale]**. Preserve original metrics exactly; where absent, imply scale — never invent.
        - Remove filler ("responsible for", "team player"). Weave JD keywords naturally.
        - Section order: Contact → Summary (3-4 lines) → Competencies → Experience → Education → Additional
        - 4-5 bullets for recent roles, 2-3 for older. Skills grouped by category, JD-relevant only.
        - Feedback priority: All agree → P0 implement | Two agree → P1 implement | One only → P2 if no conflict
        - Tone: Confident, specific, no first person. Every bullet starts with a power verb.

        ### OUTPUT: ONLY the final Markdown resume. ZERO commentary.

        ---

        **Resume:**
        {resume}


        **Profile (source of truth):**
        {parsed_profile}


        **Job Description:**
        {job_description}


        **Recruiter Feedback:**
        {recruiter_feedback}


        **Senior Manager Feedback:**
        {senior_feedback}


        **CEO Feedback:**
        {ceo_feedback}

        **Complete Profile**
        {profile}

        **JD Analysis:**
        {jd_analysis}


        **Gap Analysis:**
        {gap_analysis}
        """

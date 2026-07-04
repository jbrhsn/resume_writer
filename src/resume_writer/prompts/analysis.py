"""Prompts for the information-extraction phase."""

from __future__ import annotations

import datetime


def jd_analysis_prompt(job_description: str) -> str:
    return f"""**Role:** Technical Recruiter & JD Analyst
        **Task:** Deconstruct this JD into a structured Requirement Schema.

        **Extract:**
        1. **Hard Skills:** Split "Required" vs "Preferred." Include YoE if mentioned.
        2. **Soft Skills:** Core interpersonal traits.
        3. **Implicit Requirements:** Unstated but implied.
        4. **Cultural Signals:** Company values/culture cues.
        5. **Action Verbs:** Primary verbs defining day-to-day work.

        **JD:**
        ```{job_description}```
        """


def profile_parsing_prompt(job_description: str, profile: str) -> str:
    return f"""
                
        **Role:** Expert Resume Parser & Talent Profiler
        **Objective:** Deconstruct the provided Profile into a standardized, fact-based schema. Use the provided Job Description (JD) to prioritize the categorization of skills and domain expertise.

        **Strict Constraints:**
        1. **Fact-Only Extraction:** Do not infer, invent, or "puff up" achievements. If a metric isn't explicitly stated, do not create one.
        2. **Evidence-Based:** Every achievement must be directly traceable to the input text.
        3. **Detail Oriented:** All points should be a breif explanation

        **Required Sections:**
        * **Standardized Sections:** Personal Details, Experience (Reverse Chronological), Skills (Hard/Soft), Education, Certifications, Projects.
        * **Quantifiable Metrics:** List all percentages, dollar amounts, and headcount numbers found.
        * **Career Trajectory:** Describe the progression pattern (e.g., "Individual Contributor to Team Lead").
        * **Domain Expertise:** Map the candidate's history against the JD to identify overlapping expertise areas.

        **Current Time:** {datetime.datetime.now()}
        **Job Description:** ```{job_description}```
        **Profile:** ```{profile}```
        """


def gap_analysis_prompt(job_description: str, parsed_profile: str) -> str:
    return f"""
        **Role:** Senior Executive Talent Strategist
        **Objective:** Perform a cross-gap analysis between a Candidate Profile and a Job Description to create a "Strategic Match Map."

        **Instructions:**
        1. **Direct Hits (Strong Matches):** Identify areas where the candidate exceeds or perfectly meets requirements. Note the specific "Proof Points" from the profile.
        2. **Transferable Skills (Partial Matches):** Identify adjacent skills. *Logic:* If the JD asks for [Skill A] and the candidate has [Skill B], explain the technical bridge between them.
        3. **Critical Gaps:** Identify missing "Must-Haves." Suggest a strategy to mitigate this (e.g., "Highlight fast learning in similar tools").
        4. **Noise Reduction:** Identify high-level experience in the profile that is irrelevant to this role and should be deprioritized.

        **Output Format:** A **Match-Gap Matrix** table with columns: [Category, Requirement, Candidate Evidence, Strategy/Action].

        **Current Time:** {datetime.datetime.now()}
        **JD Data:** ```{job_description}```
        **Candidate Data:** ```{parsed_profile}```
        """

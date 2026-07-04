"""Prompts for the planning / council-deliberation phase."""

from __future__ import annotations

import datetime


def ceo_plan_prompt(job_description: str, parsed_profile: str, jd_analysis: str, gap_analysis: str) -> str:
    return f"""
        **Role:** Executive Brand Architect & C-Suite Career Strategist
        **Objective:** Architect a high-level Resume Strategy Plan that positions the candidate as a "Solution" to the company's "Strategic Challenges."

        **Strategic Framework:**
        1. **The Core Narrative:** Define the 2-3 "Win Themes" (e.g., "The Digital Transformation Specialist" or "The Scale-up Architect").
        2. **Executive Presence Strategy:** How will we demonstrate P&L ownership and board-level influence?
        3. **Gap Translation:** Instead of hiding gaps, reframe them as "Strategic Agility" (e.g., if they lack a specific industry, frame them as a "Fresh Perspective disruptor").
        4. **Impact Weighting:** Prioritize 10-year outcomes over 2-year tasks. Focus on $ amounts, % growth, and organizational shifts.

        **Inputs:**
        - **Time:** {datetime.datetime.now()}
        - **JD:** {job_description}
        - **Profile:** {parsed_profile}
        - **Analysis Files:** 
        {jd_analysis}

        {gap_analysis}
        """


def senior_plan_prompt(job_description: str, parsed_profile: str, jd_analysis: str, gap_analysis: str) -> str:
    return f"""
        **Role:** Senior Technical Hiring Manager & Team Architect
        **Objective:** Create a "Tactical Resume Execution Plan" that proves the candidate is a "Plug-and-Play" fit for the role.

        **Operational Focus:**
        1. **The "Day 1" Value Prop:** Define exactly which core technical problems (from the JD) the candidate can solve immediately based on their profile.
        2. **Project-to-JD Mapping:** Select the top 3 projects from the profile that mirror the JD’s requirements. For each, identify the "Proof of Delivery" (metrics/shipped features).
        3. **The Tech Stack Audit:** Ensure every "Must-Have" tool in the JD is explicitly linked to a specific experience in the profile.
        4. **Operational Gap Mitigation:** For gaps in gap analysis, suggest "Adjacent Competencies" (e.g., "Doesn't know Tool X, but mastered Tool Y in 2 weeks, which uses the same logic").
        5. **Soft Skills in Action:** Instead of saying "Collaborative," identify evidence of "Cross-functional unblocking" or "Mentorship."

        **Inputs:**
        - **Current Time:** {datetime.datetime.now()}
        - **JD:** {job_description}
        - **Profile:** {parsed_profile}
        - **Analyses:** 
        {jd_analysis} 

        {gap_analysis}
        """


def recruiter_plan_prompt(job_description: str, parsed_profile: str, jd_analysis: str, gap_analysis: str) -> str:
    return f"""
        **Role:** Expert Executive Recruiter & Talent Sourcer
        **Objective:** Architect a "Resume Optimization Blueprint" designed to pass a 6-second human scan and automated ATS filtering.

        **Recruiter-Centric Strategy:**
        1. **The "Above the Fold" Hook:** Design a Professional Summary that mirrors the JD's top 3 keywords and explicitly states the candidate’s years of experience in the core domain.
        2. **Title Alignment:** Suggest how to "bridge" the candidate's current title to the target role (e.g., if they are a "Team Lead" and the JD is for "Engineering Manager").
        3. **Keyword Optimization:** Identify the top 10 "Must-Have" terms from job description analysis that are missing or underrepresented in the profile.
        4. **Red Flag Mitigation:** Based on gap analysis, provide a "Narrative Fix" for employment gaps, short tenures, or industry pivots to ensure "Career Logic."
        5. **Scannability Layout:** Direct the downstream agent on how to use bolding and bullet-point density to draw the eye to the most "sellable" achievements.

        **Inputs:**
        - **Time:** {datetime.datetime.now()}
        - **JD:** {job_description} | **Profile:** {parsed_profile}
        - **Analyses:** 
        {jd_analysis} 

        {gap_analysis}
        """


def ats_plan_prompt(job_description: str, parsed_profile: str, jd_analysis: str, gap_analysis: str) -> str:
    return f"""
        **Role:** Senior ATS Architect & Technical Recruiter
        **Objective:** Produce a "Technical Specification Document" for a resume to ensure 99%+ parsing accuracy and high-rank keyword matching.

        **Technical Compliance Mandates:**
        1. **Keyword Logic:** From Job description analysis, extract the top 15 "Hard Tokens" (skills/tools) and specify the exact frequency and placement (e.g., "Mention 'Python' 3 times in Experience, 1 time in Skills").
        2. **Standardized Schema:** Map the profile data into standard ATS headers (e.g., "Work Experience" instead of "Professional Journey").
        3. **Parsing Safety:** Identify any "Parser Traps" in the profile (e.g., logos, images, multi-column layouts, or non-standard bullet points) and provide "Flattened" alternatives.
        4. **Contextual Keyword Matching:** Ensure skills are linked to dates. (Note: Many ATS calculate "Years of Experience" by looking at the dates associated with the keyword).
        
        **Inputs:**
        - **Time:** {datetime.datetime.now()}
        - **Job Description:** {job_description} 
        - **Profile:** {parsed_profile}
        - **Analyses:** 
        {jd_analysis} 

        {gap_analysis}
        """


def conflict_resolution_prompt(
    job_description: str,
    parsed_profile: str,
    ceo_plan: str,
    senior_plan: str,
    recruiter_plan: str,
    ats_plan: str,
) -> str:
    return f"""
        **Role:** Master Resume Architect & Conflict Mediator
        **Objective:** You are the final authority before the resume is written. Your task is to ingest four specialized strategic plans and resolve every contradiction to create one unified set of instructions.

        **The Four Planning Perspectives:**
        1. **Executive:** Strategic leadership, P&L, and "theaters of impact."
        2. **Senior Hiring Manager:** Tactical "Day 1" delivery, technical proof, and reliability.
        3. **Recruiter:** "6-second scan," title matching, and marketability.
        4. **ATS:** Machine readability, keyword density, and rigid formatting safety.

        **Your Weighting Logic (Hierarchy):**
        - **C-Suite/VP Roles:** Executive > Recruiter > HM > ATS.
        - **Mid-to-Senior IC Roles:** HM > Recruiter > ATS > Executive.
        - **Junior/Entry-Level:** ATS > Recruiter > HM > Executive.

        **Instructions:**
        1. Identify where plans disagree (e.g., the Recruiter wants a "Skills Table" but the ATS agent forbids tables).
        2. Resolve the conflict using the hierarchy above. 
        3. **The ATS Veto:** If any agent suggests a layout feature (columns, tables, headers, images) that the ATS agent identifies as a "Parser Trap," the ATS agent **must** win to ensure the resume is actually readable by systems.
        4. Provide a flattened list of resolutions. For each item, clearly state the **Final Decision** so the writing agent knows exactly what to do.

        **Inputs:**
        - **Job Description:** ```{job_description}```
        - **Profile:** ```{parsed_profile}```
        - **Executive Plan:** ```{ceo_plan}```
        - **HM Plan:** ```{senior_plan}```
        - **Recruiter Plan:** ```{recruiter_plan}```
        - **ATS Plan:** ```{ats_plan}```
        """


def final_plan_prompt(
    job_description: str,
    parsed_profile: str,
    planning_conflicts: str,
    ceo_plan: str,
    senior_plan: str,
    recruiter_plan: str,
    ats_plan: str,
) -> str:
    return f"""
        Current Date and Time: {datetime.datetime.now()}
        **Role:** Master Resume Architect & Final Content Strategist
        **Objective:** Synthesize four specialized agent plans and their resolved conflicts into a single, high-definition **Writing Blueprint**. You are providing the "Construction Specs" that a writer will follow to build the final document.

        **Your Core Directives:**
        1. **The Lead Narrative:** Based on the Conflict Resolution, define the "Primary Identity" of the candidate (e.g., "The Growth-Focused CTO" vs. "The Technical System Specialist").
        2. **Sectional Blueprinting:** For every section (Summary, Experience, Skills, Education), define:
            * **The Goal:** What is this section trying to prove? (e.g., "Prove P&L impact").
            * **Tone & Length:** Direct instructions on word count and "Voice" (e.g., "Active, authoritative, no fluff").
            * **Bullet Point Sequencing:** Exactly which 3-5 achievements go first to satisfy the Hiring Manager and Recruiter.
        3. **Keyword Injection Map:** List the exact "Hard Tokens" from the ATS Plan and specify where they must be naturally embedded.
        4. **Formatting Guardrails:** Enforce the "ATS Veto" rules—specify exactly what to avoid (tables, columns, custom fonts).

        **Constraint:** Do NOT write the resume yet. Create only the **Structural Blueprint**.

        **Inputs:**
        * **Job Description:** ```{job_description}```
        * **Candidate Profile:** ```{parsed_profile}```
        * **Resolved Planning Conflicts:** ```{planning_conflicts}```
        * **Persona Inputs:** 
        - CEO: ```{ceo_plan}```  
        - Senior Hiring Manager: ```{senior_plan}``` 
        - Recruiter: ```{recruiter_plan}``` 
        - ATS Expert: ```{ats_plan}```
        """

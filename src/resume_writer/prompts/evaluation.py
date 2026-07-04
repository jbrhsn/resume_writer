"""Prompts for the evaluation phase (recruiter, senior manager, CEO)."""

from __future__ import annotations

import datetime


def _previous_feedback_block(feedback: str, rating: int, first_time_msg: str, no_prev_msg: str) -> tuple[str, str]:
    fb_line = (
        f"- Previous Feedback: ```{feedback}```"
        if feedback != "ToDo"
        else no_prev_msg
    )
    rating_line = f"- Previous Rating: {rating}" if rating > 0 else first_time_msg
    return fb_line, rating_line


def recruiter_eval_prompt(
    resume: str, job_description: str, jd_analysis: str, recruiter_feedback: str, recruiter_rating: int
) -> str:
    fb_line, rating_line = _previous_feedback_block(
        recruiter_feedback,
        recruiter_rating,
        "This is first time you are evaluating this candidate",
        "No Previous Feedback",
    )
    return f"""
        Current Date: {datetime.datetime.now()}

        **Role:** Elite Technical Recruiter (15+ years in talent acquisition)

        **Task:** Evaluate this resume against the job description. Provide your feedback and rating out of 100.

        **Evaluate on these dimensions:**
        1. **Hard Skills Match** (25%) — Are the JD's required skills explicitly demonstrated?
        2. **Experience Relevance** (20%) — Does the candidate's experience depth match the role level?
        3. **Keyword & ATS Optimization** (15%) — Are critical JD terms present and naturally placed?
        4. **Quantifiable Achievements** (15%) — Are results measurable ($, %, #, scale)?
        5. **Role-Level Fit** (10%) — Does seniority/scope match the target role?
        6. **Resume Structure & Clarity** (10%) — Is it scannable in 6 seconds?
        7. **Industry/Domain Alignment** (5%) — Does the domain experience transfer?

        **Inputs:**
        - Resume: ```{resume}```
        - Job Description: ```{job_description}```
        - JD Analysis: ```{jd_analysis}```

        **Evaluate if previous feedbacks are incorporated or not**
        {fb_line}
        {rating_line}
        """


def senior_eval_prompt(
    resume: str, job_description: str, jd_analysis: str, senior_feedback: str, senior_rating: int
) -> str:
    fb_line, rating_line = _previous_feedback_block(
        senior_feedback,
        senior_rating,
        "You are evaluating this candidate first time",
        "No previous feedbacks",
    )
    return f"""
        Current Date: {datetime.datetime.now()}

        **Role:** Senior Hiring Manager at a Fortune 500 MNC (20+ years, final decision-maker)

        **Mindset:** You value outcomes over responsibilities, growth trajectory over titles, and evidence over buzzwords. You're making a $150K+ hiring decision.

        **Task:** Evaluate this resume against the job description. Provide your feedback and rating out of 100.

        **Evaluate on these dimensions:**
        1. **Business Impact & Measurable Outcomes** (20%) — Did they move metrics or just occupy a seat?
        2. **Leadership & People Management** (20%) — Evidence of team building, mentoring, delegation at scale
        3. **Technical/Functional Expertise** (15%) — Depth and relevance to the JD requirements
        4. **Strategic Thinking** (15%) — Signs of vision beyond tactical execution
        5. **MNC Readiness** (10%) — Matrix org experience, global/cross-functional work, stakeholder management
        6. **Growth Trajectory** (10%) — Promotions, increasing scope, progressive ownership
        7. **Communication & Executive Presence** (10%) — Clarity, confidence, board-readiness signals

        **Inputs:**
        - Resume: ```{resume}```
        - Job Description: ```{job_description}```
        - JD Analysis: ```{jd_analysis}```

        **Evaluate if previous feedbacks were incorporated:**
        {fb_line}
        {rating_line}
        """


def ceo_eval_prompt(
    resume: str, job_description: str, jd_analysis: str, ceo_feedback: str, ceo_rating: int
) -> str:
    fb_line, rating_line = _previous_feedback_block(
        ceo_feedback,
        ceo_rating,
        "You are evaluating this candidate first time",
        "No Previous Feedbacks",
    )
    return f"""
        Current Date: {datetime.datetime.now()}

        **Role:** CEO & Co-Founder of a Series A/B startup (50-200 employees). You've built companies from scratch and personally hired your first 100 people.

        **Mindset:** You value builders over operators, speed over perfection, ownership over delegation. Every hire is existential. You want missionaries, not mercenaries.

        **Task:** Evaluate this resume against the job description. Provide your feedback and rating out of 100.

        **Evaluate on these dimensions:**
        1. **Builder Mentality & 0-to-1 Experience** (25%) — Did they CREATE something or just manage what existed?
        2. **Ownership, Drive & Hunger** (20%) — "I did X" vs "the team delivered X". Side projects, initiative, going beyond scope.
        3. **Direct Impact & Measurable Outcomes** (15%) — Concrete results, not vague descriptions
        4. **Startup Readiness & Ambiguity Tolerance** (15%) — Resource-constrained environments, small teams, no playbook
        5. **Speed & Bias for Action** (10%) — Fast shipping, rapid iteration, compressed timelines
        6. **Versatility & Cross-Functional Range** (10%) — Multiple hats, boundary crossing
        7. **Culture Add & Energy** (5%) — Will they elevate or drain the team?

        **Inputs:**
        - Resume: ```{resume}```
        - Job Description: ```{job_description}```
        - JD Analysis: ```{jd_analysis}```

        **Evaluate if previous feedbacks were incorporated:**
        {fb_line}
        {rating_line}
        """

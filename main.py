from IPython.display import display, Markdown, Image
from dotenv import load_dotenv
import datetime, time
import os

load_dotenv(override=True)

from typing import List, Optional, Annotated
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel, Field
import langsmith

def read_file(path):
    """Reads the file from the given path and returns the text"""
    file = open(path,'r')

    text = file.read()

    file.close()

    return text

class ResumeWriter:
    def __init__(self):
        ## Models configuration for nodes
        planning_model = 'google/gemini-2.5-flash-lite'
        writing_model = 'openai/gpt-oss-120b'
        evaluation_model = 'x-ai/grok-4.1-fast'
        analysis_model = 'x-ai/grok-4.1-fast'

        self.jd_analysis_model = analysis_model
        self.profile_parsing_model = analysis_model
        self.gap_analysis_model = analysis_model

        self.ceo_planner_model = planning_model
        self.senior_planner_model = planning_model
        self.recruiter_planner_model = planning_model
        self.ats_planner_model = planning_model
        self.conflict_analysis_model = planning_model
        self.final_planner_model = planning_model

        self.initial_resume_writer = writing_model

        self.ceo_feedback_model = evaluation_model
        self.senior_feedback_model = evaluation_model
        self.recruiter_feedback_model = evaluation_model
        self.ats_feedback_model = evaluation_model

        self.resume_editor_model = writing_model

        ## Building Graph
        builder = StateGraph(self.ResumeWriterState)

        builder.add_node('analyze_jd',self.job_description_analysis)
        builder.add_node('parse_profile',self.profile_parsing)
        builder.add_node('gap_analysis',self.analyzing_gaps)
        builder.add_node('plan_ceo',self.plan_by_ceo)
        builder.add_node('plan_senior',self.plan_by_senior)
        builder.add_node('plan_recruiter',self.plan_by_recruiter)
        builder.add_node('plan_ats',self.plan_by_ats_expert)
        builder.add_node('plan_conflict_resolution',self.plan_conflict_resolving)
        builder.add_node('final_plan',self.final_plan_creation)
        builder.add_node('initial_write',self.initial_resume_write)
        builder.add_node('evaluate_recruiter',self.recruiter_evaluator)
        builder.add_node('evaluate_senior',self.senior_evaluator)
        builder.add_node('evaluate_ceo',self.ceo_evaluator)
        builder.add_node('edit_resume',self.edit_resume)

        builder.add_edge(START, 'analyze_jd')
        builder.add_edge(START,'parse_profile')
        builder.add_edge('parse_profile','gap_analysis')
        builder.add_edge('analyze_jd','gap_analysis')
        builder.add_edge('gap_analysis','plan_senior')
        builder.add_edge('gap_analysis','plan_ceo')
        builder.add_edge('gap_analysis','plan_recruiter')
        builder.add_edge('gap_analysis','plan_ats')
        builder.add_edge('plan_ceo','plan_conflict_resolution')
        builder.add_edge('plan_recruiter','plan_conflict_resolution')
        builder.add_edge('plan_senior','plan_conflict_resolution')
        builder.add_edge('plan_ats','plan_conflict_resolution')
        builder.add_edge('plan_conflict_resolution', 'final_plan')
        builder.add_edge('final_plan','initial_write')
        builder.add_edge('initial_write','evaluate_recruiter')
        builder.add_edge('initial_write','evaluate_senior')
        builder.add_edge('initial_write','evaluate_ceo')
        builder.add_edge('evaluate_recruiter','edit_resume')
        builder.add_edge('evaluate_senior','edit_resume')
        builder.add_edge('evaluate_ceo','edit_resume')

        builder.add_conditional_edges('edit_resume',self.route_to_end,{
            'ceo':'evaluate_ceo',
            'senior':'evaluate_senior',
            'recruiter':'evaluate_recruiter',
            'end':END
        })

        self.graph = builder.compile()

    ## State class definition
    class ResumeWriterState(BaseModel):
        job_description: str = Field(description='The job description input by candidate')
        profile: str = Field(description='The complete profile input by candidate')

        jd_analysis: str = Field(description='The Job Description Analysis Result for hard skills, soft skills, hidden requirements, action verbs and company culture signals', default='ToDo')
        parsed_profile: str = Field(description='The Parsed profile for the resume including all the important points', default='ToDo')
        gap_analysis: str = Field(description='The result of gap analysis between parsed profile and job description', default='ToDo')

        ceo_plan: str = Field(description='The plan for resume creation from CEO',default='ToDo')
        senior_plan: str = Field(description='The plan for resume creation from Senior Manager',default='ToDo')
        recruiter_plan: str = Field(description='The plan for resume creation from Recruiter',default='ToDo')
        ats_plan: str = Field(description='The plan for resume creation from ATS expert',default='ToDo')
        planning_conflicts: str = Field(description='The conflicts and resolutions in planning',default='ToDo')
        final_plan: str = Field(description='Final plan for writing the resume', default='ToDo')

        resume: str = Field(description='The resume text prepared in Markdown format',default='ToDo')

        recruiter_feedback: str = Field(description='The feedback from recruiter after resume evaluation',default='ToDo')
        senior_feedback: str = Field(description='The feedback from senior after resume evaluation',default='ToDo')
        ceo_feedback: str = Field(description='The feedback from ceo of startup after resume evaluation',default='ToDo')
        recruiter_rating: int = Field(description='The rating of resume from recruiter out of 100',default=0)
        senior_rating: int = Field(description='The rating of resume from senior manager (MNC) out of 100',default=0)
        ceo_rating: int = Field(description='The rating of resume from ceo out of 100',default=0)

        editing_cycles: int = Field(description='How many resume refining cycles are gone',default=0)
        
    ## Structured Outputs Class Definintion
    class JDAnalysis(BaseModel):
        hard_skills: List[str] = Field(description='List of all the must have skills according to the job description', default=[])
        soft_skills: List[str] = Field(description='List of all the soft skills according to job description', default=[])
        hidden_requirements: List[str] = Field(description='List of all implicit/hidden requirements according to job description', default=[])
        action_verbs: List[str] = Field(description='List of all the action verbs to use in resume according to job description', default=[])
        company_culture_signals: List[str] = Field(description='List of the company culture signals according to job description', default=[])

    class ParsedProfile(BaseModel):
        personal_details: List[str] = Field(description='List of all personal details including name and contact related points from the profile',default=[])
        work_experience: List[str] = Field(description='List of all work experience related points from the profile',default=[])
        skills: List[str] = Field(description='List of all skills related points from the profile',default=[])
        education: List[str] = Field(description='List of all education related points from the profile',default=[])
        certifications: List[str] = Field(description='List of certifications experience related points from the profile',default=[])
        projects: List[str] = Field(description='List of all projects related points from the profile',default=[])
        achievements: List[str] = Field(description='List of all achievements related points from the profile',default=[])

    class GapAnalysis(BaseModel):
        strong_matches: List[str] = Field(description='List of all strong matches between the profile and job description',default=[])
        partial_matches: List[str] = Field(description='List of all partial matches to reframe between the profile and job description',default=[])
        gaps: List[str] = Field(description='List of gaps to address strategically between the profile and job description',default=[])
        irrelevant: List[str] = Field(description='List of irrelevant experience to deprioritize between the profile and job description',default=[])

    class ResumePlan(BaseModel):
        must_includes: List[str] = Field(description='List of all points that must be included in the resume',default=[])
        nice_to_have: List[str] = Field(description='List of all points that is nice to have in the resume',default=[])
        irrelevant: List[str] = Field(description='List of all points that should not be in the resume',default=[])

    class PlanConflicts(BaseModel):
        major_conflicts: List[str] = Field(description='List of the major conflicting points with resolution', default=[])
        minor_conflicts: List[str] = Field(description='List of the minor conflicting points with resolution', default=[])
        strong_aligned_points: List[str] = Field(description='List of strongly aligned points', default=[])

    class FinalResumePlan(BaseModel):
        sections: List[str] = Field(description='List of all sections to be included in the resume',default=[])
        sections_and_points: List[List[str]] = Field(description='List of List of all points that must be included in each section in order',default=[])
        must_includes: List[str] = Field(description='List of all points that is must to have in the resume',default=[])
        nice_to_have: List[str] = Field(description='List of all points that is nice to have to have in the resume',default=[])
        irrelevant: List[str] = Field(description='List of all points that should not be in the resume',default=[])
        additional_info: List[str] = Field(description='List of all additional instructions/points for creating the resume',default=[])

    class Feedback(BaseModel):
        best_things: List[str] = Field(description='List of best things in the resume up to 5', default=[])
        critical_changes: List[str] = Field(description='List of critical flaws/gaps in the resume up to 5', default=[])
        additional_improvements: List[str] = Field(description='List of nice to have improvements in the resume up to 5', default=[])
        rating: int = Field(description='Rating of the resume out of 100', default=0)

    ## Tools Definitions
    ### None applicable as of now

    ## Nodes Definitions
    def job_description_analysis(self,state:ResumeWriterState) -> ResumeWriterState:
        """This node will analyze the given job description to find hard skills, soft skills, action verbs, hidden requirements, etc"""
        print("Resume Writer: Analyzing the Job Description Provided")

        llm = self.get_llm_orouter(self.jd_analysis_model)
        st_llm = llm.with_structured_output(self.JDAnalysis)

        prompt = f"""**Role:** Technical Recruiter & JD Analyst
        **Task:** Deconstruct this JD into a structured Requirement Schema.

        **Extract:**
        1. **Hard Skills:** Split "Required" vs "Preferred." Include YoE if mentioned.
        2. **Soft Skills:** Core interpersonal traits.
        3. **Implicit Requirements:** Unstated but implied.
        4. **Cultural Signals:** Company values/culture cues.
        5. **Action Verbs:** Primary verbs defining day-to-day work.

        **JD:**
        ```{state.job_description}```
        """

        response = self.safe_invoke(st_llm,prompt)

        jd_analysis = f"""
---
### JOB DESCRIPTION ANALYSIS RESULT

#### HARD SKILLS 
{self.format_list(response.hard_skills)}

#### SOFT SKILLS 
{self.format_list(response.soft_skills)}

#### IMPLICIT/HIDDEN REQUIREMENTS
{self.format_list(response.hidden_requirements)}

#### ACTION VERBS TO USE
{self.format_list(response.action_verbs)}

#### COMPANY CULTURE SIGNALS
{self.format_list(response.company_culture_signals)}

---
        """

        return {"jd_analysis" : jd_analysis}
    
    def profile_parsing(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will parse the given profile for the points to include in resume according to JD"""
        print("Resume Writer: Analyzing profile to get points for resume")

        llm = self.get_llm_orouter(self.profile_parsing_model)
        st_llm = llm.with_structured_output(self.ParsedProfile)

        prompt = f"""
                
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
        **Job Description:** ```{state.job_description}```
        **Profile:** ```{state.profile}```
        """

        response = self.safe_invoke(st_llm,prompt)

        parsed_profile = f"""
---
### Refined Profile of Candidate

#### Personal Details
{self.format_list(response.personal_details)}

#### Work Experience
{self.format_list(response.work_experience)}

#### Skills
{self.format_list(response.skills)}

#### Education
{self.format_list(response.education)}

#### Certifications
{self.format_list(response.certifications)}

#### Projects
{self.format_list(response.projects)}

#### Achievements
{self.format_list(response.achievements)}

---
        """

        return {"parsed_profile": parsed_profile}

    def analyzing_gaps(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will analyze the parsed profile with job description to identify the strengths and weaknesses"""
        print("Resume Writer: Analyzing parsed profile with Job Description")
        llm = self.get_llm_orouter(self.gap_analysis_model)

        st_llm = llm.with_structured_output(self.GapAnalysis)

        prompt = f"""
        **Role:** Senior Executive Talent Strategist
        **Objective:** Perform a cross-gap analysis between a Candidate Profile and a Job Description to create a "Strategic Match Map."

        **Instructions:**
        1. **Direct Hits (Strong Matches):** Identify areas where the candidate exceeds or perfectly meets requirements. Note the specific "Proof Points" from the profile.
        2. **Transferable Skills (Partial Matches):** Identify adjacent skills. *Logic:* If the JD asks for [Skill A] and the candidate has [Skill B], explain the technical bridge between them.
        3. **Critical Gaps:** Identify missing "Must-Haves." Suggest a strategy to mitigate this (e.g., "Highlight fast learning in similar tools").
        4. **Noise Reduction:** Identify high-level experience in the profile that is irrelevant to this role and should be deprioritized.

        **Output Format:** A **Match-Gap Matrix** table with columns: [Category, Requirement, Candidate Evidence, Strategy/Action].

        **Current Time:** {datetime.datetime.now()}
        **JD Data:** ```{state.job_description}```
        **Candidate Data:** ```{state.parsed_profile}```
        """

        response = self.safe_invoke(st_llm,prompt)

        gap_analysis = f"""
---
### Profile vs Job Description Analysis

#### Strong Matches
{self.format_list(response.strong_matches)}

#### Partial Matches
{self.format_list(response.partial_matches)}

#### Gaps to address strategically
{self.format_list(response.gaps)}

#### Irrelevant Experience
{self.format_list(response.irrelevant)}

---
        """

        return {'gap_analysis' : gap_analysis}
    
    def plan_by_ceo(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will prepare a plan to write the resume from a CEO perspective"""
        print("Resume Writer: Asking a plan from CEO")

        llm = self.get_llm_orouter(self.ceo_planner_model)

        st_llm = llm.with_structured_output(self.ResumePlan)

        prompt = f"""
        **Role:** Executive Brand Architect & C-Suite Career Strategist
        **Objective:** Architect a high-level Resume Strategy Plan that positions the candidate as a "Solution" to the company's "Strategic Challenges."

        **Strategic Framework:**
        1. **The Core Narrative:** Define the 2-3 "Win Themes" (e.g., "The Digital Transformation Specialist" or "The Scale-up Architect").
        2. **Executive Presence Strategy:** How will we demonstrate P&L ownership and board-level influence?
        3. **Gap Translation:** Instead of hiding gaps, reframe them as "Strategic Agility" (e.g., if they lack a specific industry, frame them as a "Fresh Perspective disruptor").
        4. **Impact Weighting:** Prioritize 10-year outcomes over 2-year tasks. Focus on $ amounts, % growth, and organizational shifts.

        **Inputs:**
        - **Time:** {datetime.datetime.now()}
        - **JD:** {state.job_description}
        - **Profile:** {state.parsed_profile}
        - **Analysis Files:** 
        {state.jd_analysis}

        {state.gap_analysis}
        """

        response = self.safe_invoke(st_llm,prompt)

        ceo_plan = f"""
---
### Resume creation plan from CEO

#### Must have points
{self.format_list(response.must_includes)}

#### Nice to have points
{self.format_list(response.nice_to_have)}

#### Irrelevant points
{self.format_list(response.irrelevant)}

---
        """


        return {
            "ceo_plan" : ceo_plan
        }

    def plan_by_senior(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will provide a resume creation plan from a Senior Manager PoV"""
        print("Resume Writer: Asking plan from Senior")

        llm = self.get_llm_orouter(self.senior_planner_model)

        st_llm = llm.with_structured_output(self.ResumePlan)

        prompt = f"""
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
        - **JD:** {state.job_description}
        - **Profile:** {state.parsed_profile}
        - **Analyses:** 
        {state.jd_analysis} 

        {state.gap_analysis}
        """

        response = self.safe_invoke(st_llm,prompt)

        plan = f"""
---
### Resume creation plan from Senior Manager

#### Must have points
{self.format_list(response.must_includes)}

#### Nice to have points
{self.format_list(response.nice_to_have)}

#### Irrelevant points
{self.format_list(response.irrelevant)}

---
        """

        return {
            "senior_plan" : plan
        }

    def plan_by_recruiter(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will prepare the plan from a recruiter perspective"""
        print("Resume Writer: Asking plan from Recruiter")

        llm = self.get_llm_orouter(self.recruiter_planner_model)

        st_llm = llm.with_structured_output(self.ResumePlan)

        prompt = f"""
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
        - **JD:** {state.job_description} | **Profile:** {state.parsed_profile}
        - **Analyses:** 
        {state.jd_analysis} 

        {state.gap_analysis}
        """

        response = self.safe_invoke(st_llm,prompt)

        plan = f"""
---
### Resume creation plan from Recruiter

#### Must have points
{self.format_list(response.must_includes)}

#### Nice to have points
{self.format_list(response.nice_to_have)}

#### Irrelevant points
{self.format_list(response.irrelevant)}

---
        """


        return {
            "recruiter_plan" : plan
        }
    
    def plan_by_ats_expert(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will prepare the plan from a ATS Expert perspective"""
        print("Resume Writer: Asking plan from ATS Expert")

        llm = self.get_llm_orouter(self.ats_planner_model)

        st_llm = llm.with_structured_output(self.ResumePlan)

        prompt = f"""
        **Role:** Senior ATS Architect & Technical Recruiter
        **Objective:** Produce a "Technical Specification Document" for a resume to ensure 99%+ parsing accuracy and high-rank keyword matching.

        **Technical Compliance Mandates:**
        1. **Keyword Logic:** From Job description analysis, extract the top 15 "Hard Tokens" (skills/tools) and specify the exact frequency and placement (e.g., "Mention 'Python' 3 times in Experience, 1 time in Skills").
        2. **Standardized Schema:** Map the profile data into standard ATS headers (e.g., "Work Experience" instead of "Professional Journey").
        3. **Parsing Safety:** Identify any "Parser Traps" in the profile (e.g., logos, images, multi-column layouts, or non-standard bullet points) and provide "Flattened" alternatives.
        4. **Contextual Keyword Matching:** Ensure skills are linked to dates. (Note: Many ATS calculate "Years of Experience" by looking at the dates associated with the keyword).
        
        **Inputs:**
        - **Time:** {datetime.datetime.now()}
        - **Job Description:** {state.job_description} 
        - **Profile:** {state.parsed_profile}
        - **Analyses:** 
        {state.jd_analysis} 

        {state.gap_analysis}
        """

        response = self.safe_invoke(st_llm,prompt)

        plan = f"""
---
### Resume creation plan from ATS Expert

#### Must have points
{self.format_list(response.must_includes)}

#### Nice to have points
{self.format_list(response.nice_to_have)}

#### Irrelevant points
{self.format_list(response.irrelevant)}

---
        """

        return {
            "ats_plan" : plan
        }

    def plan_conflict_resolving(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will analyze all the plans and prepare a conflicts and resolution reports"""
        print("Resume Writer: Analyzing plans for conflicts")

        llm = self.get_llm_orouter(self.conflict_analysis_model)

        st_llm = llm.with_structured_output(self.PlanConflicts)

        prompt = f"""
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
        - **Job Description:** ```{state.job_description}```
        - **Profile:** ```{state.parsed_profile}```
        - **Executive Plan:** ```{state.ceo_plan}```
        - **HM Plan:** ```{state.senior_plan}```
        - **Recruiter Plan:** ```{state.recruiter_plan}```
        - **ATS Plan:** ```{state.ats_plan}```
        """

        response = self.safe_invoke(st_llm,prompt)

        planning_conflicts = f"""
---
### Conflict Resolution in Planning

#### Major conflicts and resolution
{self.format_list(response.major_conflicts)}

#### Minor conflicts and resolution
{self.format_list(response.minor_conflicts)}

#### Major points where all aligned
{self.format_list(response.strong_aligned_points)}

---
        """


        return {
            "planning_conflicts" : planning_conflicts
        }

    def final_plan_creation(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will consolidate all plans and conflict resolutions to a single plan"""
        print("Resume Writer: Preparing the final plan")

        llm = self.get_llm_orouter(self.final_planner_model)

        st_llm = llm.with_structured_output(self.FinalResumePlan)

        prompt = f"""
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
        * **Job Description:** ```{state.job_description}```
        * **Candidate Profile:** ```{state.parsed_profile}```
        * **Resolved Planning Conflicts:** ```{state.planning_conflicts}```
        * **Persona Inputs:** 
        - CEO: ```{state.ceo_plan}```  
        - Senior Hiring Manager: ```{state.senior_plan}``` 
        - Recruiter: ```{state.recruiter_plan}``` 
        - ATS Expert: ```{state.ats_plan}```
        """

        response = self.safe_invoke(st_llm,prompt)

        sections = response.sections
        section_points = response.sections_and_points

        temp = ''

        if len(sections) != len(section_points):
            print(f"WARNING: sections({len(sections)}) != points({len(section_points)})")

        for section, points in zip(sections, section_points):
            temp += f"""
        ** {section}
        {self.format_list(points)}

            """

        plan = f"""
---
### Plan for Resume

#### Sections and points
{temp}

#### Must Haves
{self.format_list(response.must_includes)}

#### Nice to haves
{self.format_list(response.nice_to_have)}

#### Irrelevant
{self.format_list(response.irrelevant)}

#### Additional Points
{self.format_list(response.additional_info)}
---
        """


        return {
            "final_plan" : plan
        }

    def initial_resume_write(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will draft the first version of the resume"""
        print("Resume Writer: Writing the resume")

        llm = self.get_llm_orouter(self.initial_resume_writer)

        st_llm = llm

        prompt = f"""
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
        - Profile Data: ```{state.parsed_profile}```
        - Target JD: ```{state.job_description}```
        - Construction Plan: ```{state.final_plan}```
        - JD Analysis: ```{state.jd_analysis}```
        - Gap Analysis: ```{state.gap_analysis}```
        - Complete Profile: ```{state.profile}```

        Output Requirement:
        Provide ONLY the final resume in Markdown format. Do not include any introductory text, meta-comments, or "Here is your resume" messages.
        """

        response = self.safe_invoke(st_llm,prompt)

        resume = response.content

        return {
            "resume" : resume
        } 

    ### Evaluation router node (in progress)
    def route_to_end(self, state:ResumeWriterState) -> str:
        """NOde to route the flow into feedback loop or end"""
        print(f"Resume Writer: Routing to feedback loop")
        next_steps = []


        print(f"- Recruiter: {state.recruiter_rating}, Senior: {state.senior_rating}, CEO: {state.ceo_rating}")

        if state.editing_cycles >= 3:
            print("- Ending the flow because three edits already done")
            return ['end']
        else:
            if state.ceo_rating < 80:
                next_steps.append('ceo')

            if state.senior_rating < 80:
                next_steps.append('senior')

            if state.recruiter_rating < 85:
                next_steps.append('recruiter')

            if len(next_steps) == 0:
                next_steps = ['end']

        print(f"Next steps: {next_steps}")
        return next_steps
        
    ### Resume evaluator: High value recruiter
    def recruiter_evaluator(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will evaluate the resume from recruiter point of view and returns feedback"""
        print(f"Resume Writer: Evaluation being done by Recruiter")

        prompt = f"""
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
        - Resume: ```{state.resume}```
        - Job Description: ```{state.job_description}```
        - JD Analysis: ```{state.jd_analysis}```

        **Evaluate if previous feedbacks are incorporated or not**
        {f'- Previous Feedback: ```{state.recruiter_feedback}```' if state.recruiter_feedback != 'ToDo' else 'No Previous Feedback'}
        {f'- Previous Rating: {state.recruiter_rating}' if state.recruiter_rating > 0 else 'This is first time you are evaluating this candidate'}
        """

        llm = self.get_llm_orouter(self.recruiter_feedback_model)
        st_llm = llm.with_structured_output(self.Feedback)

        response = self.safe_invoke(st_llm,prompt)

        rating = response.rating

        feedback = f"""
---
## Feedback from recruiter
### Best things already have:
{self.format_list(response.best_things)}

### Critical Changes we need to do:
{self.format_list(response.critical_changes)}

### Additional nice to have:
{self.format_list(response.additional_improvements)}

### Rating of the resume:
{rating}
---
        """

        return {
            "recruiter_feedback": feedback,
            "recruiter_rating" : rating
        }
        
    ### Resume evaluator: Senior Manager in MNC
    def senior_evaluator(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will evaluate the resume from Senior manager point of view and returns feedback"""
        print(f"Resume Writer: Evaluation being done by Senior Mananger (MNC)")

        prompt = f"""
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
        - Resume: ```{state.resume}```
        - Job Description: ```{state.job_description}```
        - JD Analysis: ```{state.jd_analysis}```

        **Evaluate if previous feedbacks were incorporated:**
        {f'- Previous Feedback: ```{state.senior_feedback}```' if state.senior_feedback != 'ToDo' else 'No previous feedbacks'}
        {f'- Previous Rating: {state.senior_rating}' if state.senior_rating > 0 else 'You are evaluating this candidate first time'}
        """

        llm = self.get_llm_orouter(self.senior_feedback_model)
        st_llm = llm.with_structured_output(self.Feedback)

        response = self.safe_invoke(st_llm,prompt)

        rating = response.rating

        feedback = f"""
---
## Feedback from Senior Manager
### Best things already have:
{self.format_list(response.best_things)}

### Critical Changes we need to do:
{self.format_list(response.critical_changes)}

### Additional nice to have:
{self.format_list(response.additional_improvements)}

### Rating of the resume:
{rating}
---
        """

        return {
            "senior_feedback": feedback,
            "senior_rating" : rating
        }

    ### Resume evaluator: CEO of a startup (to do)
    def ceo_evaluator(self,state:ResumeWriterState) -> ResumeWriterState:
        """This node will evaluate the resume from ceo point of view and returns feedback"""
        print(f"Resume Writer: Evaluation being done by CEO of startup")

        
        prompt = f"""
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
        - Resume: ```{state.resume}```
        - Job Description: ```{state.job_description}```
        - JD Analysis: ```{state.jd_analysis}```

        **Evaluate if previous feedbacks were incorporated:**
        {f'- Previous Feedback: ```{state.ceo_feedback}```' if state.ceo_feedback != 'ToDo' else 'No Previous Feedbacks'}
        {f'- Previous Rating: {state.ceo_rating}' if state.ceo_rating > 0 else 'You are evaluating this candidate first time'}
        """

        llm = self.get_llm_orouter(self.ceo_feedback_model)
        st_llm = llm.with_structured_output(self.Feedback)

        response = self.safe_invoke(st_llm,prompt)

        rating = response.rating

        feedback = f"""
---
## Feedback from CEO
### Best things already have:
{self.format_list(response.best_things)}

### Critical Changes we need to do:
{self.format_list(response.critical_changes)}

### Additional nice to have:
{self.format_list(response.additional_improvements)}

### Rating of the resume:
{rating}
---
        """

        return {
            "ceo_feedback": feedback,
            "ceo_rating" : rating
        }

    ### Resume editor according to feedback
    def edit_resume(self, state:ResumeWriterState) -> ResumeWriterState:
        """This node will edit resume according to feedback"""
        print(f"Resume Writer: Editing the resume according to feedback")

        prompt = f"""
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
        {state.resume}


        **Profile (source of truth):**
        {state.parsed_profile}


        **Job Description:**
        {state.job_description}


        **Recruiter Feedback:**
        {state.recruiter_feedback}


        **Senior Manager Feedback:**
        {state.senior_feedback}


        **CEO Feedback:**
        {state.ceo_feedback}

        **Complete Profile**
        {state.profile}

        **JD Analysis:**
        {state.jd_analysis}


        **Gap Analysis:**
        {state.gap_analysis}
        """

            
        llm = self.get_llm_orouter(self.resume_editor_model)

        response = self.safe_invoke(llm,prompt)

        return {"resume" : response.content, "editing_cycles": state.editing_cycles + 1}


    ## Utility Funcitons
    def display_graph(self):
        # Generate the graph as a PNG and display it
        try:
            display(Image(self.graph.get_graph().draw_mermaid_png()))
        except Exception:
            # This may require some extra dependencies like pygraphviz or mermaid-python
            print("Could not display the graph image.")  

    def get_llm_orouter(self, model="openai/gpt-oss-20b", temperature=0.7,max_tokens=10000):
        return ChatOpenAI(
            model=model,
            base_url=os.getenv("OPENROUTER_URL"),
            api_key=os.getenv("OPENROUTER_KEY"),
            temperature=temperature,
            default_headers={
                "HTTP-Referer": "http://localhost",
                "X-Title": "Agentic Writing System"
            },
            max_tokens=max_tokens
        )

    def safe_invoke(self,llm, prompt, max_retries=2):
        for i in range(max_retries):
            try: 
                return llm.invoke(prompt)
            except Exception as e:
                wait_time = (2 ** i)  # Waits 1s, 2s, 4s...
                print(f"Error: {e}. Retrying in {wait_time}s...")
                time.sleep(wait_time)
        raise Exception('The llm call did not go through')

    def format_list(self,items):
        if not items:
            return "None found."
        return '- ' + '\n- '.join(items)    

    def invoke(self, profile, job_description):
        state = {
            'profile' : profile,
            'job_description' : job_description
        }

        response = self.graph.invoke(state)

        return response['resume']
    
profile_path = 'artifacts/profile.md'
job_description_path = 'artifacts/job_description.md'
resume_output_path = 'artifacts/outputs/resume_output.md'

profile = read_file(profile_path)
jd = read_file(job_description_path)

agent = ResumeWriter()

resume = agent.invoke(profile,jd)

with open(resume_output_path,'w') as file:
    file.write(resume)
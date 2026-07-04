"""Configuration: model assignments, default I/O paths, and LLM tunables.

Environment variables are loaded here (via python-dotenv) so importing this
module is enough to make ``OPENROUTER_KEY`` / ``OPENROUTER_URL`` available.
Model IDs and paths may be overridden via environment variables.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv(override=True)


# --- Model identifiers (per task class) -----------------------------------
# Overridable via env, e.g. RW_PLANNING_MODEL, RW_WRITING_MODEL, etc.
PLANNING_MODEL = os.getenv("RW_PLANNING_MODEL", "google/gemini-3.5-flash")
WRITING_MODEL = os.getenv("RW_WRITING_MODEL", "google/gemini-3.5-flash")
EVALUATION_MODEL = os.getenv("RW_EVALUATION_MODEL", "google/gemini-3.5-flash")
ANALYSIS_MODEL = os.getenv("RW_ANALYSIS_MODEL", "google/gemini-3.5-flash")
LATEX_MODEL = os.getenv("RW_LATEX_MODEL", "google/gemini-3.5-flash")


@dataclass(frozen=True)
class ModelConfig:
    """Per-node model assignments.

    Grouped by task class but exposed per node so individual nodes can be
    retargeted without touching the others.
    """

    jd_analysis: str = ANALYSIS_MODEL
    profile_parsing: str = ANALYSIS_MODEL
    gap_analysis: str = ANALYSIS_MODEL

    ceo_planner: str = PLANNING_MODEL
    senior_planner: str = PLANNING_MODEL
    recruiter_planner: str = PLANNING_MODEL
    ats_planner: str = PLANNING_MODEL
    conflict_analysis: str = PLANNING_MODEL
    final_planner: str = PLANNING_MODEL

    initial_writer: str = WRITING_MODEL
    resume_editor: str = WRITING_MODEL

    latex_writer: str = LATEX_MODEL

    ceo_feedback: str = EVALUATION_MODEL
    senior_feedback: str = EVALUATION_MODEL
    recruiter_feedback: str = EVALUATION_MODEL
    ats_feedback: str = EVALUATION_MODEL


# --- LLM client tunables ---------------------------------------------------
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 10000
DEFAULT_MAX_ATTEMPTS = 3

OPENROUTER_URL_ENV = "OPENROUTER_URL"
OPENROUTER_KEY_ENV = "OPENROUTER_KEY"


# --- Score gates (used by route_to_end) ------------------------------------
CEO_SCORE_THRESHOLD = 80
SENIOR_SCORE_THRESHOLD = 80
RECRUITER_SCORE_THRESHOLD = 85
MAX_EDITING_CYCLES = 3


# --- Default I/O paths (relative to CWD) -----------------------------------
DEFAULT_PROFILE_PATH = os.getenv("RW_PROFILE_PATH", "artifacts/profile.md")
DEFAULT_JD_PATH = os.getenv("RW_JD_PATH", "artifacts/job_description.md")
DEFAULT_OUTPUT_PATH = os.getenv(
    "RW_OUTPUT_PATH", "artifacts/outputs/resume_output.md"
)

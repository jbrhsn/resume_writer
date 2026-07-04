"""Export helper: LaTeX generation from an approved Markdown resume.

This is intentionally a plain function (not a graph node). It runs *after* the
LangGraph council loop finishes, so it stays out of ``ResumeWriterState`` and
the byte-parity graph tests.
"""

from __future__ import annotations

from ..prompts.export import md_to_latex_prompt
from .deps import NodeDeps


def generate_latex(markdown_resume: str, deps: NodeDeps, jd_analysis: str = "") -> str:
    """Convert an approved Markdown resume into a compilable LaTeX document."""
    llm = deps.get_llm(deps.models.latex_writer)
    prompt = md_to_latex_prompt(markdown_resume, jd_analysis)
    response = deps.safe_invoke(llm, prompt)
    return _strip_code_fence(response.content)


def _strip_code_fence(text: str) -> str:
    """Remove a leading/trailing ```...``` fence if the model added one."""
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        # Drop the opening fence line (``` or ```latex).
        lines = lines[1:]
        # Drop a trailing fence line if present.
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()
    return stripped

"""Prompts for the export phase (post-run format conversion)."""

from __future__ import annotations


def md_to_latex_prompt(markdown_resume: str, jd_analysis: str = "") -> str:
    """Convert an approved ATS Markdown resume into a compilable LaTeX document.

    The output must be a complete, self-contained LaTeX file that compiles with
    a standard TeX engine (``tectonic``) using only widely available packages —
    no exotic classes, no external assets, no shell-escape. Content is preserved
    verbatim (no new facts); only the presentation is translated to LaTeX.
    """
    jd_block = f"\n        JD Analysis (for keyword emphasis only, do not add facts):\n        ```{jd_analysis}```\n" if jd_analysis else ""
    return f"""
        Role: Expert LaTeX Typesetter for ATS-friendly resumes.

        Task: Convert the Markdown resume below into ONE complete, compilable
        LaTeX document. Preserve every fact, name, date, metric, and bullet
        exactly — this is a pure format translation, NOT a rewrite. Do not add,
        remove, invent, or reorder content.

        HARD REQUIREMENTS (violation = failure):
        - Output a FULL document: start with \\documentclass and end with
          \\end{{document}}. It must compile with `tectonic` out of the box.
        - Use ONLY standard, bundled packages. Prefer: article class,
          geometry (margins ~0.75in), enumitem, hyperref, titlesec. Do NOT use
          fontspec, minted, shell-escape, external images, or custom .cls files.
        - ASCII-safe: escape LaTeX specials (& % $ # _ {{ }} ~ ^ \\) that appear
          in the text. Replace unicode punctuation (– — “ ” •) with LaTeX
          equivalents. No tables, no multicol, no icons.
        - Single column. Standard sections in the same order as the Markdown.
          Contact info as a centered header block below the name.
        - Compact, professional spacing suitable for a 1-2 page resume.

        OUTPUT: ONLY the LaTeX source. No markdown fences, no commentary, no
        "Here is..." preamble.
{jd_block}
        Markdown resume to convert:
        ```{markdown_resume}```
        """

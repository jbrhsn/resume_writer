# 🧑‍💼 Agentic-CV-Expert — The Council of Experts Résumé Orchestrator

> Paste your background and a job posting. A team of four AI "experts" plans,
> writes, and critiques a résumé until it clears their bar — then hands it back
> as **Markdown, LaTeX, or PDF**.

<p>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-blue">
  <img alt="Built with LangGraph" src="https://img.shields.io/badge/built%20with-LangGraph-2b8a3e">
  <img alt="Tests: 51 passing" src="https://img.shields.io/badge/tests-51%20passing-brightgreen">
  <img alt="LLM via OpenRouter" src="https://img.shields.io/badge/LLM-OpenRouter-orange">
</p>

---

## ✨ What it does

**Agentic-CV-Expert** is a multi-agent résumé generator built on
**[LangGraph](https://github.com/langchain-ai/langgraph)**.

You give it two things — **your profile** (your experience and skills) and a
**job description** — and a "council" of four persona agents works together to
produce a résumé tailored to that specific job:

1. They read the job and your background.
2. Each expert drafts a plan for the résumé.
3. A writer turns the merged plan into a first draft.
4. Three of the experts score the draft; an editor rewrites it against their
   notes. This repeats until every score passes (or after three rounds).

The result is an ATS-friendly résumé you can download as **Markdown, LaTeX, or
PDF**. Run it from the command line or a small web page.

---

## 👥 The Council of Experts

Each persona reviews the résumé through a different lens:

| Persona | Role | What they look for |
| :--- | :--- | :--- |
| 🚀 **CEO** | Visionary | "0-to-1" builder mentality and clear business impact |
| 🛠️ **Senior Hiring Manager** | Pragmatist | Technical proof and "Day 1" readiness |
| 🔎 **Recruiter** | Gatekeeper | 6-second readability and keyword fit |
| 🤖 **ATS Specialist** | Optimizer | Machine-readable, parser-safe formatting |

The four personas first draft **independent** plans. A conflict-resolution step
merges them into one blueprint. The writer produces a draft, three scoring
evaluators (recruiter, senior, CEO) grade it, and an editor revises against
their feedback — looping until every score clears its gate.

---

## 🔄 How it works

The workflow runs in three phases:

```mermaid
flowchart TD
    START([Start])

    subgraph P1["Phase 1 · Extraction (parallel)"]
        AJ[analyze_jd]
        PP[parse_profile]
        GA[gap_analysis]
    end

    subgraph P2["Phase 2 · Council planning (parallel + join)"]
        PCEO[plan_ceo]
        PSEN[plan_senior]
        PREC[plan_recruiter]
        PATS[plan_ats]
        PCR[plan_conflict_resolution]
        FP[final_plan]
    end

    subgraph P3["Phase 3 · Write & refine (loop)"]
        IW[initial_write]
        ECEO[evaluate_ceo]
        ESEN[evaluate_senior]
        EREC[evaluate_recruiter]
        ED{edit_resume<br/>route_to_end}
    end

    START --> AJ
    START --> PP
    AJ --> GA
    PP --> GA

    GA --> PCEO
    GA --> PSEN
    GA --> PREC
    GA --> PATS

    PCEO --> PCR
    PSEN --> PCR
    PREC --> PCR
    PATS --> PCR
    PCR --> FP --> IW

    IW --> ECEO
    IW --> ESEN
    IW --> EREC

    ECEO --> ED
    ESEN --> ED
    EREC --> ED

    ED -. "ceo < 80" .-> ECEO
    ED -. "senior < 80" .-> ESEN
    ED -. "recruiter < 85" .-> EREC
    ED ==>|all gates passed<br/>or 3 cycles reached| DONE([Done])
```

The dotted arrows are the **refine loop**: `route_to_end` re-runs only the
evaluators whose score is still below its gate; those evaluators feed back into
`edit_resume`. Once all gates pass (or after 3 cycles) the run ends.

1. **Extraction (parallel):** `analyze_jd` and `parse_profile` run at the same
   time, feeding a `gap_analysis` that maps your profile against the job.
2. **Council planning (parallel + join):** `plan_ceo`, `plan_senior`,
   `plan_recruiter`, and `plan_ats` draft blueprints simultaneously;
   `plan_conflict_resolution` reconciles them and `final_plan` produces the
   writing blueprint.
3. **Write & refine (loop):** `initial_write` drafts the résumé; the
   `evaluate_recruiter` / `evaluate_senior` / `evaluate_ceo` nodes score it; and
   `edit_resume` revises. The router sends the résumé back to any evaluator
   whose score is below threshold, and stops after **3 edit cycles**.

> **📊 Score gates** (in `config.py`): CEO **≥ 80**, Senior **≥ 80**,
> Recruiter **≥ 85**. The refine loop is capped at **3 cycles**
> (`MAX_EDITING_CYCLES`).

Every planning and evaluation node returns validated JSON via Pydantic schemas
(`with_structured_output`), and every LLM call is wrapped in `safe_invoke`,
which retries with exponential backoff.

---

## 🧠 Models

Model IDs are assigned per task in `config.ModelConfig`. All task classes
default to **`google/gemini-3.5-flash`** and can each be overridden with an
environment variable:

| Env var | Task class |
| :--- | :--- |
| `RW_ANALYSIS_MODEL` | JD analysis, profile parse, gap analysis |
| `RW_PLANNING_MODEL` | Council planning + conflict/final plan |
| `RW_WRITING_MODEL` | Initial write + edits |
| `RW_EVALUATION_MODEL` | Recruiter / senior / CEO scoring |
| `RW_LATEX_MODEL` | Post-run Markdown → LaTeX conversion |

LLMs are accessed through [OpenRouter](https://openrouter.ai/), so you can point
any of these at whatever model you prefer.

---

## 📄 Output formats

The council produces an ATS-clean **Markdown** résumé — that is the `.md` output
as-is. After the graph finishes, a post-run export step converts it:

| Format | How it's made |
| :--- | :--- |
| **`.md`** | The council's approved Markdown (zero conversion loss) |
| **`.tex`** | An LLM converts the Markdown into a compilable LaTeX document |
| **`.pdf`** | The [`tectonic`](https://tectonic-typesetting.github.io) TeX engine compiles the `.tex` |

> **📌 PDF note:** PDF needs the `tectonic` binary on your `PATH` — a system
> tool, **not** pip-installable. If it's missing, `.md` and `.tex` still work
> and PDF is quietly disabled.

---

## 🚀 Quickstart

Requires **Python ≥ 3.12**. Using [`uv`](https://docs.astral.sh/uv/):

```bash
# 1. Install (the [ui] extra adds the web interface + export)
uv venv .venv --python 3.12
uv pip install -e ".[ui]"

# 2. Add your OpenRouter key
cp sample.env .env          # then edit .env and set OPENROUTER_KEY

# 3a. Run the web UI  →  http://127.0.0.1:8000
resume-writer-ui

# 3b. …or run from the command line
python main.py
```

> **📚 New here?** The **[HOW_TO_USE.md](HOW_TO_USE.md)** guide walks through
> install, configuration, inputs, running, and troubleshooting step by step.

---

## 🗂️ Project layout

```
src/resume_writer/
  config.py        # model IDs, score gates, default paths, LLM tunables (.env load)
  graph.py         # ResumeWriter: builds the StateGraph, wires edges, invoke()
  state.py         # ResumeWriterState (shared graph state)
  schemas.py       # 7 structured-output Pydantic schemas
  formatting.py    # format_list + render_* helpers (schema -> Markdown blocks)
  llm.py           # get_llm_orouter + safe_invoke (retry with backoff)
  io.py            # read_file / write_output
  cli.py           # argparse + main()
  ui.py            # FastAPI web UI (SSE live progress, download endpoints)
  export.py        # post-run md/tex/pdf export (build_all, to_latex, to_pdf)
  prompts/         # analysis, planning, writing, evaluation, export prompts
  nodes/           # node functions (analysis, planning, writing, evaluation, export)
  static/          # index.html (single-page UI, no CDN)
main.py            # thin shim -> resume_writer.cli:main
tests/             # pytest suite (network-free; LLM stubbed via FakeLLM)
artifacts/         # user I/O (input .md files + outputs/)
```

The seven schemas are `JDAnalysis`, `ParsedProfile`, `GapAnalysis`,
`ResumePlan`, `PlanConflicts`, `FinalResumePlan`, and `Feedback`.

---

## 🧪 Testing

```bash
uv pip install -e ".[dev,ui]"
python -m pytest
```

The suite is fully **network-free** — the LLM is always stubbed via a `FakeLLM`
in `tests/conftest.py`, so no API key is required to run the tests.

---

## 🤝 Contributing / feedback

If you find this useful, a star is appreciated. Issues and feedback are welcome
at the project's issue tracker.

# 📖 How To Use

A friendly, step-by-step guide to install, configure, and run
**Agentic-CV-Expert** — a "council of experts" (CEO, senior manager, recruiter,
ATS specialist) that drafts and refines a résumé tailored to a job description.

For a high-level overview of *what* the tool does, see the
**[README](README.md)**. This guide focuses on *how* to run it.

### Contents

- [✅ Prerequisites](#-prerequisites)
- [📦 Step 1 — Install](#-step-1--install)
- [🔑 Step 2 — Configure your API key](#-step-2--configure-your-api-key)
- [📝 Step 3 — Provide your inputs](#-step-3--provide-your-inputs)
- [▶️ Step 4 — Run it](#️-step-4--run-it)
- [📥 Step 5 — Get your output](#-step-5--get-your-output)
- [🧩 What happens during a run](#-what-happens-during-a-run)
- [🛠️ Troubleshooting](#️-troubleshooting)
- [🧪 Verify your setup](#-verify-your-setup)

---

## ✅ Prerequisites

- **Python ≥ 3.12** — [`uv`](https://docs.astral.sh/uv/) can install it for you.
- **An [OpenRouter](https://openrouter.ai/) API key** — this is how the tool
  talks to the language models.
- **Optional — the [`tectonic`](https://tectonic-typesetting.github.io) TeX
  engine** (only needed for **PDF** downloads).

> **📌 About `tectonic`:** it is a system binary, **not** pip-installable, so it
> must be on your `PATH`. Without it, the app still produces `.md` and `.tex`
> downloads and simply disables PDF — nothing breaks.

All commands below use `uv`. If you don't have it yet:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## 📦 Step 1 — Install

Create a virtual environment and install the project. Include the `ui` extra if
you want the web interface:

```bash
uv venv .venv --python 3.12
uv pip install -e ".[ui]"       # drop [ui] for a CLI-only install
```

Activate the environment (optional — you can also prefix commands with
`.venv/bin/`):

```bash
source .venv/bin/activate
```

### Which extras are there?

The project ships a few optional add-ons. Install the ones you need:

| Extra | Install | What it adds |
| :--- | :--- | :--- |
| `ui` | `uv pip install -e ".[ui]"` | Web interface + multi-format export (FastAPI, uvicorn) |
| `dev` | `uv pip install -e ".[dev]"` | The test runner (pytest) |
| `viz` | `uv pip install -e ".[viz]"` | `ResumeWriter.display_graph()` diagram support |
| `export` | `uv pip install -e ".[export]"` | Roadmap DOCX/PDF helpers |

You can combine them, e.g. `uv pip install -e ".[ui,dev]"`.

Or install with plain pip instead:

```bash
pip install -r requirements.txt   # equivalent to `pip install .`
```

---

## 🔑 Step 2 — Configure your API key

Copy the sample env file and fill in your OpenRouter credentials:

```bash
cp sample.env .env
```

Edit `.env` and set the **two required** values:

```env
OPENROUTER_KEY=sk-or-v1-your-key-here
OPENROUTER_URL=https://openrouter.ai/api/v1
```

### Optional overrides

`sample.env` also lists optional settings (commented out by default). Leave them
commented to use the defaults:

| Setting | Env var(s) | Default |
| :--- | :--- | :--- |
| Analysis model | `RW_ANALYSIS_MODEL` | `google/gemini-3.5-flash` |
| Planning model | `RW_PLANNING_MODEL` | `google/gemini-3.5-flash` |
| Writing / editing model | `RW_WRITING_MODEL` | `google/gemini-3.5-flash` |
| Evaluation model | `RW_EVALUATION_MODEL` | `google/gemini-3.5-flash` |
| LaTeX (MD → .tex) model | `RW_LATEX_MODEL` | `google/gemini-3.5-flash` |
| Profile input path | `RW_PROFILE_PATH` | `artifacts/profile.md` |
| Job description path | `RW_JD_PATH` | `artifacts/job_description.md` |
| Output path | `RW_OUTPUT_PATH` | `artifacts/outputs/resume_output.md` |
| Web UI host | `RW_UI_HOST` | `127.0.0.1` |
| Web UI port | `RW_UI_PORT` | `8000` |

> **🔒 Keep `.env` private.** It holds a real API key — never commit it.

---

## 📝 Step 3 — Provide your inputs

You need two pieces of text: your **profile** (background, experience, skills)
and the **job description**.

- **CLI users:** put them in `artifacts/profile.md` and
  `artifacts/job_description.md`. Sample files already exist there — just replace
  the contents with your own.
- **Web UI users:** you can upload files or paste text directly in the browser
  (Step 4), so no editing is needed here.

---

## ▶️ Step 4 — Run it

Pick one of the options below. A full run takes roughly **1–2 minutes** and
makes several LLM calls.

### Option A — Web UI (upload or paste, live progress, download)

**A.1 — Make sure the `ui` extra is installed** (from Step 1). If you skipped it:

```bash
uv pip install -e ".[ui]"
```

**A.2 — Start the server.** Any of these work (they're equivalent):

```bash
# If the venv is activated (source .venv/bin/activate):
resume-writer-ui

# Without activating the venv, run the script directly:
.venv/bin/resume-writer-ui

# Or run it as a module (also works without activation):
uv run resume-writer-ui
# equivalently: .venv/bin/python -m resume_writer.ui
```

You should see uvicorn log lines ending with:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

The server keeps running in the foreground — leave this terminal open while you
use the UI. Press **Ctrl+C** to stop it when you're done.

**A.3 — Change the host/port (optional).** Defaults are `127.0.0.1:8000`.
Override with environment variables:

```bash
# Run on a different port:
RW_UI_PORT=8010 resume-writer-ui

# Expose to other devices on your network (use with caution — no auth):
RW_UI_HOST=0.0.0.0 RW_UI_PORT=8000 resume-writer-ui
```

You can also set `RW_UI_HOST` / `RW_UI_PORT` in your `.env` instead of prefixing
the command.

**A.4 — Open the app.** In your browser, go to:

- **http://127.0.0.1:8000** (default), or
- the host/port you configured above (for `0.0.0.0`, browse via
  `http://<your-machine-ip>:8000`).

**A.5 — Generate and download.** On the page:

1. For **Profile** and **Job Description**, either upload a `.md`/`.txt` file or
   paste the text. If you do both, the uploaded file wins.
2. Click **Generate Résumé**.
3. Watch progress: a one-line status shows the current step and a loading bar
   advances as the council works (~1–2 minutes; an elapsed timer is shown).
4. When finished, review the résumé and download it in any of three formats:
   **Download .md**, **Download .tex**, or **Download PDF**. (PDF is only enabled
   if `tectonic` is installed on the server; otherwise a note explains it is
   unavailable.)

> **ℹ️ The progress bar is an estimate.** The refine loop runs a variable number
> of steps, so the bar advances toward — but pauses near — the end until the run
> truly finishes.

> **⚠️ Missing keys?** The server needs your `.env` with `OPENROUTER_KEY` /
> `OPENROUTER_URL` (Step 2). If they're missing, the UI shows a
> "Missing environment variables" error instead of running.

### Option B — CLI with default paths

Reads `artifacts/profile.md` and `artifacts/job_description.md`, and writes
`artifacts/outputs/resume_output.md`:

```bash
python main.py
```

### Option C — CLI with custom paths

```bash
resume-writer \
  --profile path/to/profile.md \
  --job-description path/to/job_description.md \
  --output path/to/resume.md
```

All three flags are optional and fall back to the defaults in the table above
(or their `RW_*` env-var overrides).

---

## 📥 Step 5 — Get your output

- **Web UI:** downloaded via the **Download .md** / **Download .tex** /
  **Download PDF** buttons (default filenames `resume_output.md/.tex/.pdf`). PDF
  requires `tectonic` on the server (see [Prerequisites](#-prerequisites)).
- **CLI:** written to `artifacts/outputs/resume_output.md` (or your `--output`
  path). The output directory is created automatically. The CLI writes Markdown;
  use the Web UI when you want `.tex` or PDF as well.

---

## 🧩 What happens during a run

Curious what the ~1–2 minute wait is doing? In plain terms:

1. **Reading (parallel).** The tool reads the job description and your profile
   at the same time, then compares them to find gaps.
2. **Planning (parallel).** All four experts — CEO, senior manager, recruiter,
   and ATS specialist — each draft a plan. A merge step reconciles their
   disagreements into one blueprint.
3. **Writing & refining (loop).** A writer produces a first draft. Three experts
   score it (recruiter, senior manager, CEO). If any score is below its gate,
   an editor rewrites the résumé and it's scored again. This repeats until every
   score passes — or after **3 rounds**, whichever comes first.

The score gates are CEO **≥ 80**, Senior **≥ 80**, Recruiter **≥ 85**. Because
the loop length varies, run times vary a little too.

---

## 🛠️ Troubleshooting

| Symptom | Fix |
| :--- | :--- |
| **"Missing environment variables"** | Your `.env` is missing or `OPENROUTER_KEY` / `OPENROUTER_URL` aren't set. See [Step 2](#-step-2--configure-your-api-key). |
| **`python: command not found`** | Use `python3`, or activate the venv (`source .venv/bin/activate`) so `python` points at it. |
| **`resume-writer` / `resume-writer-ui` not found** | Install the package first (`uv pip install -e ".[ui]"`), which registers the console scripts. |
| **Web UI won't start** | Make sure the `ui` extra is installed (`uv pip install -e ".[ui]"`). |
| **UI says an input is empty** | Provide either an uploaded file or pasted text for **both** Profile and Job Description. |
| **Port already in use** | Change the UI port: `RW_UI_PORT=8010 resume-writer-ui`. |
| **PDF button is disabled** | `tectonic` isn't on the server's `PATH`. Install it, or just use the `.md` / `.tex` downloads. |
| **A model returns a 404 / error** | Check your `.env` — a bad `RW_*_MODEL` override wins over the defaults. Comment it out to fall back to `google/gemini-3.5-flash`. |

---

## 🧪 Verify your setup

Run the test suite (no network, no API key required):

```bash
uv pip install -e ".[dev,ui]"
python -m pytest
```

All 51 tests are network-free (the LLM is stubbed), so a green run confirms your
install is wired up correctly.

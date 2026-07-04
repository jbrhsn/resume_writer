"""FastAPI web UI for the resume writer.

Serves a single-page frontend and a streaming ``/generate`` endpoint that runs
the LangGraph agent and pushes live progress events (Server-Sent Events) as each
node completes, followed by the final resume.

Run with the ``resume-writer-ui`` console script (needs the ``ui`` extra):

    pip install ".[ui]"
    resume-writer-ui
"""

from __future__ import annotations

import asyncio
import json
import os
import threading
import uuid
from pathlib import Path
from typing import Callable

from fastapi import FastAPI, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response, StreamingResponse

from . import config, export
from .graph import ResumeWriter

STATIC_DIR = Path(__file__).parent / "static"

# Map internal node names to human-friendly progress labels. Derived from the
# node print messages so UI text matches actual graph behavior.
NODE_LABELS: dict[str, str] = {
    "analyze_jd": "Analyzing the job description",
    "parse_profile": "Parsing your profile",
    "gap_analysis": "Mapping profile against the job description",
    "plan_ceo": "CEO drafting resume strategy",
    "plan_senior": "Senior manager drafting resume strategy",
    "plan_recruiter": "Recruiter drafting resume strategy",
    "plan_ats": "ATS expert drafting resume strategy",
    "plan_conflict_resolution": "Resolving conflicts between the council",
    "final_plan": "Building the final writing blueprint",
    "initial_write": "Writing the first resume draft",
    "evaluate_recruiter": "Recruiter reviewing the resume",
    "evaluate_senior": "Senior manager reviewing the resume",
    "evaluate_ceo": "CEO reviewing the resume",
    "edit_resume": "Revising the resume from feedback",
    "export_formats": "Rendering LaTeX and PDF downloads",
}

# Estimated node count for a determinate progress bar. The refinement loop runs
# a variable number of nodes (0-3 edit cycles x up to 3 evaluators), so this is
# an estimate; the frontend caps the bar near-complete until the real `done`.
ESTIMATED_TOTAL_NODES = 14

# Per-download-format HTTP metadata.
_DOWNLOAD_FORMATS: dict[str, tuple[str, str]] = {
    "md": ("text/markdown; charset=utf-8", "resume_output.md"),
    "tex": ("application/x-tex; charset=utf-8", "resume_output.tex"),
    "pdf": ("application/pdf", "resume_output.pdf"),
}


def _sse(event: str, data: dict) -> str:
    """Format a Server-Sent Event frame."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def _resolve_input(file: UploadFile | None, text: str | None) -> str:
    """Return the effective input: an uploaded file (UTF-8) overrides pasted text."""
    if file is not None and file.filename:
        raw = file.file.read()
        if raw:
            return raw.decode("utf-8", errors="replace")
    return (text or "").strip()


def create_app(agent_factory: Callable[[], ResumeWriter] = ResumeWriter) -> FastAPI:
    """Build the FastAPI app.

    ``agent_factory`` is injectable so tests can supply a network-free agent.
    """
    app = FastAPI(title="Resume Writer")

    # In-memory per-job result store: job_id -> {"md","tex","pdf"}. Fine for a
    # local single-user tool (not multi-worker/persistent).
    results: dict[str, dict] = {}

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        return HTMLResponse((STATIC_DIR / "index.html").read_text(encoding="utf-8"))

    @app.get("/download/{job_id}/{fmt}")
    def download(job_id: str, fmt: str) -> Response:
        if fmt not in _DOWNLOAD_FORMATS:
            raise HTTPException(status_code=404, detail="Unknown format")
        job = results.get(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Unknown job")
        content = job.get(fmt)
        if content is None:
            raise HTTPException(status_code=404, detail=f"{fmt} not available")

        media_type, filename = _DOWNLOAD_FORMATS[fmt]
        body = content.encode("utf-8") if isinstance(content, str) else content
        return Response(
            content=body,
            media_type=media_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.post("/generate")
    async def generate(
        profile_text: str | None = Form(default=None),
        jd_text: str | None = Form(default=None),
        profile_file: UploadFile | None = None,
        jd_file: UploadFile | None = None,
    ) -> StreamingResponse:
        profile = _resolve_input(profile_file, profile_text)
        job_description = _resolve_input(jd_file, jd_text)

        async def event_stream():
            missing = [
                name
                for name, value in (
                    (config.OPENROUTER_KEY_ENV, os.getenv(config.OPENROUTER_KEY_ENV)),
                    (config.OPENROUTER_URL_ENV, os.getenv(config.OPENROUTER_URL_ENV)),
                )
                if not value
            ]
            if missing:
                yield _sse(
                    "error",
                    {"message": f"Missing environment variables: {', '.join(missing)}"},
                )
                return

            if not profile:
                yield _sse("error", {"message": "Profile is empty. Upload a file or paste text."})
                return
            if not job_description:
                yield _sse(
                    "error",
                    {"message": "Job description is empty. Upload a file or paste text."},
                )
                return

            yield _sse("init", {"total": ESTIMATED_TOTAL_NODES})

            queue: asyncio.Queue = asyncio.Queue()
            loop = asyncio.get_running_loop()

            def run_graph() -> None:
                latest_resume = ""
                try:
                    agent = agent_factory()
                    latest_jd_analysis = ""
                    for chunk in agent.graph.stream(
                        {"profile": profile, "job_description": job_description}
                    ):
                        for node_name, update in chunk.items():
                            label = NODE_LABELS.get(node_name, node_name)
                            loop.call_soon_threadsafe(
                                queue.put_nowait,
                                ("progress", {"node": node_name, "label": label}),
                            )
                            if isinstance(update, dict):
                                if update.get("resume"):
                                    latest_resume = update["resume"]
                                if update.get("jd_analysis"):
                                    latest_jd_analysis = update["jd_analysis"]

                    # Post-run: build every downloadable format.
                    loop.call_soon_threadsafe(
                        queue.put_nowait,
                        ("progress", {"node": "export_formats", "label": NODE_LABELS["export_formats"]}),
                    )
                    formats = export.build_all(
                        latest_resume, agent.deps, latest_jd_analysis
                    )
                    job_id = uuid.uuid4().hex
                    results[job_id] = formats
                    loop.call_soon_threadsafe(
                        queue.put_nowait,
                        (
                            "done",
                            {
                                "job_id": job_id,
                                "md": formats["md"],
                                "tex": formats["tex"],
                                "pdf_available": formats["pdf"] is not None,
                                "resume": latest_resume,
                            },
                        ),
                    )
                except Exception as exc:  # noqa: BLE001 - surface any failure to UI
                    loop.call_soon_threadsafe(
                        queue.put_nowait, ("error", {"message": str(exc)})
                    )
                finally:
                    loop.call_soon_threadsafe(queue.put_nowait, None)

            threading.Thread(target=run_graph, daemon=True).start()

            while True:
                item = await queue.get()
                if item is None:
                    break
                event, data = item
                yield _sse(event, data)

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    return app


def run() -> None:
    """Console-script entry point: start the uvicorn server."""
    import uvicorn

    host = os.getenv("RW_UI_HOST", "127.0.0.1")
    port = int(os.getenv("RW_UI_PORT", "8000"))
    uvicorn.run(create_app(), host=host, port=port)


if __name__ == "__main__":
    run()

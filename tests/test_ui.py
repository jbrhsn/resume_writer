import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from resume_writer.graph import ResumeWriter  # noqa: E402
from resume_writer.nodes.deps import NodeDeps  # noqa: E402
from resume_writer import ui as ui_module  # noqa: E402

from conftest import FakeLLM  # noqa: E402


def fake_agent_factory():
    deps = NodeDeps(
        get_llm=lambda *a, **k: FakeLLM(content="FAKE RESUME"),
        safe_invoke=lambda llm, prompt, **kw: llm.invoke(prompt),
    )
    return ResumeWriter(deps=deps)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("OPENROUTER_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_URL", "http://test")
    app = ui_module.create_app(agent_factory=fake_agent_factory)
    return TestClient(app)


def _parse_sse(text):
    events = []
    for frame in text.strip().split("\n\n"):
        if not frame.strip():
            continue
        event, data = "message", ""
        for line in frame.split("\n"):
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:"):
                data += line[5:].strip()
        events.append((event, data))
    return events


def test_index_served(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Resume Writer" in resp.text
    assert "<textarea" in resp.text


def test_generate_streams_progress_and_done(client):
    resp = client.post(
        "/generate",
        data={"profile_text": "my profile", "jd_text": "a job description"},
    )
    assert resp.status_code == 200
    events = _parse_sse(resp.text)
    kinds = [e for e, _ in events]
    assert kinds[0] == "init"
    assert "progress" in kinds
    assert kinds[-1] == "done"
    import json

    init_payload = json.loads(events[0][1])
    assert init_payload["total"] >= 1

    done_payload = json.loads(events[-1][1])
    assert done_payload["resume"] == "FAKE RESUME"
    assert done_payload["md"] == "FAKE RESUME"
    assert "tex" in done_payload
    assert done_payload["pdf_available"] is False  # no tectonic in test env
    assert done_payload["job_id"]


def test_download_endpoints_serve_formats(client):
    import json

    resp = client.post(
        "/generate",
        data={"profile_text": "my profile", "jd_text": "a job description"},
    )
    done_payload = json.loads(_parse_sse(resp.text)[-1][1])
    job_id = done_payload["job_id"]

    md = client.get(f"/download/{job_id}/md")
    assert md.status_code == 200
    assert md.headers["content-type"].startswith("text/markdown")
    assert "attachment" in md.headers["content-disposition"]
    assert md.content == b"FAKE RESUME"

    tex = client.get(f"/download/{job_id}/tex")
    assert tex.status_code == 200
    assert tex.headers["content-type"].startswith("application/x-tex")

    # PDF not available (no tectonic) -> 404.
    pdf = client.get(f"/download/{job_id}/pdf")
    assert pdf.status_code == 404


def test_download_unknown_job_or_format(client):
    assert client.get("/download/nope/md").status_code == 404
    assert client.get("/download/nope/docx").status_code == 404



def test_uploaded_file_overrides_text(client):
    resp = client.post(
        "/generate",
        data={"profile_text": "pasted profile", "jd_text": "pasted jd"},
        files={
            "profile_file": ("profile.md", b"file profile content", "text/markdown"),
            "jd_file": ("jd.md", b"file jd content", "text/markdown"),
        },
    )
    assert resp.status_code == 200
    events = _parse_sse(resp.text)
    assert events[-1][0] == "done"


def test_empty_profile_yields_error(client):
    resp = client.post("/generate", data={"profile_text": "", "jd_text": "a job"})
    events = _parse_sse(resp.text)
    assert events[0][0] == "error"
    assert "Profile is empty" in events[0][1]


def test_missing_env_yields_error(monkeypatch):
    monkeypatch.delenv("OPENROUTER_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_URL", raising=False)
    client = TestClient(ui_module.create_app(agent_factory=fake_agent_factory))
    resp = client.post("/generate", data={"profile_text": "p", "jd_text": "j"})
    events = _parse_sse(resp.text)
    assert events[0][0] == "error"
    assert "Missing environment variables" in events[0][1]

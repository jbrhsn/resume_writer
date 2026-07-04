"""Tests for the multi-format export pipeline (network-free)."""

from __future__ import annotations

from resume_writer import export
from resume_writer.nodes.deps import NodeDeps
from resume_writer.nodes.export import _strip_code_fence

from conftest import FakeLLM


def _deps(content: str) -> NodeDeps:
    return NodeDeps(
        get_llm=lambda *a, **k: FakeLLM(content=content),
        safe_invoke=lambda llm, prompt, **kw: llm.invoke(prompt),
    )


def test_to_latex_returns_source():
    deps = _deps("\\documentclass{article}\\begin{document}Hi\\end{document}")
    tex = export.to_latex("# Jane Doe", deps, "python")
    assert tex.startswith("\\documentclass")
    assert "\\end{document}" in tex


def test_to_latex_strips_code_fence():
    deps = _deps("```latex\n\\documentclass{article}\nBody\n```")
    tex = export.to_latex("# Jane", deps)
    assert "```" not in tex
    assert tex.startswith("\\documentclass")


def test_strip_code_fence_variants():
    assert _strip_code_fence("```\nplain\n```") == "plain"
    assert _strip_code_fence("```latex\n\\doc\n```") == "\\doc"
    assert _strip_code_fence("no fence") == "no fence"


def test_to_pdf_none_when_tectonic_absent(monkeypatch):
    monkeypatch.setattr(export.shutil, "which", lambda _name: None)
    assert export.to_pdf("\\documentclass{article}") is None


def test_tectonic_available_reflects_which(monkeypatch):
    monkeypatch.setattr(export.shutil, "which", lambda _name: None)
    assert export.tectonic_available() is False
    monkeypatch.setattr(export.shutil, "which", lambda _name: "/usr/bin/tectonic")
    assert export.tectonic_available() is True


def test_build_all_shape_without_engine(monkeypatch):
    monkeypatch.setattr(export.shutil, "which", lambda _name: None)
    deps = _deps("\\documentclass{article}Body")
    out = export.build_all("# Resume\n\n- point", deps, "sql")
    assert set(out) == {"md", "tex", "pdf"}
    assert out["md"] == "# Resume\n\n- point"  # council markdown preserved as-is
    assert out["tex"].startswith("\\documentclass")
    assert out["pdf"] is None  # graceful degrade


def test_build_all_pdf_bytes_when_compile_succeeds(monkeypatch):
    monkeypatch.setattr(export, "to_pdf", lambda _tex: b"%PDF-1.5 fake")
    deps = _deps("\\documentclass{article}Body")
    out = export.build_all("# Resume", deps)
    assert out["pdf"] == b"%PDF-1.5 fake"

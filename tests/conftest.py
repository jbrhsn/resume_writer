"""Shared test fixtures and a network-free FakeLLM stub."""

from __future__ import annotations

import pytest

from resume_writer.nodes.deps import NodeDeps
from resume_writer.state import ResumeWriterState


class FakeLLM:
    """Stand-in for a ChatOpenAI client.

    - ``with_structured_output(schema)`` records the schema and returns self.
    - ``invoke(prompt)`` returns a canned response. For structured nodes it
      returns an instance of the recorded schema (built from ``structured_values``
      or schema defaults). For plain writer/editor nodes it returns an object
      with a ``.content`` attribute.
    """

    def __init__(self, content: str = "FAKE RESUME", structured_values: dict | None = None):
        self.content = content
        self.structured_values = structured_values or {}
        self.schema = None
        self.prompts: list = []

    def with_structured_output(self, schema):
        # Return a fresh bound clone so structured-output state never leaks
        # back onto the plain (writer/editor) invocation path.
        bound = FakeLLM(content=self.content, structured_values=self.structured_values)
        bound.schema = schema
        return bound

    def invoke(self, prompt):
        self.prompts.append(prompt)
        if self.schema is not None:
            return self.schema(**self.structured_values)
        return type("Resp", (), {"content": self.content})()


@pytest.fixture
def fake_llm():
    return FakeLLM()


@pytest.fixture
def deps():
    """NodeDeps wired to fresh FakeLLMs; safe_invoke calls through directly."""
    return NodeDeps(
        get_llm=lambda *_args, **_kwargs: FakeLLM(),
        safe_invoke=lambda llm, prompt, **_kw: llm.invoke(prompt),
    )


@pytest.fixture
def base_state():
    return ResumeWriterState(
        job_description="Senior Data Engineer role.",
        profile="Experienced engineer with Python and SQL.",
    )

"""Dependency bundle passed to node functions.

Keeps nodes free of ``self`` while still allowing the LLM factory and retry
wrapper to be swapped out (e.g. with a fake) in tests.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .. import llm as llm_module
from ..config import ModelConfig


@dataclass
class NodeDeps:
    models: ModelConfig = field(default_factory=ModelConfig)
    get_llm: Callable = llm_module.get_llm_orouter
    safe_invoke: Callable = llm_module.safe_invoke

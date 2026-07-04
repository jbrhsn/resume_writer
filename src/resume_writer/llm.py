"""LLM client factory and resilient invocation wrapper."""

from __future__ import annotations

import os
import time

from langchain_openai import ChatOpenAI

from . import config


def get_llm_orouter(
    model: str = config.WRITING_MODEL,
    temperature: float = config.DEFAULT_TEMPERATURE,
    max_tokens: int = config.DEFAULT_MAX_TOKENS,
) -> ChatOpenAI:
    """Build an OpenRouter-backed chat model.

    Reads ``OPENROUTER_URL`` / ``OPENROUTER_KEY`` from the environment (loaded
    by :mod:`resume_writer.config`).
    """
    return ChatOpenAI(
        model=model,
        base_url=os.getenv(config.OPENROUTER_URL_ENV),
        api_key=os.getenv(config.OPENROUTER_KEY_ENV),
        temperature=temperature,
        default_headers={
            "HTTP-Referer": "http://localhost",
            "X-Title": "Agentic Writing System",
        },
        max_tokens=max_tokens,
    )


def safe_invoke(llm, prompt, max_attempts: int = config.DEFAULT_MAX_ATTEMPTS):
    """Invoke ``llm`` with exponential backoff.

    Makes up to ``max_attempts`` total calls, sleeping 1s, 2s, 4s, ... between
    failures. Raises the last exception if all attempts fail.
    """
    last_error: Exception | None = None
    for attempt in range(max_attempts):
        try:
            return llm.invoke(prompt)
        except Exception as e:  # noqa: BLE001 - transient API errors are retried
            last_error = e
            if attempt == max_attempts - 1:
                break
            wait_time = 2**attempt  # 1s, 2s, 4s, ...
            print(f"Error: {e}. Retrying in {wait_time}s...")
            time.sleep(wait_time)
    raise RuntimeError(
        f"The llm call did not go through after {max_attempts} attempt(s): {last_error}"
    ) from last_error

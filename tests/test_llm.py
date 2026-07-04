import pytest

from resume_writer import llm as llm_module


class Flaky:
    def __init__(self, fail_times):
        self.fail_times = fail_times
        self.calls = 0

    def invoke(self, prompt):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise RuntimeError("transient")
        return "ok"


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    sleeps = []
    monkeypatch.setattr(llm_module.time, "sleep", lambda s: sleeps.append(s))
    return sleeps


def test_succeeds_first_try(no_sleep):
    assert llm_module.safe_invoke(Flaky(0), "p", max_attempts=3) == "ok"
    assert no_sleep == []


def test_retries_then_succeeds(no_sleep):
    flaky = Flaky(2)
    assert llm_module.safe_invoke(flaky, "p", max_attempts=3) == "ok"
    assert flaky.calls == 3
    # Backoff between the 3 attempts: 1s, 2s (no sleep after final success attempt)
    assert no_sleep == [1, 2]


def test_exhausts_attempts_and_raises(no_sleep):
    flaky = Flaky(5)
    with pytest.raises(Exception, match="did not go through"):
        llm_module.safe_invoke(flaky, "p", max_attempts=3)
    assert flaky.calls == 3
    # Sleeps only happen between attempts, not after the last failure.
    assert no_sleep == [1, 2]

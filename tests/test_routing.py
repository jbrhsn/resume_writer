import pytest

from resume_writer.nodes.evaluation import route_to_end
from resume_writer.state import ResumeWriterState


def _state(**kw):
    base = dict(job_description="jd", profile="p")
    base.update(kw)
    return ResumeWriterState(**base)


def test_all_high_ends():
    st = _state(ceo_rating=90, senior_rating=90, recruiter_rating=90)
    assert route_to_end(st) == ["end"]


def test_cycle_cap_ends_regardless_of_scores():
    st = _state(editing_cycles=3, ceo_rating=0, senior_rating=0, recruiter_rating=0)
    assert route_to_end(st) == ["end"]


def test_each_below_threshold():
    st = _state(ceo_rating=79, senior_rating=79, recruiter_rating=84)
    assert route_to_end(st) == ["ceo", "senior", "recruiter"]


@pytest.mark.parametrize(
    "ceo,senior,recruiter,expected",
    [
        (79, 90, 90, ["ceo"]),
        (90, 79, 90, ["senior"]),
        (90, 90, 84, ["recruiter"]),
        (80, 80, 85, ["end"]),  # exactly at threshold => not below => pass
        (79, 90, 84, ["ceo", "recruiter"]),
    ],
)
def test_threshold_matrix(ceo, senior, recruiter, expected):
    st = _state(ceo_rating=ceo, senior_rating=senior, recruiter_rating=recruiter)
    assert route_to_end(st) == expected

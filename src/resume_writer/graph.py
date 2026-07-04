"""Graph construction and top-level orchestration."""

from __future__ import annotations

from functools import partial

from langgraph.graph import END, START, StateGraph

from .nodes import analysis, evaluation, planning, writing
from .nodes.deps import NodeDeps
from .state import ResumeWriterState


class ResumeWriter:
    """Builds and runs the resume-writing agent graph."""

    def __init__(self, deps: NodeDeps | None = None):
        self.deps = deps or NodeDeps()

        builder = StateGraph(ResumeWriterState)

        # Bind deps so LangGraph can call nodes with just `state`.
        def node(fn):
            return partial(fn, deps=self.deps)

        builder.add_node("analyze_jd", node(analysis.job_description_analysis))
        builder.add_node("parse_profile", node(analysis.profile_parsing))
        builder.add_node("gap_analysis", node(analysis.analyzing_gaps))
        builder.add_node("plan_ceo", node(planning.plan_by_ceo))
        builder.add_node("plan_senior", node(planning.plan_by_senior))
        builder.add_node("plan_recruiter", node(planning.plan_by_recruiter))
        builder.add_node("plan_ats", node(planning.plan_by_ats_expert))
        builder.add_node(
            "plan_conflict_resolution", node(planning.plan_conflict_resolving)
        )
        builder.add_node("final_plan", node(planning.final_plan_creation))
        builder.add_node("initial_write", node(writing.initial_resume_write))
        builder.add_node("evaluate_recruiter", node(evaluation.recruiter_evaluator))
        builder.add_node("evaluate_senior", node(evaluation.senior_evaluator))
        builder.add_node("evaluate_ceo", node(evaluation.ceo_evaluator))
        builder.add_node("edit_resume", node(writing.edit_resume))

        builder.add_edge(START, "analyze_jd")
        builder.add_edge(START, "parse_profile")
        builder.add_edge("parse_profile", "gap_analysis")
        builder.add_edge("analyze_jd", "gap_analysis")
        builder.add_edge("gap_analysis", "plan_senior")
        builder.add_edge("gap_analysis", "plan_ceo")
        builder.add_edge("gap_analysis", "plan_recruiter")
        builder.add_edge("gap_analysis", "plan_ats")
        builder.add_edge("plan_ceo", "plan_conflict_resolution")
        builder.add_edge("plan_recruiter", "plan_conflict_resolution")
        builder.add_edge("plan_senior", "plan_conflict_resolution")
        builder.add_edge("plan_ats", "plan_conflict_resolution")
        builder.add_edge("plan_conflict_resolution", "final_plan")
        builder.add_edge("final_plan", "initial_write")
        builder.add_edge("initial_write", "evaluate_recruiter")
        builder.add_edge("initial_write", "evaluate_senior")
        builder.add_edge("initial_write", "evaluate_ceo")
        builder.add_edge("evaluate_recruiter", "edit_resume")
        builder.add_edge("evaluate_senior", "edit_resume")
        builder.add_edge("evaluate_ceo", "edit_resume")

        builder.add_conditional_edges(
            "edit_resume",
            evaluation.route_to_end,
            {
                "ceo": "evaluate_ceo",
                "senior": "evaluate_senior",
                "recruiter": "evaluate_recruiter",
                "end": END,
            },
        )

        self.graph = builder.compile()

    def display_graph(self):
        """Render the graph as a PNG (requires optional viz deps + IPython)."""
        try:
            from IPython.display import Image, display

            display(Image(self.graph.get_graph().draw_mermaid_png()))
        except Exception:
            print("Could not display the graph image.")

    def invoke(self, profile: str, job_description: str) -> str:
        state = {"profile": profile, "job_description": job_description}
        response = self.graph.invoke(state)
        return response["resume"]

"""Graph node functions, grouped by phase.

Each node is a plain function ``node(state, deps) -> dict`` returning a partial
state dict that LangGraph merges. ``deps`` bundles the model config and the LLM
helpers (see :class:`resume_writer.nodes.deps.NodeDeps`).
"""

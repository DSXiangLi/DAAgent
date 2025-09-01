# -*- coding: utf-8 -*-
from langgraph.graph import StateGraph
from langgraph.types import RetryPolicy
from src.agent.graph.nodes import plan, publisher, coding
from src.agent.graph.states import CodeState


async def build_graph():
    retry_policy = RetryPolicy(max_attempts=2)
    builder = StateGraph(CodeState)
    builder.add_node("plan", plan, retry=retry_policy)
    builder.add_node("publisher", publisher, retry=retry_policy)
    builder.add_node("coding", coding)
    builder.set_entry_point("plan")
    builder.add_edge("plan", "publisher")
    graph = builder.compile(name="coder_agent")
    print(graph.get_graph().draw_mermaid())
    return graph

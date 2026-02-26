"""
Agent State Schema
==================
Defines the typed state dictionary that flows through every node
in the LangGraph state graph.  All intermediate data is stored here.
"""

from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    """
    Immutable snapshot of the agent's working state.

    Attributes
    ----------
    messages : list[dict[str, Any]]
        The running conversation history in OpenAI message format.
    user_input : str
        The latest transcribed user utterance.
    documents_context : str
        RAG-retrieved document contents injected into the prompt.
    tool_calls : list[dict[str, Any]]
        Tool invocations requested by the LLM in this turn.
    tool_results : list[dict[str, Any]]
        Results of executed tool calls (fed back to the LLM).
    agent_response : str
        The final text response to be spoken back to the user.
    """

    messages: list[dict[str, Any]]
    user_input: str
    documents_context: str
    tool_calls: list[dict[str, Any]]
    tool_results: list[dict[str, Any]]
    agent_response: str

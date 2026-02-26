"""
Base Tool Interface
===================
Abstract base class that every agent tool must implement.
New tools can be created by subclassing :class:`BaseTool` and
registering them in the :pydata:`TOOL_REGISTRY`.

How to add a new tool
---------------------
1. Create a new file in ``tools/`` (e.g. ``tools/search_web.py``).
2. Subclass :class:`BaseTool`.
3. Implement :meth:`execute`.
4. Import and register it in ``tools/__init__.py`` or call
   ``register_tool(YourTool())``.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from utils.logger import get_logger

logger = get_logger(__name__)


class BaseTool(ABC):
    """
    Abstract base class for all agent tools.

    Subclasses **must** define:
    - ``name`` — unique string identifier.
    - ``description`` — human-readable description for the LLM.
    - ``parameters`` — JSON Schema dict describing the tool's inputs.
    - ``execute(**kwargs)`` — the actual logic.
    """

    name: str = ""
    description: str = ""
    parameters: dict[str, Any] = {}

    @abstractmethod
    def execute(self, **kwargs: Any) -> str:
        """
        Run the tool with the given keyword arguments and return
        a human-readable result string.
        """
        ...

    def to_openai_schema(self) -> dict[str, Any]:
        """
        Serialise this tool into the OpenAI function-calling schema
        format expected by the NVIDIA Build API.

        Returns
        -------
        dict
            A dict with ``type``, ``function.name``,
            ``function.description``, and ``function.parameters``.
        """
        # TODO: Return a dict in OpenAI tool format:
        #       {
        #           "type": "function",
        #           "function": {
        #               "name": self.name,
        #               "description": self.description,
        #               "parameters": self.parameters,
        #           },
        #       }
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 9
        '''
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }
        '''
        # ─────────────────────────────────────────────────────


# ==================================================================
# Tool Registry
# ==================================================================
_TOOL_REGISTRY: dict[str, BaseTool] = {}


def register_tool(tool: BaseTool) -> None:
    """
    Add a tool instance to the global registry.

    Parameters
    ----------
    tool : BaseTool
        An instantiated tool to register.
    """
    # TODO: Add the tool to _TOOL_REGISTRY with its name as key.
    # ─── YOUR CODE HERE ──────────────────────────────────────
    pass  # ← Fill in Step 9
    '''
    _TOOL_REGISTRY[tool.name] = tool
    logger.info("Registered tool: '%s'", tool.name)
    '''
    # ─────────────────────────────────────────────────────────


def get_tool(name: str) -> BaseTool | None:
    """Look up a registered tool by name."""
    return _TOOL_REGISTRY.get(name)


def get_all_tools() -> list[BaseTool]:
    """Return a list of every registered tool."""
    return list(_TOOL_REGISTRY.values())


def get_all_tool_schemas() -> list[dict[str, Any]]:
    """Return OpenAI-format schemas for all registered tools."""
    return [tool.to_openai_schema() for tool in _TOOL_REGISTRY.values()]

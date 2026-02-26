"""
Write-to-Document Tool
======================
Allows the AI agent to persist information into the personal
document store.  The agent autonomously decides *when* to save
information and *which* document category to use.

Supported documents:
- ``user_details`` – Personal info (name, preferences, etc.).
- ``tasks`` – To-do items, reminders, deadlines.
- ``memory`` – General facts the assistant should remember.
"""

from __future__ import annotations

from typing import Any

from documents.manager import doc_manager
from tools.base import BaseTool, register_tool
from utils.logger import get_logger

logger = get_logger(__name__)


class WriteDocumentTool(BaseTool):
    """
    Tool that writes or appends information to one of the personal
    documents.
    """

    name = "write_to_document"
    description = (
        "Save or update information in the user's personal documents. "
        "Use this tool when the user shares personal details, tasks, "
        "or anything they want the assistant to remember for future "
        "conversations.  Choose the appropriate document category."
    )
    parameters = {
        "type": "object",
        "properties": {
            "document_name": {
                "type": "string",
                "enum": ["user_details", "tasks", "memory"],
                "description": (
                    "Which document to write to: "
                    "'user_details' for personal info, "
                    "'tasks' for to-do items, "
                    "'memory' for general facts to remember."
                ),
            },
            "content": {
                "type": "string",
                "description": (
                    "The information to save.  Write in clear, "
                    "concise sentences or bullet points."
                ),
            },
            "mode": {
                "type": "string",
                "enum": ["append", "replace"],
                "description": (
                    "'append' to add new info (default), "
                    "'replace' to overwrite the entire document."
                ),
            },
        },
        "required": ["document_name", "content"],
    }

    def execute(self, **kwargs: Any) -> str:
        """
        Execute the write operation.

        Parameters
        ----------
        document_name : str
            Target document (``user_details``, ``tasks``, or ``memory``).
        content : str
            Content to write.
        mode : str, optional
            ``"append"`` (default) or ``"replace"``.

        Returns
        -------
        str
            Confirmation message.
        """
        # TODO: Extract document_name, content, and mode from kwargs.
        #       Call doc_manager.write() with those parameters.
        #       Return the result.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 10
        '''
        document_name: str = kwargs["document_name"]
        content: str = kwargs["content"]
        mode: str = kwargs.get("mode", "append")

        logger.info(
            "Tool 'write_to_document' invoked: doc='%s', mode='%s', "
            "content_length=%d",
            document_name,
            mode,
            len(content),
        )

        result = doc_manager.write(name=document_name, content=content, mode=mode)
        return result
        '''
        # ─────────────────────────────────────────────────────


# ------------------------------------------------------------------
# Auto-register the tool on import.
# ------------------------------------------------------------------
_write_doc_tool = WriteDocumentTool()
register_tool(_write_doc_tool)

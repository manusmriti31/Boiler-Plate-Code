"""
Document Manager
================
CRUD operations for the flat-file document store.  Each "document"
is a Markdown file under ``documents/store/``.  The three default
documents are:

- **user_details.md** – Personal information about the user.
- **tasks.md** – Tasks and to-do items the user wants tracked.
- **memory.md** – General facts and things the assistant should remember.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Literal

import config
from utils.logger import get_logger

logger = get_logger(__name__)

# ------------------------------------------------------------------
# Allowed document names — extendable by adding new entries.
# ------------------------------------------------------------------
VALID_DOCUMENTS: list[str] = ["user_details", "tasks", "memory"]


class DocumentManager:
    """
    Manages reading and writing of Markdown documents used as the
    assistant's long-term memory.

    All files live in :pydata:`config.DOCUMENTS_DIR`.
    """

    def __init__(self, store_dir: Path | None = None) -> None:
        self._store_dir = store_dir or config.DOCUMENTS_DIR
        self._ensure_defaults_exist()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _doc_path(self, name: str) -> Path:
        """Return the filesystem path for a document name."""
        return self._store_dir / f"{name}.md"

    def _ensure_defaults_exist(self) -> None:
        """Create blank default documents if they do not yet exist."""
        # TODO: Define a dict of default templates for each document:
        #       "user_details" → "# User Details\n\n_Personal information..._\n"
        #       "tasks"        → "# Tasks\n\n_To-do items..._\n"
        #       "memory"       → "# Memory\n\n_Things to remember..._\n"
        #       Iterate through them, check if file exists, create if not.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 7
        '''
        defaults = {
            "user_details": (
                "# User Details\n\n"
                "_Personal information about the user._\n"
            ),
            "tasks": (
                "# Tasks\n\n"
                "_To-do items and tasks the user wants to track._\n"
            ),
            "memory": (
                "# Memory\n\n"
                "_Things the assistant should remember._\n"
            ),
        }
        for doc_name, template in defaults.items():
            path = self._doc_path(doc_name)
            if not path.exists():
                path.write_text(template, encoding="utf-8")
                logger.info("Created default document: %s", path)
        '''
        # ─────────────────────────────────────────────────────

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def read(self, name: str) -> str:
        """
        Read and return the full contents of a document.

        Parameters
        ----------
        name : str
            Document name (without ``.md`` extension).  Must be one
            of :pydata:`VALID_DOCUMENTS`.

        Returns
        -------
        str
            Document contents as a plain string.

        Raises
        ------
        ValueError
            If *name* is not a valid document name.
        """
        # TODO: Validate the name, get file path, read and return contents.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 7
        '''
        self._validate_name(name)
        path = self._doc_path(name)
        content = path.read_text(encoding="utf-8")
        logger.debug("Read document '%s' (%d chars).", name, len(content))
        return content
        '''
        # ─────────────────────────────────────────────────────

    def write(
        self,
        name: str,
        content: str,
        mode: Literal["append", "replace"] = "append",
    ) -> str:
        """
        Write content to a document.

        Parameters
        ----------
        name : str
            Document name.
        content : str
            Text to write.
        mode : {"append", "replace"}
            ``"append"`` adds content at the end with a timestamp;
            ``"replace"`` overwrites the entire file.

        Returns
        -------
        str
            Confirmation message describing what was done.
        """
        # TODO: Validate name, get path.
        #       If mode == "replace": overwrite file with content.
        #       If mode == "append": add a timestamped separator and content.
        #       Timestamp format: datetime.now().strftime("%Y-%m-%d %H:%M")
        #       Append format: "\n\n---\n_Added on {timestamp}_\n\n{content}\n"
        #       Return a confirmation message.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 7
        '''
        self._validate_name(name)
        path = self._doc_path(name)

        if mode == "replace":
            path.write_text(content, encoding="utf-8")
            msg = f"Replaced contents of '{name}'."
        else:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            entry = f"\n\n---\n_Added on {timestamp}_\n\n{content}\n"
            with path.open("a", encoding="utf-8") as fh:
                fh.write(entry)
            msg = f"Appended to '{name}'."

        logger.info(msg)
        return msg
        '''
        # ─────────────────────────────────────────────────────

    def read_all(self) -> dict[str, str]:
        """
        Read every valid document and return a mapping of
        ``{name: content}``.

        Returns
        -------
        dict[str, str]
            Mapping from document name to its full text content.
        """
        # TODO: Return a dict comprehension reading all VALID_DOCUMENTS.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 7
        '''
        return {name: self.read(name) for name in VALID_DOCUMENTS}
        '''
        # ─────────────────────────────────────────────────────

    def list_documents(self) -> list[str]:
        """Return the list of valid document names."""
        return list(VALID_DOCUMENTS)

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_name(name: str) -> None:
        if name not in VALID_DOCUMENTS:
            raise ValueError(
                f"Invalid document name '{name}'. "
                f"Must be one of: {VALID_DOCUMENTS}"
            )


# ------------------------------------------------------------------
# Module-level singleton for convenience.
# ------------------------------------------------------------------
doc_manager = DocumentManager()

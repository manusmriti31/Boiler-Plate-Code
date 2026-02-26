"""
Document RAG (Retrieval-Augmented Generation)
=============================================
Lightweight retrieval layer that loads all personal documents and
injects their contents as context into the LLM prompt.

Because the personal documents are relatively small (notes, tasks,
details), we use **full-content injection** rather than vector-based
chunking.  This keeps the architecture simple and avoids the need
for an embedding model or vector database.
"""

from __future__ import annotations

from documents.manager import doc_manager
from utils.logger import get_logger

logger = get_logger(__name__)


def build_context_prompt() -> str:
    """
    Read all documents and format them into a single context block
    that can be prepended to the system prompt.

    Returns
    -------
    str
        Formatted context string containing all document contents,
        clearly separated by headers.
    """
    # TODO: Call doc_manager.read_all() to get all documents.
    #       Format each document as:
    #           "=== Document: {doc_name} ===\n{content}\n"
    #       Join all sections with "\n" and return.
    # ─── YOUR CODE HERE ──────────────────────────────────────
    pass  # ← Fill in Step 8
    '''
    all_docs = doc_manager.read_all()

    sections: list[str] = []
    for doc_name, content in all_docs.items():
        sections.append(
            f"=== Document: {doc_name} ===\n{content}\n"
        )

    context = "\n".join(sections)
    logger.debug(
        "Built RAG context from %d documents (%d chars total).",
        len(all_docs),
        len(context),
    )
    return context
    '''
    # ─────────────────────────────────────────────────────────

"""
NVIDIA LLM Service
===================
Thin wrapper around the NVIDIA Build chat-completions API.
Provides a clean interface for the LangGraph agent to call the
Qwen 3.5 model with optional tool definitions.
"""

from __future__ import annotations

from typing import Any

import requests

import config
from utils.logger import get_logger

logger = get_logger(__name__)

# ------------------------------------------------------------------
# Constants
# ------------------------------------------------------------------
_CHAT_ENDPOINT = f"{config.NVIDIA_BASE_URL}/chat/completions"


class NvidiaLLMService:
    """
    Stateless service for interacting with the NVIDIA Build
    chat-completions endpoint.
    """

    def __init__(self) -> None:
        self._api_key: str = config.NVIDIA_API_KEY
        self._model: str = config.LLM_MODEL

        # TODO: Create the _headers dict with:
        #       - "Authorization": "Bearer {api_key}"
        #       - "Content-Type": "application/json"
        #       - "Accept": "application/json"
        # ─── YOUR CODE HERE ──────────────────────────────────
        '''
        self._headers: dict[str, str] = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        '''  # ← Fill in Step 4
        # ─────────────────────────────────────────────────────

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        temperature: float = 0.6,
        max_tokens: int = 4096,
    ) -> dict[str, Any]:
        """
        Send a chat-completion request to the NVIDIA Build API.

        Parameters
        ----------
        messages : list[dict]
            OpenAI-compatible list of message dicts
            (``{"role": "...", "content": "..."}``).
        tools : list[dict] | None
            Optional list of tool definitions the model may invoke.
        temperature : float
            Sampling temperature (default 0.6).
        max_tokens : int
            Maximum tokens in the response (default 4096).

        Returns
        -------
        dict
            The ``choices[0].message`` object from the API response,
            which contains ``role``, ``content``, and optionally
            ``tool_calls``.

        Raises
        ------
        RuntimeError
            If the API returns a non-2xx status code.
        """
        # TODO: Build the request payload dict with:
        #       - model, messages, max_tokens, temperature, top_p=0.95
        #       - stream=False
        #       - chat_template_kwargs={"enable_thinking": False}
        #       - Conditionally add tools + tool_choice="auto" if tools provided
        #
        # TODO: Send a POST request to _CHAT_ENDPOINT with headers and payload.
        #       Handle non-200 responses by raising RuntimeError.
        #       Parse the JSON and return choices[0].message.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 4
        
        '''
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.95,
            "stream": False,
            "chat_template_kwargs": {"enable_thinking": False},
        }

        # Only include tools when provided.
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        logger.info(
            "Sending chat request to NVIDIA Build (model=%s, msgs=%d).",
            self._model,
            len(messages),
        )

        response = requests.post(
            _CHAT_ENDPOINT,
            headers=self._headers,
            json=payload,
            timeout=120,
        )

        if response.status_code != 200:
            logger.error(
                "NVIDIA LLM API error %d: %s",
                response.status_code,
                response.text,
            )
            raise RuntimeError(
                f"NVIDIA LLM API returned status {response.status_code}: "
                f"{response.text}"
            )

        data = response.json()
        assistant_message = data["choices"][0]["message"]
        logger.debug("LLM response received (content length=%d).",
                      len(assistant_message.get("content") or ""))
        return assistant_message
        '''
        # ─────────────────────────────────────────────────────


# ------------------------------------------------------------------
# Module-level singleton for convenience.
# ------------------------------------------------------------------
llm_service = NvidiaLLMService()

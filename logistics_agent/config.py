"""Model provider selection for the logistics agent."""

from __future__ import annotations

import os
from typing import Union

from google.adk.models.base_llm import BaseLlm

ACTIVE_PROVIDER = "gemini"
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
DEFAULT_OPENROUTER_MODEL = "openrouter/openai/gpt-4.1-mini"


def build_model() -> Union[str, BaseLlm]:
    """Build the model configuration for ADK agents.

    Gemini uses the standard Google provider string. OpenRouter uses ADK's
    LiteLlm wrapper and requires the extensions extra to be installed.
    """
    provider = ACTIVE_PROVIDER
    if provider == "gemini":
        if not os.getenv("GOOGLE_API_KEY"):
            raise ValueError("Gemini provider requires GOOGLE_API_KEY")
        return DEFAULT_GEMINI_MODEL

    if provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OpenRouter provider requires OPENROUTER_API_KEY")
        try:
            from google.adk.models.lite_llm import LiteLlm
        except ImportError as exc:
            raise RuntimeError(
                "OpenRouter provider requires google-adk[extensions] to be installed"
            ) from exc
        return LiteLlm(model=DEFAULT_OPENROUTER_MODEL, api_key=api_key)

    raise ValueError(f"Unsupported model provider: {provider}")

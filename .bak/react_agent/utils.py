"""Utility helpers for model loading, message parsing, and environment checks."""

from __future__ import annotations

import os
from typing import Any, Dict, Tuple

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_openai import ChatOpenAI

try:  # Anthropic is optional but listed in extras.
    from langchain_anthropic import ChatAnthropic
except ImportError:  # pragma: no cover - optional dependency
    ChatAnthropic = None  # type: ignore[assignment]

try:  # Fireworks support is optional as well.
    from langchain_fireworks import ChatFireworks
except ImportError:  # pragma: no cover - optional dependency
    ChatFireworks = None  # type: ignore[assignment]


_PROVIDER_ENV_VARS: Dict[str, Tuple[str, ...]] = {
    "openai": ("OPENAI_API_KEY",),
    "anthropic": ("ANTHROPIC_API_KEY",),
    "fireworks": ("FIREWORKS_API_KEY",),
}


def split_model_name(fully_specified_name: str) -> Tuple[str, str]:
    """Return provider and model name from `provider/model` shorthand."""
    if "/" in fully_specified_name:
        provider, name = fully_specified_name.split("/", maxsplit=1)
    else:
        provider, name = "openai", fully_specified_name
    return provider.lower(), name


def ensure_model_environment(fully_specified_name: str) -> None:
    """Raise if required environment variables for the model provider are missing."""
    provider, _ = split_model_name(fully_specified_name)
    required_vars = _PROVIDER_ENV_VARS.get(provider, ())
    missing = [var for var in required_vars if not os.getenv(var)]
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(
            f"Missing credential environment variable(s): {joined}. "
            f"Set them before using the '{provider}' provider."
        )


def get_llm_model(model_name: str, *, temperature: float = 0.1, **kwargs: Any) -> BaseChatModel:
    """Return a chat model instance for the given provider/model name."""
    provider, name = split_model_name(model_name)
    config: Dict[str, Any] = {"temperature": temperature, **kwargs}

    if provider == "openai":
        return ChatOpenAI(model=name, **config)

    if provider == "anthropic":
        if ChatAnthropic is None:  # pragma: no cover - optional dependency
            raise ImportError(
                "langchain-anthropic is not installed. Install with `pip install langchain-anthropic`."
            )
        return ChatAnthropic(model=name, **config)

    if provider == "fireworks":
        if ChatFireworks is None:  # pragma: no cover - optional dependency
            raise ImportError(
                "langchain-fireworks is not installed. Install with `pip install langchain-fireworks`."
            )
        return ChatFireworks(model=name, **config)

    raise ValueError(f"Unsupported chat model provider: '{provider}'.")


def get_message_text(msg: BaseMessage) -> str:
    """Return the string content from a message, flattening structured payloads."""
    content = msg.content
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        return str(content.get("text", ""))
    fragments: list[str] = []
    for chunk in content:
        if isinstance(chunk, str):
            fragments.append(chunk)
        elif isinstance(chunk, dict):
            fragments.append(str(chunk.get("text", "")))
        else:
            text = getattr(chunk, "text", None)
            fragments.append(str(text) if text is not None else "")
    return "".join(fragments).strip()


def load_chat_model(fully_specified_name: str, **kwargs: Any) -> BaseChatModel:
    """Load a chat model from a fully specified provider/model string."""
    return get_llm_model(fully_specified_name, **kwargs)

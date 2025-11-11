import pytest

from react_agent.context import Context
from react_agent.utils import ensure_model_environment


def test_context_init() -> None:
    context = Context(model="openai/gpt-4o-mini")
    assert context.model == "openai/gpt-4o-mini"


def test_context_init_with_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MODEL", "openai/gpt-4o-mini")
    context = Context()
    assert context.model == "openai/gpt-4o-mini"


def test_context_init_with_env_vars_and_passed_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MODEL", "openai/gpt-4o-mini")
    context = Context(model="openai/gpt-5o-mini")
    assert context.model == "openai/gpt-5o-mini"


def test_ensure_model_environment_requires_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        ensure_model_environment("openai/gpt-4o-mini")


def test_ensure_model_environment_accepts_present_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    ensure_model_environment("openai/gpt-4o-mini")

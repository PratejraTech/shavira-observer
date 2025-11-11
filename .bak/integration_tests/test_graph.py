import pytest

from react_agent import graph
from react_agent.context import Context

pytestmark = pytest.mark.anyio


async def test_pilar_supervisor_structured_response(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    scenario = (
        "Our cross-disciplinary team hits delivery targets, yet retros feel quiet."
        " Junior engineers hesitate to challenge design calls, and meetings wrap without"
        " concrete follow-up actions."
    )

    result = await graph.ainvoke(
        {"input_text": scenario},
        context=Context(model="openai/gpt-5o-mini"),
    )

    assert "supervisor_synthesis" in result
    assert "original_weights" in result and len(result["original_weights"]) == 6  # 6 subgraphs now
    assert result["adjusted_weights"].keys() == result["original_weights"].keys()
    assert all(0.5 <= weight <= 1.2 for weight in result["adjusted_weights"].values())
    assert any(
        result["adjusted_weights"][pillar] > result["original_weights"][pillar]
        for pillar in result["original_weights"]
    )

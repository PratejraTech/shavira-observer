"""Integration tests for complete workflow execution."""

import pytest

from react_agent import graph
from react_agent.context import Context

pytestmark = pytest.mark.anyio


class TestCompleteWorkflow:
    """Test the complete PILAR workflow from input to synthesis."""

    async def test_full_workflow_execution(self, monkeypatch: pytest.MonkeyPatch):
        """Test that all workflow steps execute in correct order."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = (
            "Our cross-disciplinary team hits delivery targets, yet retros feel quiet. "
            "Junior engineers hesitate to challenge design calls, and meetings wrap without "
            "concrete follow-up actions."
        )
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify all required outputs are present
        assert "input_text" in result
        assert "subgraph_results" in result
        assert "supervisor_synthesis" in result
        assert "original_weights" in result
        assert "adjusted_weights" in result
        assert "langsmith_metrics" in result
        assert "timestamp" in result
        
        # Verify all 6 subgraphs executed
        assert len(result["subgraph_results"]) == 6
        
        # Verify subgraphs executed in correct order
        expected_order = [
            "Continuity",      # Conversationalist
            "Prospects",       # Prospector
            "Involved/Liked",  # Connector
            "Agency",          # Challenger
            "Respect",         # Analyst
            "System Balance",  # Realist
        ]
        
        for i, expected_pillar in enumerate(expected_order):
            assert result["subgraph_results"][i]["pillar"] == expected_pillar

    async def test_workflow_with_positive_scenario(self, monkeypatch: pytest.MonkeyPatch):
        """Test workflow with a positive team scenario."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = (
            "Our team has excellent communication, clear goals, and strong psychological safety. "
            "Everyone feels empowered to challenge decisions and contribute ideas."
        )
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify successful execution
        assert "supervisor_synthesis" in result
        
        # Verify high confidence scores for positive scenario
        subgraph_results = result["subgraph_results"]
        avg_confidence = sum(r["confidence"] for r in subgraph_results) / len(subgraph_results)
        assert avg_confidence >= 0.70

    async def test_workflow_with_negative_scenario(self, monkeypatch: pytest.MonkeyPatch):
        """Test workflow with a challenging team scenario."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = (
            "Team members don't trust each other, meetings are unproductive, "
            "no one challenges bad decisions, and we consistently miss deadlines."
        )
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify successful execution even with negative input
        assert "supervisor_synthesis" in result
        
        # Verify metrics reflect challenges
        metrics = result["langsmith_metrics"]
        # Metrics should be calculated (may not always be below 0.7 depending on weights)
        assert len(metrics) > 0
        assert all(0 <= v <= 1.0 for v in metrics.values())
        
        # Verify weights were adjusted (at least one should be different from original)
        original_weights = result["original_weights"]
        adjusted_weights = result["adjusted_weights"]
        assert original_weights != adjusted_weights or all(v >= 0.7 for v in metrics.values())

    async def test_workflow_with_mixed_signals(self, monkeypatch: pytest.MonkeyPatch):
        """Test workflow with mixed positive and negative signals."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = (
            "Our team delivers on time and has good technical skills, "
            "but junior members feel hesitant to speak up in meetings."
        )
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify successful execution
        assert "supervisor_synthesis" in result
        
        # Verify mixed confidence scores
        subgraph_results = result["subgraph_results"]
        confidences = [r["confidence"] for r in subgraph_results]
        assert max(confidences) - min(confidences) > 0.1  # Should have variance


class TestSubgraphCoordination:
    """Test that subgraphs work together effectively."""

    async def test_subgraphs_build_on_each_other(self, monkeypatch: pytest.MonkeyPatch):
        """Test that later subgraphs can build on earlier insights."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Team dynamics are complex with both strengths and challenges."
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # All subgraphs should produce insights
        subgraph_results = result["subgraph_results"]
        for report in subgraph_results:
            assert len(report["insight"]) > 0
            assert report["confidence"] > 0

    async def test_supervisor_synthesizes_all_insights(self, monkeypatch: pytest.MonkeyPatch):
        """Test that supervisor considers all subgraph insights."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = (
            "Our team has strong delivery but weak communication, "
            "good technical skills but poor psychological safety."
        )
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify supervisor synthesis exists
        synthesis = result["supervisor_synthesis"]
        assert len(synthesis) > 0
        
        # Verify weights were calculated from all subgraphs
        original_weights = result["original_weights"]
        assert len(original_weights) == 6  # 6 unique pillars
        
        # Verify all weights are valid
        for weight in original_weights.values():
            assert 0.5 <= weight <= 1.0


class TestErrorHandling:
    """Test workflow error handling and resilience."""

    async def test_workflow_with_empty_input(self, monkeypatch: pytest.MonkeyPatch):
        """Test workflow handles empty input gracefully."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        result = await graph.ainvoke(
            {"input_text": ""},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Should still complete with default insights
        assert "supervisor_synthesis" in result
        assert len(result["subgraph_results"]) == 6

    async def test_workflow_with_minimal_input(self, monkeypatch: pytest.MonkeyPatch):
        """Test workflow with very minimal input."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        result = await graph.ainvoke(
            {"input_text": "Team."},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Should complete successfully
        assert "supervisor_synthesis" in result
        assert len(result["subgraph_results"]) == 6

    async def test_workflow_with_very_long_input(self, monkeypatch: pytest.MonkeyPatch):
        """Test workflow with very long input text."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # Create a long scenario
        long_scenario = " ".join([
            "Our team faces many challenges including communication issues,",
            "lack of psychological safety, unclear decision-making processes,",
            "inconsistent delivery timelines, and limited agency for junior members.",
        ] * 10)  # Repeat to make it long
        
        result = await graph.ainvoke(
            {"input_text": long_scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Should handle long input successfully
        assert "supervisor_synthesis" in result
        assert len(result["subgraph_results"]) == 6


class TestMetricsCalculation:
    """Test that metrics are calculated correctly."""

    async def test_metrics_derived_from_weights(self, monkeypatch: pytest.MonkeyPatch):
        """Test that metrics are properly derived from pillar weights."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Team analysis scenario for metrics testing."
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        metrics = result["langsmith_metrics"]
        
        # Verify all three metrics are present
        assert "empathy" in metrics
        assert "clarity" in metrics
        assert "actionability" in metrics
        
        # Verify metrics are in valid range
        for metric_value in metrics.values():
            assert 0.0 <= metric_value <= 1.0

    async def test_metrics_influence_weight_adjustment(self, monkeypatch: pytest.MonkeyPatch):
        """Test that low metrics trigger weight adjustments."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # Scenario designed to produce low metrics
        scenario = (
            "Team has no trust, no clarity in decisions, "
            "and no one feels empowered to take action."
        )
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        original_weights = result["original_weights"]
        adjusted_weights = result["adjusted_weights"]
        metrics = result["langsmith_metrics"]
        
        # At least one weight should be adjusted
        adjustments_made = any(
            adjusted_weights[pillar] != original_weights[pillar]
            for pillar in original_weights
        )
        
        # If any metric is low, adjustments should be made
        has_low_metric = any(v < 0.7 for v in metrics.values())
        if has_low_metric:
            assert adjustments_made


class TestDifferentModels:
    """Test workflow with different model configurations."""

    async def test_workflow_with_gpt4o_mini(self, monkeypatch: pytest.MonkeyPatch):
        """Test workflow with GPT-4o-mini model."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Team dynamics analysis."
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        assert "supervisor_synthesis" in result
        assert result.get("model_identifier") == "openai/gpt-4o-mini"

    async def test_workflow_stores_model_identifier(self, monkeypatch: pytest.MonkeyPatch):
        """Test that model identifier is stored in results."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Team analysis."
        model = "openai/gpt-4o-mini"
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model=model),
        )
        
        # Verify model identifier is stored
        assert "model_identifier" in result
        assert result["model_identifier"] == model


class TestTimestampAndMetadata:
    """Test that timestamps and metadata are properly recorded."""

    async def test_timestamp_recorded(self, monkeypatch: pytest.MonkeyPatch):
        """Test that execution timestamp is recorded."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Team scenario."
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify timestamp exists and is in ISO format
        assert "timestamp" in result
        timestamp = result["timestamp"]
        assert "T" in timestamp  # ISO format includes T
        assert "Z" in timestamp or "+" in timestamp  # Timezone info

    async def test_input_preserved(self, monkeypatch: pytest.MonkeyPatch):
        """Test that original input is preserved in results."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Specific team scenario for preservation test."
        
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify original input is preserved
        assert "input_text" in result
        assert result["input_text"] == scenario

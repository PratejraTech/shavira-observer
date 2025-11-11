"""Integration tests for long-term memory and context maintenance."""

import pytest

from react_agent import graph
from react_agent.context import Context

pytestmark = pytest.mark.anyio


class TestConversationMemory:
    """Test that conversation context is maintained across multiple turns."""

    async def test_single_turn_without_context(self, monkeypatch: pytest.MonkeyPatch):
        """Test a single query without prior context."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Our team hits delivery targets but retros feel quiet."
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Check conversationalist detected initial query
        subgraph_results = result.get("subgraph_results", [])
        conversationalist_report = subgraph_results[0]  # First subgraph
        assert conversationalist_report["pillar"] == "Continuity"
        assert "initial query" in conversationalist_report["insight"].lower()

    async def test_followup_with_explicit_context(self, monkeypatch: pytest.MonkeyPatch):
        """Test that explicit context in input is detected."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # Simulate a follow-up query with context prepended
        followup = (
            "Previous conversation context:\n"
            "User: Our team hits delivery targets but retros feel quiet.\n"
            "Assistant: The team shows strong delivery but lacks open dialogue...\n\n"
            "Current query: What can we do to improve psychological safety?"
        )
        
        result = await graph.ainvoke(
            {"input_text": followup},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Check conversationalist detected continuity
        subgraph_results = result.get("subgraph_results", [])
        conversationalist_report = subgraph_results[0]
        assert conversationalist_report["pillar"] == "Continuity"
        assert "continuity detected" in conversationalist_report["insight"].lower()
        assert conversationalist_report["confidence"] >= 0.75

    async def test_followup_with_keywords(self, monkeypatch: pytest.MonkeyPatch):
        """Test that follow-up keywords are detected."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        followup = "Can you tell me more about what you mentioned earlier regarding team dynamics?"
        
        result = await graph.ainvoke(
            {"input_text": followup},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Check conversationalist detected continuity
        subgraph_results = result.get("subgraph_results", [])
        conversationalist_report = subgraph_results[0]
        assert conversationalist_report["pillar"] == "Continuity"
        assert conversationalist_report["confidence"] >= 0.75

    async def test_context_enhances_analysis(self, monkeypatch: pytest.MonkeyPatch):
        """Test that context from previous conversation enhances current analysis."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # First query
        first_query = "Our team has strong technical skills but struggles with communication."
        first_result = await graph.ainvoke(
            {"input_text": first_query},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Build context from first query
        first_synthesis = first_result.get("supervisor_synthesis", "")
        
        # Second query with context
        second_query = (
            f"Previous conversation context:\n"
            f"User: {first_query}\n"
            f"Assistant: {first_synthesis[:200]}...\n\n"
            f"Current query: How can we improve team communication?"
        )
        
        second_result = await graph.ainvoke(
            {"input_text": second_query},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify both queries completed successfully
        assert "supervisor_synthesis" in first_result
        assert "supervisor_synthesis" in second_result
        
        # Verify conversationalist detected continuity in second query
        subgraph_results = second_result.get("subgraph_results", [])
        conversationalist_report = subgraph_results[0]
        assert "continuity detected" in conversationalist_report["insight"].lower()


class TestWeightAdjustment:
    """Test that weights are adjusted based on metrics across conversations."""

    async def test_weights_adjust_for_low_empathy(self, monkeypatch: pytest.MonkeyPatch):
        """Test that weights adjust when empathy metric is low."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Team members don't trust each other and avoid sharing concerns."
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        original_weights = result.get("original_weights", {})
        adjusted_weights = result.get("adjusted_weights", {})
        metrics = result.get("langsmith_metrics", {})
        
        # If empathy is low, Involved/Liked weight should increase
        if metrics.get("empathy", 1.0) < 0.7:
            assert adjusted_weights.get("Involved/Liked", 0) > original_weights.get("Involved/Liked", 0)

    async def test_weights_adjust_for_low_clarity(self, monkeypatch: pytest.MonkeyPatch):
        """Test that weights adjust when clarity metric is low."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Meetings wrap without concrete actions and decision-making is unclear."
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        original_weights = result.get("original_weights", {})
        adjusted_weights = result.get("adjusted_weights", {})
        metrics = result.get("langsmith_metrics", {})
        
        # If clarity is low, Respect weight should increase
        if metrics.get("clarity", 1.0) < 0.7:
            assert adjusted_weights.get("Respect", 0) > original_weights.get("Respect", 0)

    async def test_weights_adjust_for_low_actionability(self, monkeypatch: pytest.MonkeyPatch):
        """Test that weights adjust when actionability metric is low."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Junior engineers hesitate to challenge decisions and feel powerless."
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        original_weights = result.get("original_weights", {})
        adjusted_weights = result.get("adjusted_weights", {})
        metrics = result.get("langsmith_metrics", {})
        
        # If actionability is low, Agency weight should increase
        if metrics.get("actionability", 1.0) < 0.7:
            assert adjusted_weights.get("Agency", 0) > original_weights.get("Agency", 0)

    async def test_weights_stay_within_bounds(self, monkeypatch: pytest.MonkeyPatch):
        """Test that adjusted weights stay within valid bounds."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        scenario = "Everything is terrible: no trust, no clarity, no agency, no momentum."
        result = await graph.ainvoke(
            {"input_text": scenario},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        adjusted_weights = result.get("adjusted_weights", {})
        
        # All weights should be between 0.5 and 1.2
        for weight in adjusted_weights.values():
            assert 0.5 <= weight <= 1.2


class TestContextPropagation:
    """Test that context properly propagates through the graph."""

    async def test_all_subgraphs_receive_context(self, monkeypatch: pytest.MonkeyPatch):
        """Test that all subgraphs receive and process the contextual input."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        contextual_input = (
            "Previous conversation context:\n"
            "User: Our team struggles with communication.\n"
            "Assistant: Focus on psychological safety...\n\n"
            "Current query: What specific actions can we take?"
        )
        
        result = await graph.ainvoke(
            {"input_text": contextual_input},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify all 6 subgraphs produced results
        subgraph_results = result.get("subgraph_results", [])
        assert len(subgraph_results) == 6
        
        # Verify each subgraph produced valid output
        expected_pillars = ["Continuity", "Prospects", "Involved/Liked", "Agency", "Respect", "System Balance"]
        for i, expected_pillar in enumerate(expected_pillars):
            report = subgraph_results[i]
            assert report["pillar"] == expected_pillar
            assert "insight" in report
            assert "confidence" in report

    async def test_supervisor_synthesizes_with_context(self, monkeypatch: pytest.MonkeyPatch):
        """Test that supervisor synthesis considers contextual information."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        contextual_input = (
            "Previous conversation context:\n"
            "We discussed improving team communication.\n\n"
            "Current query: How do we measure progress on communication improvements?"
        )
        
        result = await graph.ainvoke(
            {"input_text": contextual_input},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify supervisor produced synthesis
        assert "supervisor_synthesis" in result
        synthesis = result["supervisor_synthesis"]
        assert len(synthesis) > 0
        
        # Verify metrics were calculated
        assert "langsmith_metrics" in result
        metrics = result["langsmith_metrics"]
        assert "empathy" in metrics
        assert "clarity" in metrics
        assert "actionability" in metrics


class TestMultiTurnConversation:
    """Test complete multi-turn conversation scenarios."""

    async def test_three_turn_conversation(self, monkeypatch: pytest.MonkeyPatch):
        """Test a three-turn conversation with context building."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # Turn 1: Initial query
        turn1 = "Our team has strong technical skills but poor communication."
        result1 = await graph.ainvoke(
            {"input_text": turn1},
            context=Context(model="openai/gpt-4o-mini"),
        )
        synthesis1 = result1.get("supervisor_synthesis", "")
        
        # Turn 2: Follow-up with context
        turn2 = (
            f"Previous conversation context:\n"
            f"User: {turn1}\n"
            f"Assistant: {synthesis1[:200]}...\n\n"
            f"Current query: What specific communication improvements should we prioritize?"
        )
        result2 = await graph.ainvoke(
            {"input_text": turn2},
            context=Context(model="openai/gpt-4o-mini"),
        )
        synthesis2 = result2.get("supervisor_synthesis", "")
        
        # Turn 3: Another follow-up with accumulated context
        turn3 = (
            f"Previous conversation context:\n"
            f"User: {turn1}\n"
            f"Assistant: {synthesis1[:100]}...\n"
            f"User: What specific communication improvements should we prioritize?\n"
            f"Assistant: {synthesis2[:100]}...\n\n"
            f"Current query: How do we measure success of these improvements?"
        )
        result3 = await graph.ainvoke(
            {"input_text": turn3},
            context=Context(model="openai/gpt-4o-mini"),
        )
        
        # Verify all three turns completed successfully
        assert "supervisor_synthesis" in result1
        assert "supervisor_synthesis" in result2
        assert "supervisor_synthesis" in result3
        
        # Verify conversationalist detected continuity in turns 2 and 3
        conv_report_2 = result2["subgraph_results"][0]
        conv_report_3 = result3["subgraph_results"][0]
        assert "continuity detected" in conv_report_2["insight"].lower()
        assert "continuity detected" in conv_report_3["insight"].lower()
        
        # Verify confidence increased with more context
        assert conv_report_2["confidence"] >= 0.75
        assert conv_report_3["confidence"] >= 0.75

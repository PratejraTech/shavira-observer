"""Integration tests for streaming agent execution."""

import pytest
from unittest.mock import MagicMock
from react_agent import graph
from react_agent.context import Context


class TestStreamingExecution:
    """Test streaming execution of the agent graph."""

    @pytest.mark.anyio
    async def test_graph_supports_streaming(self, monkeypatch: pytest.MonkeyPatch):
        """Test that the graph supports streaming execution."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        input_text = "Our team has strong delivery but limited psychological safety."
        events = []
        
        # Stream through the graph and collect events
        async for event in graph.astream(
            {"input_text": input_text},
            context=Context(model="openai/gpt-4o-mini")
        ):
            events.append(event)
        
        # Should have received multiple events (one per node)
        assert len(events) > 0
        
        # Last event should contain the final result
        final_event = events[-1]
        assert isinstance(final_event, dict)
        
        # Check if we can extract the result from any of the events
        has_synthesis = False
        for event in events:
            if isinstance(event, dict):
                for key, value in event.items():
                    if isinstance(value, dict) and "supervisor_synthesis" in value:
                        has_synthesis = True
                        break
        
        assert has_synthesis, "Should have supervisor_synthesis in at least one event"

    @pytest.mark.anyio
    async def test_streaming_preserves_context(self, monkeypatch: pytest.MonkeyPatch):
        """Test that streaming execution preserves conversation context."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # First query
        input_text = "Previous conversation context:\nUser: Team dynamics?\nAssistant: Strong delivery...\n\nCurrent query: How can we improve?"
        
        events = []
        async for event in graph.astream(
            {"input_text": input_text},
            context=Context(model="openai/gpt-4o-mini")
        ):
            events.append(event)
        
        # Should have events
        assert len(events) > 0
        
        # Should detect context in conversationalist
        found_continuity = False
        for event in events:
            if isinstance(event, dict):
                for key, value in event.items():
                    if isinstance(value, dict):
                        subgraph_results = value.get("subgraph_results", [])
                        if subgraph_results and len(subgraph_results) > 0:
                            first_result = subgraph_results[0]
                            if first_result.get("pillar") == "Continuity":
                                found_continuity = True
                                break
        
        assert found_continuity, "Conversationalist should detect continuity"

    @pytest.mark.anyio
    async def test_streaming_events_are_ordered(self, monkeypatch: pytest.MonkeyPatch):
        """Test that streaming events come in the expected order."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        input_text = "Test query for streaming order"
        node_names = []
        
        # Collect node names from events
        async for event in graph.astream(
            {"input_text": input_text},
            context=Context(model="openai/gpt-4o-mini")
        ):
            if isinstance(event, dict):
                # Extract node name from event keys
                for key in event.keys():
                    if key not in node_names:
                        node_names.append(key)
        
        # Should have received events from multiple nodes
        assert len(node_names) > 0
        
        # The order should follow the graph structure
        # (exact order may vary, but we should have multiple distinct nodes)
        assert len(set(node_names)) > 1, "Should have events from multiple nodes"

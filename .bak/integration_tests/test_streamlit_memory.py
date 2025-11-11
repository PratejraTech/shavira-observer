"""Integration tests for Streamlit app memory and context management."""

import sys
from pathlib import Path
import pytest
from datetime import datetime

# Add the project root to sys.path to import streamlit_app
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class TestConversationContextBuilding:
    """Test the conversation context building functionality."""

    def test_build_context_with_empty_messages(self):
        """Test building context with no messages."""
        from streamlit_app import build_conversation_context
        
        messages = []
        context = build_conversation_context(messages)
        
        assert context == ""

    def test_build_context_with_single_message(self):
        """Test building context with a single message."""
        from streamlit_app import build_conversation_context
        
        messages = [
            {"role": "user", "content": "What are the team dynamics?"}
        ]
        context = build_conversation_context(messages)
        
        assert "User: What are the team dynamics?" in context

    def test_build_context_with_multiple_messages(self):
        """Test building context with multiple messages."""
        from streamlit_app import build_conversation_context
        
        messages = [
            {"role": "user", "content": "What are the team dynamics?"},
            {
                "role": "assistant",
                "content": "The team shows strong delivery...",
                "result": {"supervisor_synthesis": "The team shows strong delivery but lacks open dialogue."}
            },
            {"role": "user", "content": "How can we improve?"},
        ]
        context = build_conversation_context(messages)
        
        assert "User: What are the team dynamics?" in context
        assert "Assistant:" in context
        assert "User: How can we improve?" in context

    def test_build_context_limits_to_max_messages(self):
        """Test that context building limits to max_messages."""
        from streamlit_app import build_conversation_context
        
        messages = [
            {"role": "user", "content": f"Message {i}"}
            for i in range(10)
        ]
        
        context = build_conversation_context(messages, max_messages=3)
        
        # Should only include last 3 messages
        assert "Message 7" in context
        assert "Message 8" in context
        assert "Message 9" in context
        assert "Message 0" not in context
        assert "Message 1" not in context

    def test_build_context_truncates_long_synthesis(self):
        """Test that long assistant responses are truncated."""
        from streamlit_app import build_conversation_context
        
        long_synthesis = "A" * 500  # Very long synthesis
        messages = [
            {"role": "user", "content": "Question"},
            {
                "role": "assistant",
                "content": "Response",
                "result": {"supervisor_synthesis": long_synthesis}
            },
        ]
        
        context = build_conversation_context(messages)
        
        # Should be truncated to 200 chars + "..."
        assert len(context) < len(long_synthesis)
        assert "..." in context

    def test_build_context_handles_missing_result(self):
        """Test that context building handles messages without result field."""
        from streamlit_app import build_conversation_context
        
        messages = [
            {"role": "user", "content": "Question"},
            {"role": "assistant", "content": "Direct response without result"},
        ]
        
        context = build_conversation_context(messages)
        
        assert "User: Question" in context
        assert "Assistant: Direct response" in context

    def test_build_context_preserves_order(self):
        """Test that context preserves message order."""
        from streamlit_app import build_conversation_context
        
        messages = [
            {"role": "user", "content": "First"},
            {"role": "assistant", "content": "Second", "result": {"supervisor_synthesis": "Response One"}},
            {"role": "user", "content": "Third"},
            {"role": "assistant", "content": "Fourth", "result": {"supervisor_synthesis": "Response Two"}},
        ]
        
        context = build_conversation_context(messages)
        
        # Verify order is preserved (using synthesis content, not message content)
        first_pos = context.find("First")
        response_one_pos = context.find("Response One")
        third_pos = context.find("Third")
        response_two_pos = context.find("Response Two")
        
        assert first_pos < response_one_pos < third_pos < response_two_pos


class TestContextualInputFormatting:
    """Test how contextual input is formatted for the agent."""

    @pytest.mark.anyio
    async def test_ainvoke_with_no_history(self, monkeypatch: pytest.MonkeyPatch):
        """Test agent invocation without conversation history."""
        from streamlit_app import _ainvoke_agent
        
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        input_text = "What are the team dynamics?"
        conversation_history = ""
        
        result = await _ainvoke_agent(input_text, "openai/gpt-4o-mini", conversation_history)
        
        # Should execute successfully
        assert "supervisor_synthesis" in result

    @pytest.mark.anyio
    async def test_ainvoke_with_history(self, monkeypatch: pytest.MonkeyPatch):
        """Test agent invocation with conversation history."""
        from streamlit_app import _ainvoke_agent
        
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        input_text = "How can we improve?"
        conversation_history = (
            "User: What are the team dynamics?\n"
            "Assistant: The team shows strong delivery but lacks open dialogue..."
        )
        
        result = await _ainvoke_agent(input_text, "openai/gpt-4o-mini", conversation_history)
        
        # Should execute successfully with context
        assert "supervisor_synthesis" in result
        
        # Verify conversationalist detected continuity
        subgraph_results = result.get("subgraph_results", [])
        if subgraph_results:
            conversationalist_report = subgraph_results[0]
            # Should detect context reference
            assert conversationalist_report["pillar"] == "Continuity"

    @pytest.mark.anyio
    async def test_ainvoke_formats_context_correctly(self, monkeypatch: pytest.MonkeyPatch):
        """Test that context is formatted correctly in the input."""
        from streamlit_app import _ainvoke_agent
        
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        input_text = "Follow-up question"
        conversation_history = "Previous context"
        
        result = await _ainvoke_agent(input_text, "openai/gpt-4o-mini", conversation_history)
        
        # The input should have been formatted with context
        # Verify by checking conversationalist detected it
        subgraph_results = result.get("subgraph_results", [])
        conversationalist_report = subgraph_results[0]
        
        # Should have higher confidence due to context
        assert conversationalist_report["confidence"] >= 0.65


class TestMessageStorage:
    """Test message storage and retrieval patterns."""

    def test_message_structure_user(self):
        """Test user message structure."""
        message = {
            "role": "user",
            "content": "What are the team dynamics?"
        }
        
        assert message["role"] == "user"
        assert "content" in message
        assert len(message["content"]) > 0

    def test_message_structure_assistant(self):
        """Test assistant message structure with full result."""
        message = {
            "role": "assistant",
            "content": "The team shows strong delivery...",
            "result": {
                "supervisor_synthesis": "Full synthesis",
                "original_weights": {"Involved/Liked": 0.75},
                "adjusted_weights": {"Involved/Liked": 0.80},
                "langsmith_metrics": {"empathy": 0.75},
                "timestamp": datetime.now().isoformat()
            },
            "model": "openai/gpt-4o-mini",
            "timestamp": datetime.now().isoformat()
        }
        
        assert message["role"] == "assistant"
        assert "content" in message
        assert "result" in message
        assert "supervisor_synthesis" in message["result"]
        assert "model" in message
        assert "timestamp" in message

    def test_message_structure_error(self):
        """Test error message structure."""
        message = {
            "role": "assistant",
            "content": "Agent execution failed: Error message",
            "error": True
        }
        
        assert message["role"] == "assistant"
        assert message["error"] is True
        assert "failed" in message["content"].lower()


class TestConversationFlow:
    """Test the complete conversation flow patterns."""

    def test_single_turn_flow(self):
        """Test single turn conversation flow."""
        from streamlit_app import build_conversation_context
        
        # Simulate single turn
        messages = [
            {"role": "user", "content": "Initial question"},
            {
                "role": "assistant",
                "content": "Response",
                "result": {"supervisor_synthesis": "Detailed response"}
            }
        ]
        
        context = build_conversation_context(messages)
        
        assert "User: Initial question" in context
        assert "Assistant:" in context

    def test_multi_turn_flow(self):
        """Test multi-turn conversation flow."""
        from streamlit_app import build_conversation_context
        
        # Simulate multi-turn conversation
        messages = [
            {"role": "user", "content": "First question"},
            {"role": "assistant", "content": "First response", "result": {"supervisor_synthesis": "Response 1"}},
            {"role": "user", "content": "Follow-up question"},
            {"role": "assistant", "content": "Second response", "result": {"supervisor_synthesis": "Response 2"}},
            {"role": "user", "content": "Another follow-up"},
        ]
        
        context = build_conversation_context(messages)
        
        # Should include all messages
        assert "First question" in context
        assert "Follow-up question" in context
        assert "Another follow-up" in context

    def test_context_accumulation(self):
        """Test that context accumulates over multiple turns."""
        from streamlit_app import build_conversation_context
        
        messages = []
        
        # Add messages one by one
        messages.append({"role": "user", "content": "Turn 1"})
        context1 = build_conversation_context(messages)
        
        messages.append({"role": "assistant", "content": "Response 1", "result": {"supervisor_synthesis": "R1"}})
        context2 = build_conversation_context(messages)
        
        messages.append({"role": "user", "content": "Turn 2"})
        context3 = build_conversation_context(messages)
        
        # Each context should be longer than the previous
        assert len(context2) > len(context1)
        assert len(context3) > len(context2)


class TestContextEnhancement:
    """Test that context enhances subsequent queries."""

    @pytest.mark.anyio
    async def test_context_improves_relevance(self, monkeypatch: pytest.MonkeyPatch):
        """Test that context makes follow-up queries more relevant."""
        from streamlit_app import _ainvoke_agent, build_conversation_context
        
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # First query without context
        result1 = await _ainvoke_agent(
            "What about communication?",
            "openai/gpt-4o-mini",
            ""
        )
        
        # Build context from first query
        messages = [
            {"role": "user", "content": "Team dynamics analysis"},
            {"role": "assistant", "content": "Response", "result": result1}
        ]
        context = build_conversation_context(messages)
        
        # Second query with context
        result2 = await _ainvoke_agent(
            "What about communication?",
            "openai/gpt-4o-mini",
            context
        )
        
        # Both should complete successfully
        assert "supervisor_synthesis" in result1
        assert "supervisor_synthesis" in result2
        
        # Second query should detect continuity
        conv_report_2 = result2["subgraph_results"][0]
        assert conv_report_2["pillar"] == "Continuity"

    @pytest.mark.anyio
    async def test_context_maintains_topic_coherence(self, monkeypatch: pytest.MonkeyPatch):
        """Test that context helps maintain topic coherence."""
        from streamlit_app import _ainvoke_agent
        
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        # Establish context about a specific topic
        context = (
            "User: Our team struggles with psychological safety.\n"
            "Assistant: Focus on building trust and open communication..."
        )
        
        # Follow-up should be interpreted in context
        result = await _ainvoke_agent(
            "How do we measure improvement?",
            "openai/gpt-4o-mini",
            context
        )
        
        # Should complete successfully with context awareness
        assert "supervisor_synthesis" in result
        
        # Conversationalist should detect the context
        conv_report = result["subgraph_results"][0]
        assert conv_report["confidence"] >= 0.65


class TestEdgeCases:
    """Test edge cases in conversation management."""

    def test_empty_message_list(self):
        """Test handling of empty message list."""
        from streamlit_app import build_conversation_context
        
        context = build_conversation_context([])
        assert context == ""

    def test_malformed_message(self):
        """Test handling of malformed messages."""
        from streamlit_app import build_conversation_context
        
        messages = [
            {"role": "user"},  # Missing content
            {"content": "No role"},  # Missing role
        ]
        
        # Should handle gracefully without crashing
        try:
            context = build_conversation_context(messages)
            # If it doesn't crash, that's good
            assert isinstance(context, str)
        except (KeyError, AttributeError):
            # Expected if validation is strict
            pass

    def test_very_long_conversation(self):
        """Test handling of very long conversations."""
        from streamlit_app import build_conversation_context
        
        # Create 100 messages
        messages = []
        for i in range(100):
            messages.append({"role": "user", "content": f"Message {i}"})
            messages.append({
                "role": "assistant",
                "content": f"Response {i}",
                "result": {"supervisor_synthesis": f"Synthesis {i}"}
            })
        
        # Should only include last 5 messages by default
        context = build_conversation_context(messages, max_messages=5)
        
        # Should include recent messages
        assert "Message 99" in context or "Message 98" in context
        # Should not include old messages
        assert "Message 0" not in context
        assert "Message 1" not in context

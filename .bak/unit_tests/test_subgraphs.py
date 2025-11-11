"""Unit tests for individual PILAR subgraphs."""

import pytest

from react_agent.subgraphs import (
    analyst,
    challenger,
    connector,
    conversationalist,
    prospector,
    realist,
)


class TestConversationalistSubgraph:
    """Test the Conversationalist subgraph."""

    def test_detects_followup_conversation(self):
        """Test that conversationalist detects follow-up indicators."""
        state = {
            "input_text": "Can you tell me more about what you mentioned earlier?"
        }
        result = conversationalist.run(state)
        
        assert "subgraph_results" in result
        assert len(result["subgraph_results"]) == 1
        
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Continuity"
        assert "continuity detected" in report["insight"].lower()
        assert report["confidence"] >= 0.75

    def test_detects_context_reference(self):
        """Test that conversationalist detects explicit context references."""
        state = {
            "input_text": "Previous conversation context: We discussed team dynamics. Current query: What about leadership?"
        }
        result = conversationalist.run(state)
        
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Continuity"
        assert "continuity detected" in report["insight"].lower()
        assert report["confidence"] >= 0.75

    def test_initial_query_detection(self):
        """Test that conversationalist handles initial queries."""
        state = {
            "input_text": "Our team has been struggling with delivery timelines."
        }
        result = conversationalist.run(state)
        
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Continuity"
        assert "initial query" in report["insight"].lower()
        assert 0.60 <= report["confidence"] <= 0.85

    def test_multiple_followup_keywords(self):
        """Test with multiple follow-up keywords."""
        state = {
            "input_text": "You mentioned earlier that we should continue discussing this. Can you elaborate further?"
        }
        result = conversationalist.run(state)
        
        report = result["subgraph_results"][0]
        assert report["confidence"] >= 0.80  # Higher confidence with multiple keywords


class TestProspectorSubgraph:
    """Test the Prospector subgraph."""

    def test_detects_goal_clarity_signals(self):
        """Test prospector detects goal and momentum signals."""
        state = {
            "input_text": "Our team has clear goals and strong momentum towards delivery."
        }
        result = prospector.run(state)
        
        assert "subgraph_results" in result
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Prospects"
        assert report["confidence"] > 0.70

    def test_handles_ambiguous_input(self):
        """Test prospector with ambiguous input."""
        state = {
            "input_text": "The team exists."
        }
        result = prospector.run(state)
        
        report = result["subgraph_results"][0]
        assert 0.45 <= report["confidence"] <= 0.95


class TestConnectorSubgraph:
    """Test the Connector subgraph."""

    def test_detects_relationship_signals(self):
        """Test connector detects relational dynamics."""
        state = {
            "input_text": "Team members trust each other and feel safe sharing concerns."
        }
        result = connector.run(state)
        
        assert "subgraph_results" in result
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Involved/Liked"
        assert report["confidence"] > 0.70

    def test_handles_minimal_input(self):
        """Test connector with minimal relational content."""
        state = {
            "input_text": "The team works together."
        }
        result = connector.run(state)
        
        report = result["subgraph_results"][0]
        assert "insight" in report
        assert 0.45 <= report["confidence"] <= 0.95


class TestChallengerSubgraph:
    """Test the Challenger subgraph."""

    def test_detects_dissent_patterns(self):
        """Test challenger detects challenge culture."""
        state = {
            "input_text": "Team members feel empowered to challenge decisions and voice disagreements."
        }
        result = challenger.run(state)
        
        assert "subgraph_results" in result
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Agency"
        assert report["confidence"] >= 0.66

    def test_detects_lack_of_challenge(self):
        """Test challenger detects absence of challenge culture."""
        state = {
            "input_text": "Junior engineers hesitate to challenge design decisions."
        }
        result = challenger.run(state)
        
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Agency"
        assert "insight" in report


class TestAnalystSubgraph:
    """Test the Analyst subgraph."""

    def test_detects_decision_clarity(self):
        """Test analyst detects decision hygiene signals."""
        state = {
            "input_text": "Our decision-making process is clear and well-documented."
        }
        result = analyst.run(state)
        
        assert "subgraph_results" in result
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Respect"
        assert report["confidence"] >= 0.70

    def test_detects_process_issues(self):
        """Test analyst detects process problems."""
        state = {
            "input_text": "Meetings wrap without concrete follow-up actions."
        }
        result = analyst.run(state)
        
        report = result["subgraph_results"][0]
        assert report["pillar"] == "Respect"
        assert "insight" in report


class TestRealistSubgraph:
    """Test the Realist subgraph."""

    def test_grounds_against_reality(self):
        """Test realist grounds outputs against constraints."""
        state = {
            "input_text": "We hit delivery targets consistently despite resource constraints."
        }
        result = realist.run(state)
        
        assert "subgraph_results" in result
        report = result["subgraph_results"][0]
        assert report["pillar"] == "System Balance"
        assert report["confidence"] > 0.70

    def test_detects_delivery_challenges(self):
        """Test realist detects delivery reality."""
        state = {
            "input_text": "The team struggles to meet deadlines."
        }
        result = realist.run(state)
        
        report = result["subgraph_results"][0]
        assert report["pillar"] == "System Balance"
        assert "insight" in report


class TestSubgraphIntegration:
    """Test that all subgraphs follow the same interface."""

    @pytest.mark.parametrize(
        "subgraph_runner",
        [
            conversationalist.run,
            prospector.run,
            connector.run,
            challenger.run,
            analyst.run,
            realist.run,
        ],
    )
    def test_subgraph_returns_valid_structure(self, subgraph_runner):
        """Test that each subgraph returns the expected structure."""
        state = {"input_text": "Test input for team dynamics analysis."}
        result = subgraph_runner(state)
        
        assert "subgraph_results" in result
        assert len(result["subgraph_results"]) == 1
        
        report = result["subgraph_results"][0]
        assert "pillar" in report
        assert "insight" in report
        assert "confidence" in report
        assert isinstance(report["pillar"], str)
        assert isinstance(report["insight"], str)
        assert isinstance(report["confidence"], float)
        assert 0.0 <= report["confidence"] <= 1.0

    @pytest.mark.parametrize(
        "subgraph_runner",
        [
            conversationalist.run,
            prospector.run,
            connector.run,
            challenger.run,
            analyst.run,
            realist.run,
        ],
    )
    def test_subgraph_handles_empty_input(self, subgraph_runner):
        """Test that each subgraph handles empty input gracefully."""
        state = {"input_text": ""}
        result = subgraph_runner(state)
        
        assert "subgraph_results" in result
        report = result["subgraph_results"][0]
        assert "confidence" in report
        # Should still return a valid confidence score
        assert 0.0 <= report["confidence"] <= 1.0

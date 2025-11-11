#!/usr/bin/env python3
"""Test script for the LLM Router functionality."""

import asyncio
import json
from src.react_agent.llm_router import LLMRouter, RouteDecision


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_analysis(query: str, analysis):
    """Print routing analysis in a readable format."""
    print(f"\n📝 Query: {query}")
    print(f"   Length: {len(query.split())} words, {len(query.split('.'))} sentences")
    print(f"\n🎯 Decision: {analysis.decision.value.upper()}")
    print(f"   Complexity Score: {analysis.complexity_score:.3f}")
    print(f"   Confidence: {analysis.confidence:.3f}")
    
    print(f"\n💭 Reasoning:")
    for reason in analysis.reasoning:
        print(f"   • {reason}")
    
    if analysis.indicators:
        print(f"\n📊 Indicators:")
        for key, value in analysis.indicators.items():
            print(f"   • {key}: {value}")
    print()


async def test_router():
    """Test the LLM Router with various query types."""
    
    print_section("LLM Router Test Suite")
    print("\nTesting intelligent routing between Simple LLM and Agent Network")
    print("Default threshold: 0.4 (queries with complexity ≥ 0.4 use agent network)")
    
    # Initialize router
    router = LLMRouter(complexity_threshold=0.4)
    
    # Test cases organized by expected routing
    test_cases = {
        "Simple Queries (Expected: Simple LLM)": [
            "What is the PILAR framework?",
            "Hello, how are you?",
            "Define team dynamics",
            "What can you help me with?",
            "Explain the concept of agency",
        ],
        "Moderate Queries (Threshold Dependent)": [
            "How can we improve team collaboration?",
            "What are some tips for better communication?",
            "Our team needs help with goal setting",
            "How do I handle a difficult team member?",
        ],
        "Complex Scenarios (Expected: Agent Network)": [
            "Our development team has been experiencing communication breakdowns for the past 3 months. The senior developers feel their expertise isn't valued, junior developers are hesitant to speak up in meetings, and our sprint retrospectives have become tense. How can we improve this situation?",
            "We have a cross-functional team with members from engineering, design, and product. There's constant friction between the groups, deadlines are being missed, and people are working overtime but still falling behind. The manager is overwhelmed and team morale is at an all-time low.",
            "Our remote team is struggling. People feel disconnected, communication is fragmented across too many tools, some team members dominate discussions while others never speak up, and there's a growing sense that leadership doesn't understand our challenges.",
            "The team has high turnover, new members struggle to onboard, processes are unclear and inconsistent, people are burned out from constant firefighting, and there's no clear vision for where we're heading as a team.",
        ],
    }
    
    # Track statistics
    stats = {
        "total": 0,
        "simple_llm": 0,
        "agent_network": 0,
        "complexity_scores": []
    }
    
    # Test each category
    for category, queries in test_cases.items():
        print_section(category)
        
        for query in queries:
            analysis = router.analyze_query(query)
            print_analysis(query, analysis)
            
            # Update statistics
            stats["total"] += 1
            stats["complexity_scores"].append(analysis.complexity_score)
            if analysis.decision == RouteDecision.SIMPLE_LLM:
                stats["simple_llm"] += 1
            else:
                stats["agent_network"] += 1
    
    # Test threshold sensitivity
    print_section("Threshold Sensitivity Analysis")
    
    test_query = "How can we improve team collaboration?"
    print(f"\n📝 Test Query: {test_query}\n")
    
    thresholds = [0.2, 0.3, 0.4, 0.5, 0.6]
    print("Threshold | Decision      | Complexity | Confidence")
    print("-" * 60)
    
    for threshold in thresholds:
        router_test = LLMRouter(complexity_threshold=threshold)
        analysis = router_test.analyze_query(test_query)
        decision_str = "Agent Network" if analysis.decision == RouteDecision.AGENT_NETWORK else "Simple LLM"
        print(f"   {threshold:.1f}    | {decision_str:13} | {analysis.complexity_score:.3f}      | {analysis.confidence:.3f}")
    
    # Print overall statistics
    print_section("Overall Statistics")
    
    avg_complexity = sum(stats["complexity_scores"]) / len(stats["complexity_scores"])
    simple_pct = (stats["simple_llm"] / stats["total"]) * 100
    network_pct = (stats["agent_network"] / stats["total"]) * 100
    
    print(f"\n📊 Test Results:")
    print(f"   Total Queries: {stats['total']}")
    print(f"   Simple LLM: {stats['simple_llm']} ({simple_pct:.1f}%)")
    print(f"   Agent Network: {stats['agent_network']} ({network_pct:.1f}%)")
    print(f"   Average Complexity: {avg_complexity:.3f}")
    print(f"   Min Complexity: {min(stats['complexity_scores']):.3f}")
    print(f"   Max Complexity: {max(stats['complexity_scores']):.3f}")
    
    # Pattern detection analysis
    print_section("Pattern Detection Analysis")
    
    pattern_tests = {
        "Simple Patterns": {
            "greeting": "Hello, how are you today?",
            "definition": "What is the PILAR framework?",
            "general_question": "What are the benefits of team collaboration?",
            "status_check": "What can you help me with?"
        },
        "Complex Patterns": {
            "team_dynamics": "Our team is struggling with collaboration",
            "conflict": "There's tension between team members",
            "organizational": "Our company culture needs improvement",
            "emotional": "The team is frustrated and burned out",
            "pilar_specific": "We need better prospects alignment and agency"
        }
    }
    
    for category, patterns in pattern_tests.items():
        print(f"\n{category}:")
        for pattern_name, query in patterns.items():
            analysis = router.analyze_query(query)
            decision_icon = "🔵" if analysis.decision == RouteDecision.SIMPLE_LLM else "🟢"
            print(f"   {decision_icon} {pattern_name:20} → {analysis.decision.value:15} (complexity: {analysis.complexity_score:.3f})")
    
    # Edge cases
    print_section("Edge Cases")
    
    edge_cases = [
        ("Empty-ish query", "hi"),
        ("Very long simple", "What is the PILAR framework? " * 20),
        ("Short complex", "Team conflict, burnout, no processes, high turnover, unclear goals"),
        ("Mixed signals", "Hello! Our team is struggling with communication and we need help"),
    ]
    
    for case_name, query in edge_cases:
        analysis = router.analyze_query(query)
        print(f"\n{case_name}:")
        print(f"   Query: {query[:80]}{'...' if len(query) > 80 else ''}")
        print(f"   Decision: {analysis.decision.value} (complexity: {analysis.complexity_score:.3f})")
        print(f"   Key indicators: {', '.join(f'{k}={v}' for k, v in list(analysis.indicators.items())[:3])}")
    
    print_section("Test Complete")
    print("\n✅ All routing tests completed successfully!")
    print("\n💡 Key Takeaways:")
    print("   • Simple queries (greetings, definitions) → Simple LLM")
    print("   • Complex scenarios (team dynamics, conflicts) → Agent Network")
    print("   • Threshold can be tuned based on use case")
    print("   • Router provides detailed reasoning for transparency")
    print("\n📚 See LLM_ROUTER.md for complete documentation")
    print()


if __name__ == "__main__":
    asyncio.run(test_router())

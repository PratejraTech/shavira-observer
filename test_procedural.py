#!/usr/bin/env python3
"""
Test script to demonstrate procedural programming vs LLM routing.
"""

import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from llm import llm
from langchain_core.messages import HumanMessage

def test_procedural_handling():
    """Test procedural handling for simple queries."""
    print("🧪 Testing Procedural Programming vs LLM Routing")
    print("=" * 60)
    
    # Test cases for procedural handling
    simple_queries = [
        "Hello",
        "What can you do?",
        "Help me",
        "System status",
        "What are your capabilities?",
        "Investment help",
        "OSINT analysis"
    ]
    
    # Test cases for LLM routing
    complex_queries = [
        "Analyze the S&P 500 and provide investment advice with risk management strategies",
        "Research Tesla stock performance and market trends",
        "Compare different investment strategies for retirement planning"
    ]
    
    print("\n🔧 Testing Procedural Handling (No LLM calls):")
    print("-" * 50)
    
    for query in simple_queries:
        print(f"\n📝 Query: '{query}'")
        try:
            response = llm.invoke([HumanMessage(content=query)])
            print(f"✅ Response: {response.content[:100]}...")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n🤖 Testing LLM Routing (Complex queries):")
    print("-" * 50)
    
    for query in complex_queries:
        print(f"\n📝 Query: '{query}'")
        try:
            response = llm.invoke([HumanMessage(content=query)])
            print(f"✅ Response: {response.content[:100]}...")
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_procedural_handling()

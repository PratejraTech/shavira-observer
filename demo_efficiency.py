#!/usr/bin/env python3
"""
Demo script showing efficiency gains from procedural programming vs LLM calls.
"""

import sys
import time
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from llm import llm
from langchain_core.messages import HumanMessage

def benchmark_queries():
    """Benchmark procedural vs LLM handling."""
    print("⚡ Efficiency Benchmark: Procedural vs LLM Routing")
    print("=" * 60)
    
    # Simple queries that should use procedural handling
    simple_queries = [
        "Hello",
        "What can you do?",
        "System status",
        "Help",
        "Investment help"
    ]
    
    # Complex queries that require LLM
    complex_queries = [
        "Analyze the current market conditions and provide investment recommendations",
        "Research the impact of AI on financial markets and investment strategies",
        "Compare traditional vs modern portfolio management approaches"
    ]
    
    print("\n🔧 Procedural Handling (Fast - No API calls):")
    print("-" * 50)
    
    start_time = time.time()
    for i, query in enumerate(simple_queries, 1):
        print(f"{i}. Testing: '{query}'")
        try:
            response = llm.invoke([HumanMessage(content=query)])
            print(f"   ✅ Response length: {len(response.content)} chars")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    procedural_time = time.time() - start_time
    print(f"\n⏱️  Total procedural time: {procedural_time:.2f} seconds")
    print(f"📊 Average per query: {procedural_time/len(simple_queries):.3f} seconds")
    
    print("\n🤖 LLM Routing (Slower - API calls required):")
    print("-" * 50)
    
    start_time = time.time()
    for i, query in enumerate(complex_queries, 1):
        print(f"{i}. Testing: '{query}'")
        try:
            response = llm.invoke([HumanMessage(content=query)])
            print(f"   ✅ Response length: {len(response.content)} chars")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    llm_time = time.time() - start_time
    print(f"\n⏱️  Total LLM time: {llm_time:.2f} seconds")
    print(f"📊 Average per query: {llm_time/len(complex_queries):.3f} seconds")
    
    print(f"\n📈 Efficiency Comparison:")
    print(f"   🔧 Procedural: {procedural_time:.2f}s for {len(simple_queries)} queries")
    print(f"   🤖 LLM: {llm_time:.2f}s for {len(complex_queries)} queries")
    print(f"   ⚡ Speed advantage: {llm_time/procedural_time:.1f}x faster for simple queries")

def demonstrate_hybrid_approach():
    """Demonstrate the hybrid approach in action."""
    print("\n🔄 Hybrid Approach Demonstration")
    print("=" * 60)
    
    test_cases = [
        ("Simple greeting", "Hello there!"),
        ("Capability inquiry", "What are your capabilities?"),
        ("System check", "How are you doing?"),
        ("Investment question", "Can you help with investment analysis?"),
        ("Complex analysis", "Analyze the S&P 500 performance and provide detailed investment recommendations"),
        ("OSINT inquiry", "What OSINT tools do you have?"),
        ("Complex research", "Research the relationship between interest rates and stock market performance")
    ]
    
    for category, query in test_cases:
        print(f"\n📝 {category}: '{query}'")
        try:
            response = llm.invoke([HumanMessage(content=query)])
            print(f"   ✅ Handled successfully")
            print(f"   📄 Response preview: {response.content[:80]}...")
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    benchmark_queries()
    demonstrate_hybrid_approach()

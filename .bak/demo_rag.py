#!/usr/bin/env python3
"""Demonstration script for the PILAR Retrieval Agent with RAG capabilities.

This script shows how the retrieval subagent enhances the PILAR system by
providing relevant context from the Weaviate knowledge base.
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def demo_rag_pipeline():
    """Demonstrate the RAG-enhanced PILAR pipeline."""
    print("🚀 PILAR Retrieval Agent Demo")
    print("=" * 50)
    
    # Check environment
    if not os.getenv("WEAVIATE_URL") or not os.getenv("WEAVIATE_API_KEY"):
        print("❌ Please set WEAVIATE_URL and WEAVIATE_API_KEY environment variables")
        return
    
    try:
        from src.react_agent.graph import graph
        
        # Example queries that would benefit from RAG
        demo_queries = [
            {
                "input_text": "Our team is struggling with collaboration. What does the PILAR model suggest for improving team dynamics?",
                "description": "Team collaboration challenges"
            },
            {
                "input_text": "How can we improve respect and agency in our development team? What are the key principles from PILAR?",
                "description": "Respect and agency improvement"
            },
            {
                "input_text": "We need better prospects alignment. What does PILAR recommend for team vision and goals?",
                "description": "Prospects alignment"
            }
        ]
        
        for i, demo in enumerate(demo_queries, 1):
            print(f"\n📋 Demo {i}: {demo['description']}")
            print("-" * 40)
            print(f"Query: {demo['input_text']}")
            print("\n🔄 Processing with PILAR + RAG...")
            
            # Run the graph
            result = await graph.ainvoke(demo)
            
            # Display results
            subgraph_results = result.get('subgraph_results', [])
            print(f"\n📊 Analysis Results ({len(subgraph_results)} insights):")
            
            for j, insight in enumerate(subgraph_results, 1):
                pillar = insight.get('pillar', 'Unknown')
                confidence = insight.get('confidence', 0)
                insight_text = insight.get('insight', 'No insight')
                
                print(f"\n{j}. [{pillar}] (Confidence: {confidence:.2f})")
                print(f"   {insight_text}")
            
            # Check if retrieval context was used
            if 'retrieval_context' in result and result['retrieval_context']:
                context_length = len(result['retrieval_context'])
                print(f"\n🎯 RAG Context Retrieved: {context_length} characters")
                print(f"📄 Context Preview: {result['retrieval_context'][:150]}...")
            
            print("\n" + "="*50)
    
    except Exception as e:
        print(f"❌ Demo failed: {e}")


async def demo_retrieval_only():
    """Demonstrate just the retrieval capabilities."""
    print("\n🔍 Retrieval-Only Demo")
    print("=" * 30)
    
    try:
        from src.react_agent.weaviate_client import get_weaviate_client
        
        client = get_weaviate_client()
        
        queries = [
            "PILAR collaboration model",
            "team dynamics and respect",
            "prospects alignment in teams"
        ]
        
        for query in queries:
            print(f"\n🔍 Query: '{query}'")
            
            # Search for relevant documents
            results = client.search(query, limit=3, search_type="bm25")
            print(f"📊 Found {len(results)} relevant documents")
            
            for i, result in enumerate(results, 1):
                theme = result.get('theme', 'Unknown')
                source = result.get('source_docs', 'Unknown')
                question = result.get('question', 'No question')
                print(f"  {i}. [{theme}] {source}")
                print(f"     Q: {question[:80]}...")
            
            # Get formatted context
            context = client.get_context_for_query(query, max_context_length=500, search_type="bm25")
            print(f"📄 Context: {context[:100]}...")
    
    except Exception as e:
        print(f"❌ Retrieval demo failed: {e}")


async def main():
    """Run all demonstrations."""
    print("🧪 PILAR Retrieval Agent Demonstrations")
    print("This demo shows how the retrieval subagent enhances PILAR with RAG capabilities.")
    print("The system can now access the Weaviate knowledge base to provide relevant context.")
    
    await demo_retrieval_only()
    await demo_rag_pipeline()
    
    print("\n✅ Demo completed!")
    print("\n💡 Key Features Demonstrated:")
    print("   • Weaviate knowledge base integration")
    print("   • BM25 keyword search for relevant context")
    print("   • RAG-enhanced PILAR analysis")
    print("   • Context-aware team collaboration insights")


if __name__ == "__main__":
    asyncio.run(main())

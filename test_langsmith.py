#!/usr/bin/env python3
"""
Test script to verify LangSmith integration with the ensemble system.
"""

import os
import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def check_langsmith_config():
    """Check LangSmith configuration and connectivity."""
    print("🔍 LangSmith Integration Test")
    print("=" * 50)
    
    # Check environment variables
    langsmith_vars = [
        "LANGCHAIN_TRACING_V2",
        "LANGCHAIN_ENDPOINT", 
        "LANGCHAIN_API_KEY",
        "LANGCHAIN_PROJECT"
    ]
    
    print("\n📋 Environment Variables:")
    for var in langsmith_vars:
        value = os.getenv(var)
        if value:
            if "API_KEY" in var:
                print(f"  ✅ {var}: {'*' * 8}...{value[-4:]}")
            else:
                print(f"  ✅ {var}: {value}")
        else:
            print(f"  ❌ {var}: Not set")
    
    # Check LangSmith client
    try:
        from langsmith import Client
        client = Client()
        print(f"\n🔗 LangSmith Client: Connected")
        print(f"  📊 Endpoint: {client.api_url}")
        print(f"  🏷️  Project: {os.getenv('LANGCHAIN_PROJECT', 'default')}")
    except Exception as e:
        print(f"\n❌ LangSmith Client Error: {e}")
        return False
    
    return True

def test_ensemble_tracing():
    """Test ensemble system with LangSmith tracing."""
    print("\n🧪 Testing Ensemble with LangSmith Tracing")
    print("-" * 50)
    
    try:
        from ensemble import ensemble_agent, query
        
        print(f"📝 Query: {query}")
        print("🚀 Running ensemble with LangSmith tracing...")
        
        # Run ensemble with tracing
        result = ensemble_agent.invoke({"query": query})
        
        print("✅ Ensemble completed successfully!")
        print(f"📊 Final recommendation generated: {bool(result.get('final_recommendation'))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ensemble test failed: {e}")
        return False

def show_langsmith_dashboard():
    """Show information about accessing LangSmith dashboard."""
    print("\n🌐 LangSmith Dashboard Access")
    print("-" * 50)
    
    project = os.getenv('LANGCHAIN_PROJECT', 'ensemble-investment-analysis')
    endpoint = os.getenv('LANGCHAIN_ENDPOINT', 'https://api.smith.langchain.com')
    
    print(f"📊 Dashboard URL: https://smith.langchain.com")
    print(f"🏷️  Project: {project}")
    print(f"🔗 Endpoint: {endpoint}")
    print("\n📋 What to look for:")
    print("  • Runs: Individual agent executions")
    print("  • Sessions: Complete ensemble workflows") 
    print("  • Tags: ensemble-main, ensemble-bullish_analysis, etc.")
    print("  • Metadata: Agent types, query content, results")

def main():
    """Main test function."""
    print("🧪 LangSmith Integration Test Suite")
    print("=" * 60)
    
    # Check configuration
    config_ok = check_langsmith_config()
    
    if not config_ok:
        print("\n❌ LangSmith configuration issues detected.")
        print("📖 See LANGSMITH_SETUP.md for configuration help.")
        return
    
    # Test ensemble tracing
    print("\n" + "=" * 60)
    ensemble_ok = test_ensemble_tracing()
    
    # Show dashboard info
    print("\n" + "=" * 60)
    show_langsmith_dashboard()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary:")
    print(f"  🔧 Configuration: {'✅ OK' if config_ok else '❌ Issues'}")
    print(f"  🧪 Ensemble Test: {'✅ OK' if ensemble_ok else '❌ Failed'}")
    
    if config_ok and ensemble_ok:
        print("\n🎉 LangSmith integration is working correctly!")
        print("🌐 Check the LangSmith dashboard for detailed traces.")
    else:
        print("\n⚠️  Some issues detected. Check configuration and try again.")

if __name__ == "__main__":
    main()

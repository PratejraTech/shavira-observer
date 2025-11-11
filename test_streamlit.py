#!/usr/bin/env python3
"""
Test script for the Streamlit application.
This script verifies that all imports work correctly.
"""

import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def test_imports():
    """Test that all required imports work."""
    try:
        print("Testing imports...")
        
        # Test basic imports
        import streamlit as st
        print("✅ Streamlit imported successfully")
        
        import pandas as pd
        print("✅ Pandas imported successfully")
        
        import plotly.express as px
        import plotly.graph_objects as go
        print("✅ Plotly imported successfully")
        
        import networkx as nx
        print("✅ NetworkX imported successfully")
        
        # Test our agent system imports
        from app import run_simple_demo, run_osint_demo
        print("✅ Agent system imports successful")
        
        from orchestrator import WorkflowOrchestrator
        print("✅ Orchestrator imported successfully")
        
        from models import MultiAgentState
        print("✅ Models imported successfully")
        
        from osint_agent import OSINTAgent
        print("✅ OSINT Agent imported successfully")
        
        print("\n🎉 All imports successful! Streamlit app should work correctly.")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_streamlit_app():
    """Test that the Streamlit app can be imported."""
    try:
        print("\nTesting Streamlit app import...")
        
        # Import the streamlit app
        import streamlit_app
        print("✅ Streamlit app imported successfully")
        
        # Test that main function exists
        if hasattr(streamlit_app, 'main'):
            print("✅ Main function found")
        else:
            print("❌ Main function not found")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Streamlit app import error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Streamlit Application")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    if imports_ok:
        # Test streamlit app
        app_ok = test_streamlit_app()
        
        if app_ok:
            print("\n🎉 All tests passed! You can now run:")
            print("   streamlit run streamlit_app.py")
        else:
            print("\n❌ Streamlit app test failed")
    else:
        print("\n❌ Import tests failed")

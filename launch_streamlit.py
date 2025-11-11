#!/usr/bin/env python3
"""
Launch script for the Streamlit Agent Network Interface.
This script provides an easy way to start the Streamlit app.
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Launch the Streamlit app."""
    print("🚀 Launching Streamlit Agent Network Interface...")
    print("📊 This will open a web interface to track agent interactions")
    print("🌐 The app will be available at: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the server")
    print()
    
    # Check if streamlit is installed
    try:
        import streamlit
        print(f"✅ Streamlit {streamlit.__version__} found")
    except ImportError:
        print("❌ Streamlit not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "streamlit"], check=True)
        print("✅ Streamlit installed")
    
    # Check if the app file exists
    app_file = Path("streamlit_app.py")
    if not app_file.exists():
        print(f"❌ {app_file} not found!")
        return 1
    
    print(f"✅ Found {app_file}")
    
    # Launch streamlit
    try:
        print("🚀 Starting Streamlit server...")
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ], check=True)
    except KeyboardInterrupt:
        print("\n⏹️  Streamlit server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error launching Streamlit: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
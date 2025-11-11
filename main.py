"""
Main entry point for the sophisticated multi-agent system.

This module provides access to advanced LangGraph multi-agent workflows
with intelligent coordination, monitoring, and optimization capabilities.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from app import main

if __name__ == "__main__":
    main()

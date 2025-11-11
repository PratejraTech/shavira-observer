#!/usr/bin/env python3
"""
Simple script to view the latest generated ensemble report.
"""

import os
import webbrowser
from pathlib import Path
import subprocess
import sys

def find_latest_report():
    """Find the latest generated HTML report."""
    html_dir = Path("outputs/html")
    if not html_dir.exists():
        print("❌ No HTML reports directory found")
        return None
    
    html_files = list(html_dir.glob("ensemble_report_*.html"))
    if not html_files:
        print("❌ No ensemble reports found")
        return None
    
    # Sort by modification time and get the latest
    latest_file = max(html_files, key=lambda f: f.stat().st_mtime)
    return latest_file

def view_report():
    """View the latest ensemble report."""
    latest_report = find_latest_report()
    if not latest_report:
        return
    
    print(f"📄 Opening latest report: {latest_report.name}")
    print(f"📁 Full path: {latest_report.absolute()}")
    
    # Try to open in browser
    try:
        webbrowser.open(f"file://{latest_report.absolute()}")
        print("✅ Report opened in browser")
    except Exception as e:
        print(f"❌ Could not open in browser: {e}")
        print(f"📂 You can manually open: {latest_report.absolute()}")

def list_reports():
    """List all available reports."""
    html_dir = Path("outputs/html")
    markdown_dir = Path("outputs/markdown")
    
    print("📊 Available Reports:")
    print("=" * 50)
    
    if html_dir.exists():
        html_files = list(html_dir.glob("ensemble_report_*.html"))
        if html_files:
            print("🌐 HTML Reports:")
            for f in sorted(html_files, key=lambda x: x.stat().st_mtime, reverse=True):
                print(f"  • {f.name}")
    
    if markdown_dir.exists():
        md_files = list(markdown_dir.glob("ensemble_report_*.md"))
        if md_files:
            print("\n📝 Markdown Reports:")
            for f in sorted(md_files, key=lambda x: x.stat().st_mtime, reverse=True):
                print(f"  • {f.name}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        list_reports()
    else:
        view_report()

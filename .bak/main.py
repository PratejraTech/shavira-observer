"""Main entry point for running the Streamlit application."""

import subprocess
import sys


def main() -> None:
    """Launch the Streamlit app."""
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "streamlit_app.py"],
            check=True,
        )
    except FileNotFoundError:
        print(
            "Error: streamlit is not installed. Please install it with "
            "'pip install streamlit'",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
"""
Example: Run Streamlit web interface.
"""

import subprocess
import sys
import os
from pathlib import Path


def main():
    """Run Streamlit app."""
    
    app_path = Path(__file__).parent.parent / "src" / "app_leaf_gan.py"
    
    if not app_path.exists():
        print(f"Error: Streamlit app not found at {app_path}")
        sys.exit(1)
    
    print("Starting Streamlit application...")
    print("Open your browser to: http://localhost:8501")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Run streamlit
    os.system(f"streamlit run {app_path}")


if __name__ == "__main__":
    main()

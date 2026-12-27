"""Compatibility entry point for the three-edition tool."""
import runpy, sys
from pathlib import Path
tools = Path(__file__).resolve().parents[1] / "multiscale"
sys.path.insert(0, str(tools))
if __name__ == "__main__":
    runpy.run_path(str(tools / "transport.py"), run_name="__main__")

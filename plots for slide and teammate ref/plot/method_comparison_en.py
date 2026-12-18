"""Draw only the English method comparison table (method_comparison_en.png).

All table content and layout live in method_comparison.py, next to this file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from method_comparison import EN, draw  # noqa: E402

draw(EN, "method_comparison_en.png")

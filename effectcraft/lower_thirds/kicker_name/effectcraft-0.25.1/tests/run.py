#!/usr/bin/env python3
"""Test for the Kicker Name Lower Third. Free: no GPU; reads the text back with tesseract (brew install tesseract).

  python3 effectcraft/lower_thirds/kicker_name/effectcraft-0.25.1/tests/run.py --effectcraft-cli PATH

The checks are the lower thirds' shared ones (tools/lttest.py: text, place, no role, long text, timing, Accent, Shadow, fonts,
Duration). The name and the tag's role in capitals.
"""
import pathlib
import sys

ROOT = next(p for p in pathlib.Path(__file__).resolve().parents if (p / "tools" / "render.py").is_file())
sys.path.insert(0, str(ROOT / "tools"))
from lttest import run  # noqa: E402

run(__file__, upper_name=True, upper_role=True)

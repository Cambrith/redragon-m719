#!/usr/bin/env python3
"""Windowless launcher for Invader Control (Windows pythonw.exe / cross-platform)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from redragon.app import main  # noqa: E402

sys.exit(main())

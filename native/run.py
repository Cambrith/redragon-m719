#!/usr/bin/env python3
"""Configurador nativo do Redragon M719-WL. Uso: python3 run.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from redragon.app import main
sys.exit(main())

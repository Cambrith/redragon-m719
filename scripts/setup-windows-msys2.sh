#!/usr/bin/env bash
# Run this script inside an MSYS2 UCRT64 terminal on Windows.
set -euo pipefail

pacman -S --needed --noconfirm \
  mingw-w64-ucrt-x86_64-python \
  mingw-w64-ucrt-x86_64-python-gobject \
  mingw-w64-ucrt-x86_64-python-cairo \
  mingw-w64-ucrt-x86_64-python-pip \
  mingw-w64-ucrt-x86_64-gtk4 \
  mingw-w64-ucrt-x86_64-libadwaita \
  mingw-w64-ucrt-x86_64-hidapi

python3 -m pip install --upgrade hidapi
echo "Setup complete. Launch Invader Control with: scripts/run-windows.bat"

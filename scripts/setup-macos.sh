#!/usr/bin/env bash
# Install runtime dependencies for Invader Control on macOS using Homebrew.
set -euo pipefail

if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew is required: https://brew.sh"
  exit 1
fi

brew install gtk4 libadwaita pygobject3 hidapi
python3 -m pip install --upgrade hidapi
echo "Setup complete. Launch Invader Control with: python3 native/run.py"

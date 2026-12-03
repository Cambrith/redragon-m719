#!/usr/bin/env bash
# Install desktop entry and multi-resolution app icons for all Linux desktop environments
# (KDE Plasma, GNOME, XFCE, Cinnamon, MATE, LXQt, COSMIC, etc.).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NATIVE_DIR="$ROOT/native"
ICON_SRC="$NATIVE_DIR/res/icons/br.local.RedragonM719.png"
DESKTOP_SRC="$NATIVE_DIR/br.local.RedragonM719.desktop"
APP_ID="br.local.RedragonM719"

DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
HICOLOR_DIR="$DATA_HOME/icons/hicolor"
APPS_DIR="$DATA_HOME/applications"

if command -v python3 >/dev/null 2>&1 && python3 -c "import PIL" >/dev/null 2>&1; then
  python3 - "$ICON_SRC" "$HICOLOR_DIR" "$APP_ID" <<'EOF'
import os, sys
from PIL import Image, ImageEnhance

src, base, app_id = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert("RGBA")
for sz in (16, 22, 24, 32, 48, 64, 128, 256, 512):
    out_dir = os.path.join(base, f"{sz}x{sz}", "apps")
    os.makedirs(out_dir, exist_ok=True)
    resized = im.resize((sz, sz), Image.Resampling.LANCZOS)
    if sz <= 48:
        resized = ImageEnhance.Sharpness(resized).enhance(1.15)
    resized.save(os.path.join(out_dir, f"{app_id}.png"))
EOF
else
  mkdir -p "$HICOLOR_DIR/512x512/apps"
  cp "$ICON_SRC" "$HICOLOR_DIR/512x512/apps/${APP_ID}.png"
fi

mkdir -p "$APPS_DIR"
sed \
  -e "s|^Exec=.*|Exec=python3 $NATIVE_DIR/run.py|" \
  -e "s|^Path=.*|Path=$NATIVE_DIR|" \
  "$DESKTOP_SRC" > "$APPS_DIR/${APP_ID}.desktop"

touch "$HICOLOR_DIR"
rm -f "${XDG_CACHE_HOME:-$HOME/.cache}/icon-cache.kcache"
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -f -t "$HICOLOR_DIR" >/dev/null 2>&1 || true
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
command -v kbuildsycoca5 >/dev/null 2>&1 && kbuildsycoca5 --noincremental >/dev/null 2>&1 || true
if command -v dbus-send >/dev/null 2>&1; then
  for g in 0 1 2 3 4 5 6; do
    dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:"$g" >/dev/null 2>&1 || true
  done
fi

echo "Desktop launcher and icons installed into $DATA_HOME."

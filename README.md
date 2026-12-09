# Invader Control — Redragon Invader Pro M719RGB-PRO V2 Configurator

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-red.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![GTK 4 + libadwaita](https://img.shields.io/badge/UI-GTK4%20%2B%20libadwaita-4a86cf.svg)](https://gnome.pages.gitlab.gnome.org/libadwaita/)
[![Platform: Linux | Windows | macOS](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20macOS-1793d1.svg)](#requirements)
[![Languages: EN-US | 简体中文（中国） | PT-BR](https://img.shields.io/badge/Languages-EN--US%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%EF%BC%88%E4%B8%AD%E5%9B%BD%EF%BC%89%20%7C%20PT--BR-brightgreen.svg)](#features)

**Invader Control** is a native cross-platform (**Linux, Windows, macOS**) **GTK4 + libadwaita** configurator for the **Redragon Invader Pro M719RGB-PRO V2** wireless gaming mouse, built from reverse engineering of the proprietary USB HID protocol (`hidraw` on Linux, `hidapi` on Windows & macOS).

> **Languages:** Starts in **English (United States)** by default and includes complete **简体中文（中国）** (PRC Simplified Chinese) and **Português (Brasil)** translations with smooth live switching in **Settings → System → Language**.

---

## Features

- **Interactive Button Mapping (8 programmable buttons):**
  - High-resolution interactive mouse diagram with clickable markers following the official manual numbering (Left, Right, Scroll wheel, Rapid fire, Side forward/back, DPI+, DPI−).
  - Supports mouse clicks, platform-independent keyboard shortcuts (up to 3 keys via `Gdk.KEY_*` + Linux `evdev`), media & browser keys, rapid fire (configurable repeat count and interval), DPI lock, polling-rate toggle, and onboard macros.
- **Sensor & DPI Tuning:**
  - Up to **8 DPI stages** (`100` to `16000` DPI) with individual LED color per stage (including a custom HSV/RGBA & palette picker) and instant active-stage switching.
  - Polling rate (`125` / `250` / `500` / `1000 Hz`), sensor power mode (`LP` / `HP` / `Wired`), Lift-Off Distance (`0.7` / `1` / `2 mm`), Ripple Control, Angle Snapping, Motion Sync, Peak Performance duration, and DPI indicator LED settings.
- **Macro Studio (Onboard Flash):**
  - Up to **16 macros** stored directly in onboard mouse flash memory (up to 70 actions per macro).
  - Live keyboard recording (real-time or fixed delay), quick-insert toolbar for mouse clicks, keys, and delays, per-step delay editing, duplication, reordering, revert, and deletion.
- **RGB Lighting:**
  - 6 side LED strip effects, brightness and speed sliders, RGBA/HSV color picker + 14-color quick palette, RGB sliders, and *disable lighting during movement* power-saving toggle.
- **Live Telemetry & Cross-Platform Integration:**
  - Real-time **battery percentage & voltage (mV)** tracking using a Li-ion discharge curve with smoothing in the header bar and Settings.
  - Live synchronization when physical mouse buttons (DPI+ / DPI−, Wheel + Side forward/back) are pressed.
  - Automatic hot-switching across **USB-C**, **2.4 GHz**, and **Bluetooth 5.1**: monitors live BLE battery telemetry and allows **queued editing on Bluetooth** (using your cached profile), automatically merging and writing pending edits as soon as the mouse switches to 2.4 GHz or USB-C *(plugging USB-C switches the mouse hardware from Bluetooth into wired mode)*.
  - Silent differential autosave (writes only modified flash ranges and verifies every write).
  - Automatic factory backup on first connection (`flash-original.bin`), last-synced cache & Bluetooth edit queue (`last-flash.bin` / `staged-*.bin`), plus verified profile Export / Import (`.invader.json` with SHA-256 integrity check and legacy `.bin` support).
  - **2.4 GHz Long-Range Mode**, button debounce tuning (`0–20 ms`), sleep timeout (`10 s` to `40 min`), native autostart (`XDG autostart` on Linux, `HKCU\...\Run` on Windows, `LaunchAgents` on macOS), and one-click shortcut to your OS/desktop environment's system mouse settings (KDE Plasma, GNOME, XFCE, Cinnamon, MATE, LXQt, COSMIC, Pantheon, Deepin, Windows, macOS).
- **Full EN-US, 简体中文（中国） & PT-BR Localization:**
  - Defaults to **English (United States)** on first launch and lets you smoothly switch live between **English (United States)**, **简体中文（中国）**, and **Português (Brasil)** at any time without restarting, losing your active tab, or disconnecting the mouse.

---

## Supported Hardware

| Connection Mode | ID / Bus | HID Interface | Support |
| --- | --- | --- | --- |
| **2.4 GHz Wireless Receiver** | USB `3554:F5D5` | Vendor collection `0xFF02` (Report ID `0x08`) | Full (including Long-Range Mode) |
| **USB-C Cable (Wired)** | USB `3554:F55E` | Vendor collection `0xFF02` (Report ID `0x08`) | Full (prioritized when connected) |
| **Bluetooth 5.1 (`BT5.1 Mouse`)** | Bluetooth `25A7:FA67` | BLE Battery Service `0x180F` + HOGP `0x1812` | Auto-detection, live battery telemetry (Linux/BlueZ), **queued profile editing** & automatic sync when switching back to 2.4 GHz / USB-C *(firmware does not expose flash writes over BT; USB-C overrides BT in hardware)* |

---

## Requirements

- **Python 3.10+**
- **GTK 4** (`gtk4`) and **libadwaita** (`libadwaita`)
- **PyGObject** and **PyCairo**
- **Linux:** kernel `hidraw` support (no extra Python packages required)
- **Windows / macOS:** `hidapi` (`pip install -r requirements.txt`)

<details>
<summary>Install dependencies on Linux</summary>

- **Arch Linux / Manjaro:**
  ```bash
  sudo pacman -S python python-gobject python-cairo gtk4 libadwaita
  ```
- **Debian / Ubuntu:**
  ```bash
  sudo apt install python3 python3-gi python3-cairo gir1.2-gtk-4.0 gir1.2-adw-1
  ```
- **Fedora:**
  ```bash
  sudo dnf install python3 python3-gobject python3-cairo gtk4 libadwaita
  ```
- **Gentoo:**
  ```bash
  sudo emerge dev-python/pygobject dev-python/pycairo gui-libs/gtk:4 gui-libs/libadwaita
  ```

</details>

---

## Installation & Setup

### Linux

1. Clone the repository and install the `udev` rule for non-root HID access:
   ```bash
   git clone https://github.com/Cambrith/redragon-m719.git
   cd redragon-m719
   sudo cp udev/68-redragon-m719.rules /etc/udev/rules.d/
   sudo udevadm control --reload-rules
   sudo udevadm trigger
   ```
   Unplug and reconnect the 2.4 GHz receiver or USB cable afterward.

2. *(Optional)* Install the desktop menu entry and multi-resolution app icons for your desktop environment (KDE Plasma, GNOME, XFCE, Cinnamon, MATE, LXQt, etc.):
   ```bash
   bash scripts/install-linux.sh
   ```

3. Launch the configurator:
   ```bash
   python3 native/run.py
   ```

- Config path: `~/.config/redragon-m719/settings.json`
- Backup path: `~/.local/share/redragon-m719/flash-original.bin`

### Windows (10 / 11 via MSYS2 UCRT64)

1. Install [MSYS2](https://www.msys2.org/) (`C:\msys64`) and open the **MSYS2 UCRT64** shell.
2. Clone the repository and run the Windows setup script:
   ```bash
   git clone https://github.com/Cambrith/redragon-m719.git
   cd redragon-m719
   bash scripts/setup-windows-msys2.sh
   ```
3. Launch without a console window:
   - Double-click `scripts\run-windows.bat`, or run from **MSYS2 UCRT64**:
     ```bash
     python3 native/run.py
     ```

- Config path: `%APPDATA%\InvaderControl\settings.json`
- Backup path: `%LOCALAPPDATA%\InvaderControl\flash-original.bin`
- Autostart: Registry key `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\InvaderControl`

### macOS (Homebrew)

1. Install dependencies using Homebrew and `pip`:
   ```bash
   git clone https://github.com/Cambrith/redragon-m719.git
   cd redragon-m719
   bash scripts/setup-macos.sh
   ```
2. *(Optional)* Install the desktop menu entry and multi-resolution app icons for your desktop environment (KDE Plasma, GNOME, XFCE, Cinnamon, MATE, LXQt, etc.):
   ```bash
   bash scripts/install-linux.sh
   ```

3. Launch the configurator:
   ```bash
   python3 native/run.py
   ```
   > **Note on macOS permissions:** If prompted for **Input Monitoring**, allow your terminal/Python runtime in **System Settings → Privacy & Security → Input Monitoring** so `hidapi` can communicate with the vendor HID interface (`0xFF02`).

- Config & backup path: `~/Library/Application Support/InvaderControl/`
- Autostart: `~/Library/LaunchAgents/br.local.RedragonM719.plist`

### Demo Mode (no mouse required)

To preview and test the complete UI on Linux, macOS, or Windows without hardware attached:

- **Linux / macOS:**
  ```bash
  RD_DEMO=1 python3 native/run.py
  ```
- **Windows (PowerShell):**
  ```powershell
  $env:RD_DEMO="1"; C:\msys64\ucrt64\bin\python.exe native\run.py
  ```

---

## Project Structure

```text
.
├── LICENSE                            # GNU General Public License v3.0 (GPLv3)
├── README.md                          # Project documentation
├── requirements.txt                   # Cross-platform Python dependency (hidapi on Windows/macOS)
├── scripts/
│   ├── install-linux.sh               # Install desktop launcher & icons for all Linux DEs
│   ├── run-windows.bat                # Windowless Windows launcher (MSYS2 UCRT64 / pythonw)
│   ├── setup-macos.sh                 # Homebrew + hidapi installer for macOS
│   └── setup-windows-msys2.sh         # MSYS2 UCRT64 dependency installer for Windows
├── udev/
│   └── 68-redragon-m719.rules         # udev rule for non-root Linux /dev/hidraw* access & MTP/autosuspend guard
├── native/
│   ├── run.py                         # Cross-platform entry point
│   ├── run.pyw                        # Windowless Windows entry point
│   ├── br.local.RedragonM719.desktop  # Linux desktop menu entry
│   ├── redragon/
│   │   ├── app.py                     # Main GTK4/libadwaita window & live i18n rebuild
│   │   ├── backend.py                 # Background HID thread, Li-ion battery tracker & sync
│   │   ├── flash.py                   # 6912-byte onboard flash memory map & checksums
│   │   ├── i18n.py                    # Complete EN-US / 简体中文（中国） / PT-BR localization dictionary
│   │   ├── keys.py                    # Cross-platform evdev / Gdk.KEY_* → HID tables
│   │   ├── pages.py                   # Buttons, Sensor, Macros, Lighting & Settings views
│   │   ├── platform_utils.py          # Linux / Windows / macOS paths, autostart & mouse panel
│   │   ├── profile.py                 # Verified .invader.json profile export/import & .bin validation
│   │   ├── protocol.py                # 17-byte HID protocol (Linux hidraw & Win/macOS hidapi)
│   │   └── widgets.py                 # Dark theme CSS, MousePhoto, SyncRing, ColorPicker & MacroGlyphs
│   ├── res/                           # Visual assets and demo flash image
│   └── tools/                         # HID inspection utilities (DPI and buttons)
└── docs/                              # Hardware analysis, HID protocol & test reports
```

---

## Safety & Firmware Notice

- Firmware update (`0x0D`) and raw hardware factory-reset commands are intentionally **not** sent by this application.
- Every write to flash memory is verified by reading back the modified range.
- The **Restore original configuration** action safely writes back the local backup automatically captured on your first connection (`flash-original.bin`).

---

## Credits & Trademarks

- **Redragon** and **Eastern Times Technology Co., Ltd.** are the manufacturers of the **Redragon Invader Pro M719RGB-PRO V2** mouse and hold all rights to their respective trademarks, brand names, and product photography.
- This is an **independent, community-developed open-source project** and is **not affiliated with, endorsed by, or sponsored by Redragon or Eastern Times Technology Co., Ltd.**
- Original visual assets in `native/res/` (such as product imagery and original brand icons) remain the intellectual property of **Redragon / Eastern Times Technology Co., Ltd.** and are included solely for hardware identification and user-interface reference.

---

## License

All original source code, reverse-engineering documentation, scripts, and custom-created assets in this repository are licensed under the **GNU General Public License v3.0 (GPLv3)** — see [LICENSE](LICENSE) for the full text.

Under GPLv3, anyone (including commercial entities) is free to study, use, modify, and distribute this software, provided that any distributed derivative work **remains open-source under the GPLv3**, preserves copyright notices, and makes its corresponding source code available.

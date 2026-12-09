"""Detecção de ambiente gráfico e abstrações multiplataforma (Linux / Windows / macOS)."""
import glob
import os
import plistlib
import shutil
import subprocess
import sys

APP_ID = "br.local.RedragonM719"
APP_NAME = "InvaderControl"

AUTOSTART_LINUX = os.path.expanduser(f"~/.config/autostart/{APP_ID}.desktop")
DESKTOP_LINUX = os.path.expanduser(f"~/.local/share/applications/{APP_ID}.desktop")
LAUNCHAGENT_MAC = os.path.expanduser(f"~/Library/LaunchAgents/{APP_ID}.plist")
WIN_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

_LINUX_DE_MOUSE = (
    ("kde", ("kde", "plasma"), "KDE Plasma", True, [["kcmshell6", "kcm_mouse"], ["kcmshell5", "kcm_mouse"], ["systemsettings", "kcm_mouse"]]),
    ("gnome", ("gnome", "ubuntu", "pop", "budgie", "zorin"), None, False, [["gnome-control-center", "mouse"]]),
    ("xfce", ("xfce",), "XFCE", True, [["xfce4-mouse-settings"]]),
    ("cinnamon", ("cinnamon",), "Cinnamon", False, [["cinnamon-settings", "mouse"]]),
    ("mate", ("mate",), "MATE", False, [["mate-mouse-properties"]]),
    ("lxqt", ("lxqt",), "LXQt", False, [["lxqt-config-input"]]),
    ("cosmic", ("cosmic",), "COSMIC", False, [["cosmic-settings", "mouse"], ["cosmic-settings"]]),
    ("pantheon", ("pantheon", "elementary"), "Pantheon", False, [["io.elementary.settings", "settings://input/mouse"], ["switchboard", "settings://input/mouse"]]),
    ("deepin", ("deepin", "dde"), "Deepin", False, [["dde-control-center", "-m", "mouse"]]),
)


def _gnome_variant_name(de_lower: str) -> str:
    for tok, label in (
        ("ubuntu", "Ubuntu"),
        ("pop", "Pop!_OS"),
        ("zorin", "Zorin OS"),
        ("budgie", "Budgie"),
    ):
        if tok in de_lower:
            return label
    return "GNOME"


def detect_linux_mouse_input_name(
    vid=None,
    pid=None,
    conn_mode=None,
    sys_input_dir="/sys/class/input",
    platform_override=None,
) -> str | None:
    """Resolve o nome do dispositivo apontador (REL_X | REL_Y) no sysfs Linux ou fallback por modo."""
    plat = platform_override if platform_override is not None else sys.platform
    if (plat.startswith("linux") or sys_input_dir != "/sys/class/input") and vid is not None and pid is not None:
        for dev_dir in sorted(glob.glob(os.path.join(sys_input_dir, "event*", "device"))):
            try:
                with open(os.path.join(dev_dir, "id", "vendor"), encoding="utf-8", errors="ignore") as fh:
                    v = int(fh.read().strip(), 16)
                with open(os.path.join(dev_dir, "id", "product"), encoding="utf-8", errors="ignore") as fh:
                    p = int(fh.read().strip(), 16)
                if v != vid or p != pid:
                    continue
                with open(os.path.join(dev_dir, "capabilities", "rel"), encoding="utf-8", errors="ignore") as fh:
                    rel_parts = fh.read().strip().split()
                if not rel_parts or (int(rel_parts[-1], 16) & 0x03) != 0x03:
                    continue
                with open(os.path.join(dev_dir, "name"), encoding="utf-8", errors="ignore") as fh:
                    name = fh.read().strip()
                if name:
                    return name
            except (OSError, ValueError):
                continue

    if pid == 0xF55E or conn_mode == "usb":
        return "Compx 3-mode mouse"
    if pid == 0xF5D5 or conn_mode == "dongle":
        return "CX 2.4G Wireless Receiver Mouse"
    if pid == 0xFA67 or conn_mode == "bluetooth":
        return "BT5.1 Mouse"
    return None


def _repo_native_dir():
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def config_dir(platform_override=None) -> str:
    """Diretório de preferências do usuário preservando o caminho legado no Linux."""
    plat = platform_override if platform_override is not None else sys.platform
    if plat == "win32":
        base = os.environ.get("APPDATA") or os.path.expanduser(r"~\AppData\Roaming")
        return os.path.join(base, APP_NAME)
    if plat == "darwin":
        return os.path.expanduser(f"~/Library/Application Support/{APP_NAME}")
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "redragon-m719")


def data_dir(platform_override=None) -> str:
    """Diretório de dados e backups do mouse preservando o caminho legado no Linux."""
    plat = platform_override if platform_override is not None else sys.platform
    if plat == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or os.path.expanduser(r"~\AppData\Local")
        return os.path.join(base, APP_NAME)
    if plat == "darwin":
        return os.path.expanduser(f"~/Library/Application Support/{APP_NAME}")
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "redragon-m719")


def _launch(cmd):
    kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        subprocess.Popen(cmd, **kwargs)
        return True
    except OSError:
        return False


def _launch_any(cmds, which_fn=shutil.which):
    for cmd in cmds:
        if which_fn(cmd[0]) and _launch(cmd):
            return True
    return False


def _open_windows_mouse():
    startfile = getattr(os, "startfile", None)
    if startfile is not None:
        try:
            startfile("ms-settings:mousetouchpad")
            return True
        except OSError:
            pass
    return (
        _launch(["cmd", "/c", "start", "", "ms-settings:mousetouchpad"])
        or _launch(["control", "main.cpl"])
    )


def detect_mouse_settings(desktop_override=None, platform_override=None, which_fn=None):
    """Detecta o painel de configurações de mouse do sistema operacional/DE atual.

    Devolve dict {"label_key", "sub_key", "open", "env", "cmds"} ou None.
    """
    plat = platform_override if platform_override is not None else sys.platform
    which = which_fn or shutil.which

    if plat == "win32" and desktop_override is None:
        return {
            "env": "windows",
            "de_name": "Windows",
            "per_device_picker": False,
            "cmds": [["ms-settings:mousetouchpad"], ["control", "main.cpl"]],
            "label_key": "set.sys.mouse",
            "sub_key": "set.sys.mouse_sub",
            "open": _open_windows_mouse,
        }

    if plat == "darwin" and desktop_override is None:
        cmds = [
            ["open", "x-apple.systempreferences:com.apple.Mouse-Settings.extension"],
            ["open", "/System/Library/PreferencePanes/Mouse.prefPane"],
        ]
        return {
            "env": "macos",
            "de_name": "macOS",
            "per_device_picker": False,
            "cmds": cmds,
            "label_key": "set.sys.mouse",
            "sub_key": "set.sys.mouse_sub",
            "open": lambda: _launch(cmds[0]) or _launch(cmds[1]),
        }

    de = (
        desktop_override
        if desktop_override is not None
        else f"{os.environ.get('XDG_CURRENT_DESKTOP', '')} {os.environ.get('DESKTOP_SESSION', '')}"
    ).lower()

    for env_id, tokens, de_label, per_device_picker, cmds in _LINUX_DE_MOUSE:
        if any(tok in de for tok in tokens) and any(which(c[0]) for c in cmds):
            return {
                "env": env_id,
                "de_name": de_label or _gnome_variant_name(de),
                "per_device_picker": per_device_picker,
                "cmds": cmds,
                "label_key": "set.sys.mouse",
                "sub_key": "set.sys.mouse_sub",
                "open": lambda cmds=cmds, which=which: _launch_any(cmds, which),
            }

    return None


def _windows_autostart_cmd() -> str:
    exe_dir = os.path.dirname(os.path.abspath(sys.executable))
    pyw_exe = os.path.join(exe_dir, "pythonw.exe")
    runner = pyw_exe if os.path.exists(pyw_exe) else sys.executable
    native_dir = _repo_native_dir()
    script_pyw = os.path.join(native_dir, "run.pyw")
    script = script_pyw if os.path.exists(script_pyw) else os.path.join(native_dir, "run.py")
    return f'"{runner}" "{script}"'


def autostart_supported(platform_override=None) -> bool:
    plat = platform_override if platform_override is not None else sys.platform
    return plat.startswith("linux") or plat in ("win32", "darwin")


def autostart_enabled() -> bool:
    if not autostart_supported():
        return False
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, WIN_RUN_KEY, 0, winreg.KEY_READ) as key:
                val, _ = winreg.QueryValueEx(key, APP_NAME)
                return bool(val)
        except OSError:
            return False
    if sys.platform == "darwin":
        return os.path.exists(LAUNCHAGENT_MAC)
    return os.path.exists(AUTOSTART_LINUX)


def set_autostart(enabled: bool) -> tuple[bool, str | None]:
    """Ativa/desativa inicialização automática. Retorna (ok, erro_key_ou_msg)."""
    if not autostart_supported():
        return False, None

    if sys.platform == "win32":
        try:
            import winreg
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, WIN_RUN_KEY) as key:
                if enabled:
                    winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, _windows_autostart_cmd())
                else:
                    try:
                        winreg.DeleteValue(key, APP_NAME)
                    except FileNotFoundError:
                        pass
            return True, None
        except OSError as e:
            return False, str(e)

    if sys.platform == "darwin":
        try:
            if enabled:
                os.makedirs(os.path.dirname(LAUNCHAGENT_MAC), exist_ok=True)
                run_py = os.path.join(_repo_native_dir(), "run.py")
                payload = {
                    "Label": APP_ID,
                    "ProgramArguments": [sys.executable, run_py],
                    "RunAtLoad": True,
                }
                with open(LAUNCHAGENT_MAC, "wb") as fh:
                    plistlib.dump(payload, fh)
            elif os.path.exists(LAUNCHAGENT_MAC):
                os.remove(LAUNCHAGENT_MAC)
            return True, None
        except OSError as e:
            return False, str(e)

    try:
        if enabled:
            os.makedirs(os.path.dirname(AUTOSTART_LINUX), exist_ok=True)
            if os.path.exists(DESKTOP_LINUX):
                with open(DESKTOP_LINUX, encoding="utf-8") as fh:
                    txt = fh.read()
                txt = txt.replace("StartupNotify=true", "StartupNotify=false")
            else:
                run_py = os.path.join(_repo_native_dir(), "run.py")
                txt = (
                    "[Desktop Entry]\n"
                    "Type=Application\n"
                    "Name=Invader Control\n"
                    f"Exec={sys.executable} {run_py}\n"
                    "Terminal=false\n"
                    "StartupNotify=false\n"
                )
            with open(AUTOSTART_LINUX, "w", encoding="utf-8") as fh:
                fh.write(txt)
            return True, None
        if os.path.exists(AUTOSTART_LINUX):
            os.remove(AUTOSTART_LINUX)
        return True, None
    except OSError as e:
        return False, str(e)

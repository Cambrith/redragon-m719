"""Detecção de ambiente gráfico e abstrações multiplataforma (Linux / futuro Windows)."""
import os
import shutil
import subprocess
import sys

AUTOSTART_LINUX = os.path.expanduser("~/.config/autostart/br.local.RedragonM719.desktop")
DESKTOP_LINUX = os.path.expanduser("~/.local/share/applications/br.local.RedragonM719.desktop")


def _launch(cmd):
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def _launch_any(cmds):
    for cmd in cmds:
        if shutil.which(cmd[0]) and _launch(cmd):
            return True
    return False


def detect_mouse_settings(desktop_override=None):
    """Detecta o painel de configurações de mouse do sistema operacional/DE atual.

    Devolve dict {"label_key": ..., "sub_key": ..., "open": callable} ou None.
    """
    if desktop_override is None and sys.platform == "win32":
        return {
            "label_key": "set.sys.mouse.windows",
            "sub_key": "set.sys.mouse_sub",
            "open": lambda: _launch(["cmd", "/c", "start", "ms-settings:mousetouchpad"])
            or _launch(["control", "main.cpl"]),
        }

    de = (
        desktop_override
        if desktop_override is not None
        else f"{os.environ.get('XDG_CURRENT_DESKTOP', '')} {os.environ.get('DESKTOP_SESSION', '')}"
    ).lower()

    if "kde" in de or "plasma" in de:
        cmds = [["kcmshell6", "kcm_mouse"], ["systemsettings", "kcm_mouse"]]
        if any(shutil.which(c[0]) for c in cmds):
            return {
                "label_key": "set.sys.mouse.plasma",
                "sub_key": "set.sys.mouse_sub",
                "open": lambda: _launch_any(cmds),
            }

    if any(k in de for k in ("gnome", "ubuntu", "pop", "budgie")):
        if shutil.which("gnome-control-center"):
            return {
                "label_key": "set.sys.mouse.gnome",
                "sub_key": "set.sys.mouse_sub",
                "open": lambda: _launch(["gnome-control-center", "mouse"]),
            }

    if "xfce" in de:
        if shutil.which("xfce4-mouse-settings"):
            return {
                "label_key": "set.sys.mouse.xfce",
                "sub_key": "set.sys.mouse_sub",
                "open": lambda: _launch(["xfce4-mouse-settings"]),
            }

    if "cinnamon" in de:
        if shutil.which("cinnamon-settings"):
            return {
                "label_key": "set.sys.mouse.cinnamon",
                "sub_key": "set.sys.mouse_sub",
                "open": lambda: _launch(["cinnamon-settings", "mouse"]),
            }

    if "mate" in de:
        if shutil.which("mate-mouse-properties"):
            return {
                "label_key": "set.sys.mouse.mate",
                "sub_key": "set.sys.mouse_sub",
                "open": lambda: _launch(["mate-mouse-properties"]),
            }

    if "lxqt" in de:
        if shutil.which("lxqt-config-input"):
            return {
                "label_key": "set.sys.mouse.lxqt",
                "sub_key": "set.sys.mouse_sub",
                "open": lambda: _launch(["lxqt-config-input"]),
            }

    return None


def autostart_supported() -> bool:
    return sys.platform.startswith("linux")


def autostart_enabled() -> bool:
    if not autostart_supported():
        return False
    return os.path.exists(AUTOSTART_LINUX)


def set_autostart(enabled: bool) -> tuple[bool, str | None]:
    """Ativa/desativa inicialização automática. Retorna (ok, erro_key_ou_msg)."""
    if not autostart_supported():
        return False, None
    try:
        if enabled:
            os.makedirs(os.path.dirname(AUTOSTART_LINUX), exist_ok=True)
            src = DESKTOP_LINUX
            if os.path.exists(src):
                with open(src, encoding="utf-8") as fh:
                    txt = fh.read()
                with open(AUTOSTART_LINUX, "w", encoding="utf-8") as fh:
                    fh.write(txt.replace("StartupNotify=true", "StartupNotify=false"))
                return True, None
            return False, "set.sys.autostart_missing"
        if os.path.exists(AUTOSTART_LINUX):
            os.remove(AUTOSTART_LINUX)
        return True, None
    except OSError as e:
        return False, str(e)

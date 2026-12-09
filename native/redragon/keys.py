"""Tabelas de teclas: evdev / Gdk.KEY_* -> HID e funções dos botões."""
import sys

from .i18n import tr

# evdev keycode (GTK hardware keycode - 8 no Linux) -> uso HID (página de teclado)
EVDEV_TO_HID = {
    1: 0x29, 2: 0x1E, 3: 0x1F, 4: 0x20, 5: 0x21, 6: 0x22, 7: 0x23, 8: 0x24, 9: 0x25, 10: 0x26, 11: 0x27,
    12: 0x2D, 13: 0x2E, 14: 0x2A, 15: 0x2B, 16: 0x14, 17: 0x1A, 18: 0x08, 19: 0x15, 20: 0x17, 21: 0x1C,
    22: 0x18, 23: 0x0C, 24: 0x12, 25: 0x13, 26: 0x2F, 27: 0x30, 28: 0x28, 30: 0x04, 31: 0x16, 32: 0x07,
    33: 0x09, 34: 0x0A, 35: 0x0B, 36: 0x0D, 37: 0x0E, 38: 0x0F, 39: 0x33, 40: 0x34, 41: 0x35, 43: 0x31,
    44: 0x1D, 45: 0x1B, 46: 0x06, 47: 0x19, 48: 0x05, 49: 0x11, 50: 0x10, 51: 0x36, 52: 0x37, 53: 0x38,
    57: 0x2C, 58: 0x39, 59: 0x3A, 60: 0x3B, 61: 0x3C, 62: 0x3D, 63: 0x3E, 64: 0x3F, 65: 0x40, 66: 0x41,
    67: 0x42, 68: 0x43, 87: 0x44, 88: 0x45, 99: 0x46, 70: 0x47, 119: 0x48, 110: 0x49, 102: 0x4A, 104: 0x4B,
    111: 0x4C, 107: 0x4D, 109: 0x4E, 106: 0x4F, 105: 0x50, 108: 0x51, 103: 0x52, 69: 0x53, 98: 0x54,
    55: 0x55, 74: 0x56, 78: 0x57, 96: 0x58, 79: 0x59, 80: 0x5A, 81: 0x5B, 75: 0x5C, 76: 0x5D, 77: 0x5E,
    71: 0x5F, 72: 0x60, 73: 0x61, 82: 0x62, 83: 0x63,
}
# modificadores: evdev -> máscara HID
EVDEV_MOD = {29: 0x01, 42: 0x02, 56: 0x04, 125: 0x08, 97: 0x10, 54: 0x20, 100: 0x40, 126: 0x80}

_GDK_KEYVAL_TO_HID = None
_GDK_KEYVAL_TO_MOD = None


def _init_gdk_maps():
    global _GDK_KEYVAL_TO_HID, _GDK_KEYVAL_TO_MOD
    if _GDK_KEYVAL_TO_HID is not None:
        return _GDK_KEYVAL_TO_HID, _GDK_KEYVAL_TO_MOD

    import gi
    gi.require_version("Gdk", "4.0")
    from gi.repository import Gdk

    kv_hid = {}
    for i, ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
        kv_hid[getattr(Gdk, f"KEY_{ch}")] = 0x04 + i
        kv_hid[getattr(Gdk, f"KEY_{ch.upper()}")] = 0x04 + i

    digits = [
        ("1", "exclam", 0x1E), ("2", "at", 0x1F), ("3", "numbersign", 0x20),
        ("4", "dollar", 0x21), ("5", "percent", 0x22), ("6", "asciicircum", 0x23),
        ("7", "ampersand", 0x24), ("8", "asterisk", 0x25), ("9", "parenleft", 0x26),
        ("0", "parenright", 0x27),
    ]
    for d_name, s_name, hid in digits:
        kv_hid[getattr(Gdk, f"KEY_{d_name}")] = hid
        kv_hid[getattr(Gdk, f"KEY_{s_name}")] = hid

    for i in range(1, 13):
        kv_hid[getattr(Gdk, f"KEY_F{i}")] = 0x3A + (i - 1)

    named = [
        ("Return", 0x28), ("Escape", 0x29), ("BackSpace", 0x2A), ("Tab", 0x2B),
        ("ISO_Left_Tab", 0x2B), ("space", 0x2C),
        ("minus", 0x2D), ("underscore", 0x2D),
        ("equal", 0x2E), ("plus", 0x2E),
        ("bracketleft", 0x2F), ("braceleft", 0x2F),
        ("bracketright", 0x30), ("braceright", 0x30),
        ("backslash", 0x31), ("bar", 0x31),
        ("semicolon", 0x33), ("colon", 0x33),
        ("apostrophe", 0x34), ("quotedbl", 0x34),
        ("grave", 0x35), ("asciitilde", 0x35),
        ("comma", 0x36), ("less", 0x36),
        ("period", 0x37), ("greater", 0x37),
        ("slash", 0x38), ("question", 0x38),
        ("Caps_Lock", 0x39),
        ("Print", 0x46), ("Sys_Req", 0x46),
        ("Scroll_Lock", 0x47),
        ("Pause", 0x48), ("Break", 0x48),
        ("Insert", 0x49), ("Home", 0x4A), ("Page_Up", 0x4B), ("Prior", 0x4B),
        ("Delete", 0x4C), ("End", 0x4D), ("Page_Down", 0x4E), ("Next", 0x4E),
        ("Right", 0x4F), ("Left", 0x50), ("Down", 0x51), ("Up", 0x52),
        ("Num_Lock", 0x53),
        ("KP_Divide", 0x54), ("KP_Multiply", 0x55), ("KP_Subtract", 0x56),
        ("KP_Add", 0x57), ("KP_Enter", 0x58),
        ("KP_1", 0x59), ("KP_End", 0x59),
        ("KP_2", 0x5A), ("KP_Down", 0x5A),
        ("KP_3", 0x5B), ("KP_Page_Down", 0x5B),
        ("KP_4", 0x5C), ("KP_Left", 0x5C),
        ("KP_5", 0x5D), ("KP_Begin", 0x5D),
        ("KP_6", 0x5E), ("KP_Right", 0x5E),
        ("KP_7", 0x5F), ("KP_Home", 0x5F),
        ("KP_8", 0x60), ("KP_Up", 0x60),
        ("KP_9", 0x61), ("KP_Page_Up", 0x61),
        ("KP_0", 0x62), ("KP_Insert", 0x62),
        ("KP_Decimal", 0x63), ("KP_Delete", 0x63),
    ]
    for gname, hid in named:
        val = getattr(Gdk, f"KEY_{gname}", None)
        if val is not None:
            kv_hid[val] = hid

    kv_mod = {}
    mods = [
        ("Control_L", 0x01), ("Shift_L", 0x02), ("Alt_L", 0x04), ("Super_L", 0x08), ("Meta_L", 0x08),
        ("Control_R", 0x10), ("Shift_R", 0x20), ("Alt_R", 0x40), ("ISO_Level3_Shift", 0x40),
        ("Super_R", 0x80), ("Meta_R", 0x80),
    ]
    for gname, mask in mods:
        val = getattr(Gdk, f"KEY_{gname}", None)
        if val is not None:
            kv_mod[val] = mask

    _GDK_KEYVAL_TO_HID = kv_hid
    _GDK_KEYVAL_TO_MOD = kv_mod
    return kv_hid, kv_mod


# tipos de evento de macro (nibble baixo do byte 0)
EV_MODIFIER, EV_KEY, EV_MOUSE, EV_DELAY = 0, 1, 4, 0xF


def gtk_key_to_hid(keyval, keycode, platform_override=None):
    """Converte evento GTK (keyval, keycode) para (EV_MODIFIER | EV_KEY, codigo_hid).

    No Linux usa evdev (keycode - 8) com fallback por keyval;
    no Windows e macOS usa diretamente Gdk.KEY_* keyval (independente de driver).
    """
    plat = platform_override if platform_override is not None else sys.platform
    if plat.startswith("linux") and keycode is not None:
        ev = keycode - 8
        if ev in EVDEV_MOD:
            return EV_MODIFIER, EVDEV_MOD[ev]
        if ev in EVDEV_TO_HID:
            return EV_KEY, EVDEV_TO_HID[ev]

    kv_hid, kv_mod = _init_gdk_maps()
    if keyval in kv_mod:
        return EV_MODIFIER, kv_mod[keyval]
    if keyval in kv_hid:
        return EV_KEY, kv_hid[keyval]
    return None


_LETTERS = "abcdefghijklmnopqrstuvwxyz"
_HID_STATIC = {0x04 + i: c.upper() for i, c in enumerate(_LETTERS)}
_HID_STATIC.update({0x1E + i: str((i + 1) % 10) for i in range(10)})
_HID_STATIC.update({
    0x28: "Enter", 0x29: "Esc", 0x2A: "Backspace", 0x2B: "Tab",
    0x2D: "-", 0x2E: "=", 0x2F: "[", 0x30: "]", 0x31: "\\", 0x33: ";", 0x34: "'",
    0x35: "`", 0x36: ",", 0x37: ".", 0x38: "/", 0x39: "CapsLock",
    0x46: "PrtSc", 0x47: "ScrollLock", 0x48: "Pause", 0x49: "Insert", 0x4A: "Home",
    0x4B: "PageUp", 0x4C: "Delete", 0x4D: "End", 0x4E: "PageDown", 0x4F: "→",
    0x50: "←", 0x51: "↓", 0x52: "↑", 0x53: "NumLock",
})
_HID_STATIC.update({0x3A + i: f"F{i + 1}" for i in range(12)})
_MOUSE_KEYS = {1: "fn.left", 2: "fn.right", 4: "fn.middle", 8: "fn.back", 16: "fn.forward"}


def mod_names():
    return {
        0x01: "Ctrl", 0x02: "Shift", 0x04: "Alt", 0x08: "Win",
        0x10: tr("mod.rctrl"), 0x20: tr("mod.rshift"), 0x40: tr("mod.ralt"), 0x80: tr("mod.rwin"),
    }


def hid_name(code, fallback=None):
    if code == 0x2C:
        return tr("key.space")
    if code in _HID_STATIC:
        return _HID_STATIC[code]
    return fallback if fallback is not None else hex(code)


def format_mods(mask):
    return " + ".join(n for m, n in mod_names().items() if mask & m)


def event_parts(e):
    """Devolve (tipo_visual, nome_legivel) de um MacroEvent para a timeline."""
    if e.type == EV_DELAY:
        return "delay", tr("macro.ev.delay")
    if e.type == EV_MODIFIER:
        name = format_mods(e.value) or tr("ev.mod", code=f"{e.value:#x}")
        return ("key_down" if e.state == 0 else "key_up"), name
    if e.type == EV_KEY:
        name = hid_name(e.value, tr("ev.key", code=f"{e.value:#04x}"))
        return ("key_down" if e.state == 0 else "key_up"), name
    if e.type == EV_MOUSE:
        k = _MOUSE_KEYS.get(e.value)
        name = tr(k) if k else tr("ev.mouse", code=e.value)
        return ("mouse_down" if e.state == 0 else "mouse_up"), name
    return "key_down", tr("ev.type_val", t=e.type, v=e.value)


def event_text(e):
    """Texto de um MacroEvent para listas."""
    arrow = {0: "↓", 1: "↑"}.get(e.state, "·")
    if e.type == EV_DELAY:
        return tr("ev.delay", ms=e.delay)
    if e.type == EV_MODIFIER:
        name = format_mods(e.value) or tr("ev.mod", code=f"{e.value:#x}")
    elif e.type == EV_KEY:
        name = hid_name(e.value, tr("ev.key", code=f"{e.value:#04x}"))
    elif e.type == EV_MOUSE:
        k = _MOUSE_KEYS.get(e.value)
        name = tr(k) if k else tr("ev.mouse", code=e.value)
    else:
        name = tr("ev.type_val", t=e.type, v=e.value)
    txt = f"{arrow} {name}"
    if e.delay:
        txt += f"   ({e.delay} ms)"
    return txt


# funcoes dos botoes: (id_estavel, tipo, valor, tem_submenu)
KEY_FUNCTIONS = [
    ("left", 1, 0x0001, False),
    ("right", 1, 0x0002, False),
    ("middle", 1, 0x0004, False),
    ("back", 1, 0x0008, False),
    ("forward", 1, 0x0010, False),
    ("rate", 7, 0, False),
    ("fire", 4, 0, False),
    ("combo", 5, 0, False),
    ("disabled", 0, 0, False),
    ("scroll_v", 0x0B, 0, True),
    ("scroll_h", 3, 0, True),
    ("dpi", 2, 0, True),
    ("media", 5, 0, True),
    ("dpi_lock", 0x0A, 0, True),
    ("macro", 6, 0, True),
]

SUB_FUNCTIONS = {
    "dpi": [("sub.dpi_loop", 2, 1), ("sub.dpi_up", 2, 2), ("sub.dpi_down", 2, 3)],
    "scroll_h": [("sub.scroll_left", 3, 1), ("sub.scroll_right", 3, 2)],
    "scroll_v": [("sub.scroll_up", 0x0B, 1), ("sub.scroll_down", 0x0B, 2)],
    "media": [
        ("media.player", 5, 0x0183), ("media.play_pause", 5, 0x00CD), ("media.next", 5, 0x00B5),
        ("media.prev", 5, 0x00B6), ("media.stop", 5, 0x00B7), ("media.mute", 5, 0x00E2),
        ("media.vol_up", 5, 0x00E9), ("media.vol_down", 5, 0x00EA), ("media.email", 5, 0x018A),
        ("media.calc", 5, 0x0192), ("media.computer", 5, 0x0194), ("media.home", 5, 0x0223),
        ("media.search", 5, 0x0221), ("media.br_fwd", 5, 0x0225), ("media.br_back", 5, 0x0224),
        ("media.br_stop", 5, 0x0226), ("media.br_refresh", 5, 0x0227), ("media.br_fav", 5, 0x022A),
    ],
    "dpi_lock": [(f"{(v + 1) * 50}", 0x0A, v) for v in range(1, 24, 2)],
    "macro": [],
}


def fn_label(fn_id):
    return tr(f"fn.{fn_id}")


def sub_label(key):
    return tr(key)


def media_name(usage):
    for key, _t, val in SUB_FUNCTIONS["media"]:
        if val == usage:
            return tr(key)
    return tr("desc.media_unknown", usage=f"{usage:#06x}")


def describe_key(fn, macros=None, shortcut=None):
    """Texto curto da funcao atual de um botao (KeyFn)."""
    v = fn.p1 | (fn.p2 << 8)
    if fn.type == 5:
        if shortcut and shortcut.events:
            st, typ, a, b = shortcut.events[0]
            if typ == 2:
                return tr("desc.media_prefix", name=media_name(a | (b << 8)))
            names = []
            for st, typ, a, b in shortcut.events:
                if st != 0:
                    continue
                if typ == EV_MODIFIER:
                    names.append(format_mods(a))
                else:
                    names.append(hid_name(a, f"{a:#x}"))
            return tr("desc.combo_prefix", combo=" + ".join(names))
        return tr("desc.combo_empty")
    for fn_id, t, val, sub in KEY_FUNCTIONS:
        if not sub and t == fn.type and (val == v or t in (4, 7, 0)):
            return fn_label(fn_id)
    if fn.type == 6:
        name = ""
        if macros and fn.p1 < len(macros):
            name = macros[fn.p1].name
        return tr("desc.macro_prefix", name=name or fn.p1 + 1)
    for grp, items in SUB_FUNCTIONS.items():
        for key, t, val in items:
            if t == fn.type and val == v and grp != "media":
                lab = sub_label(key)
                return lab if fn.type != 0x0A else tr("desc.dpi_lock", dpi=lab)
    return fn_label("disabled") if fn.type == 0 else tr("desc.unknown", t=fn.type, p1=f"{fn.p1:#x}", p2=f"{fn.p2:#x}")

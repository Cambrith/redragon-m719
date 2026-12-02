"""Tabelas de teclas: evdev -> HID e funcoes dos botoes (do arquivo de idioma original)."""

# evdev keycode (GTK hardware keycode - 8) -> uso HID (pagina de teclado)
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
# modificadores: evdev -> mascara HID
EVDEV_MOD = {29: 0x01, 42: 0x02, 56: 0x04, 125: 0x08, 97: 0x10, 54: 0x20, 100: 0x40, 126: 0x80}
MOD_NAMES = {0x01: "Ctrl", 0x02: "Shift", 0x04: "Alt", 0x08: "Win",
             0x10: "Ctrl dir.", 0x20: "Shift dir.", 0x40: "Alt dir.", 0x80: "Win dir."}

_LETTERS = "abcdefghijklmnopqrstuvwxyz"
HID_NAMES = {0x04 + i: c.upper() for i, c in enumerate(_LETTERS)}
HID_NAMES.update({0x1E + i: str((i + 1) % 10) for i in range(10)})
HID_NAMES.update({0x28: "Enter", 0x29: "Esc", 0x2A: "Backspace", 0x2B: "Tab", 0x2C: "Espaço",
                  0x2D: "-", 0x2E: "=", 0x2F: "[", 0x30: "]", 0x31: "\\", 0x33: ";", 0x34: "'",
                  0x35: "`", 0x36: ",", 0x37: ".", 0x38: "/", 0x39: "CapsLock",
                  0x46: "PrtSc", 0x47: "ScrollLock", 0x48: "Pause", 0x49: "Insert", 0x4A: "Home",
                  0x4B: "PageUp", 0x4C: "Delete", 0x4D: "End", 0x4E: "PageDown", 0x4F: "→",
                  0x50: "←", 0x51: "↓", 0x52: "↑", 0x53: "NumLock"})
HID_NAMES.update({0x3A + i: f"F{i + 1}" for i in range(12)})

# tipos de evento de macro (nibble baixo do byte 0)
EV_MODIFIER, EV_KEY, EV_MOUSE, EV_DELAY = 0, 1, 4, 0xF
MOUSE_NAMES = {1: "Botão esquerdo", 2: "Botão direito", 4: "Botão do meio", 8: "Voltar", 16: "Avançar"}


def event_text(e):
    """Texto de um MacroEvent para listas."""
    arrow = {0: "↓", 1: "↑"}.get(e.state, "·")
    if e.type == EV_DELAY:
        return f"Atraso {e.delay} ms"
    if e.type == EV_MODIFIER:
        name = " + ".join(n for m, n in MOD_NAMES.items() if e.value & m) or f"mod {e.value:#x}"
    elif e.type == EV_KEY:
        name = HID_NAMES.get(e.value, f"tecla {e.value:#04x}")
    elif e.type == EV_MOUSE:
        name = MOUSE_NAMES.get(e.value, f"mouse {e.value}")
    else:
        name = f"tipo {e.type} valor {e.value}"
    txt = f"{arrow} {name}"
    if e.delay:
        txt += f"   ({e.delay} ms)"
    return txt


# funcoes dos botoes: (rotulo, tipo, valor, tem_submenu)  -- do KeyFunction do idioma original
KEY_FUNCTIONS = [
    ("Botão esquerdo", 1, 0x0001, False), ("Botão direito", 1, 0x0002, False),
    ("Botão do meio", 1, 0x0004, False), ("Voltar", 1, 0x0008, False), ("Avançar", 1, 0x0010, False),
    ("Alternar taxa de resposta", 7, 0, False), ("Disparo rápido", 4, 0, False),
    ("Combinação de teclas", 5, 0, False), ("Desativado", 0, 0, False),
    ("Rolagem cima/baixo", 0x0B, 0, True), ("Rolagem esquerda/direita", 3, 0, True),
    ("Trocar DPI", 2, 0, True), ("Tecla de mídia", 5, 0, True), ("Travar DPI", 0x0A, 0, True),
    ("Macro", 6, 0, True),
]
SUB_FUNCTIONS = {
    "Trocar DPI": [("Alternar DPI", 2, 1), ("DPI +", 2, 2), ("DPI −", 2, 3)],
    "Rolagem esquerda/direita": [("Rolar para a esquerda", 3, 1), ("Rolar para a direita", 3, 2)],
    "Rolagem cima/baixo": [("Rolar para cima", 0x0B, 1), ("Rolar para baixo", 0x0B, 2)],
    "Tecla de mídia": [
        ("Player de mídia", 5, 0x0183), ("Play/Pausa", 5, 0x00CD), ("Próxima", 5, 0x00B5),
        ("Anterior", 5, 0x00B6), ("Parar", 5, 0x00B7), ("Mudo", 5, 0x00E2), ("Volume +", 5, 0x00E9),
        ("Volume −", 5, 0x00EA), ("E-mail", 5, 0x018A), ("Calculadora", 5, 0x0192),
        ("Meu computador", 5, 0x0194), ("Página inicial", 5, 0x0223), ("Pesquisar", 5, 0x0221),
        ("Navegador: avançar", 5, 0x0225), ("Navegador: voltar", 5, 0x0224),
        ("Navegador: parar", 5, 0x0226), ("Navegador: atualizar", 5, 0x0227),
        ("Navegador: favoritos", 5, 0x022A)],
    "Travar DPI": [(f"{(v + 1) * 50}", 0x0A, v) for v in range(1, 24, 2)],
}
SUB_FUNCTIONS["Macro"] = []  # preenchido com os macros gravados


def media_name(usage):
    for lab, t, val in SUB_FUNCTIONS["Tecla de mídia"]:
        if val == usage:
            return lab
    return f"Mídia {usage:#06x}"


def describe_key(fn, macros=None, shortcut=None):
    """Texto curto da funcao atual de um botao (KeyFn)."""
    v = fn.p1 | (fn.p2 << 8)
    if fn.type == 5:
        if shortcut and shortcut.events:
            st, typ, a, b = shortcut.events[0]
            if typ == 2:
                return "Mídia: " + media_name(a | (b << 8))
            names = []
            for st, typ, a, b in shortcut.events:
                if st != 0:
                    continue
                if typ == EV_MODIFIER:
                    names.append(" + ".join(n for m, n in MOD_NAMES.items() if a & m))
                else:
                    names.append(HID_NAMES.get(a, f"{a:#x}"))
            return "Combinação: " + " + ".join(names)
        return "Combinação de teclas (vazia)"
    for lab, t, val, sub in KEY_FUNCTIONS:
        if not sub and t == fn.type and (val == v or t in (4, 7, 0)):
            return lab
    if fn.type == 6:
        name = ""
        if macros and fn.p1 < len(macros):
            name = macros[fn.p1].name
        return f"Macro: {name or fn.p1 + 1}"
    for grp, items in SUB_FUNCTIONS.items():
        for lab, t, val in items:
            if t == fn.type and val == v and grp != "Tecla de mídia":
                return lab if fn.type != 0x0A else f"Travar DPI em {lab}"
    return "Desativado" if fn.type == 0 else f"Tipo {fn.type} ({fn.p1:#x},{fn.p2:#x})"

"""Modelo da flash de 0x1B00 bytes do M719-WL (layout obtido do hidusb32.dll).

Quase todo campo e gravado como par (valor, 0x55 - valor). Registros maiores
(DPI, cor, tecla, atalho, macro) trazem 1 byte de checksum no fim.
"""
from dataclasses import dataclass, field

FLASH_SIZE = 0x1B00

OFF_DPI = 0x0C        # 8 x 4 bytes: x, y, ex, chk
OFF_DPI_COLOR = 0x2C  # 8 x 4 bytes: R, G, B, chk
OFF_DPI_LED = 0x4C    # pares: modo, brilho, velocidade, ligado
OFF_KEYS = 0x60       # 16 x 4 bytes: tipo, p1, p2, chk
OFF_LEDBAR = 0xA0     # modo, R, G, B, velocidade, brilho, chk ; ligado @0xA7
OFF_SHORTCUT = 0x100  # 16 x 0x20
OFF_MACRO = 0x300     # 16 x 0x180
N_DPI = 8
N_KEYS = 16
N_MACROS = 16

# campos simples (offset do valor): nome -> (offset, padrao, e_bool)
CONFIG_FIELDS = {
    "report_rate":        (0x00, 1, False),
    "max_dpi":            (0x02, 6, False),
    "current_dpi":        (0x04, 2, False),
    "x_spindown":         (0x06, 0, False),
    "y_spindown":         (0x08, 0, False),
    "silence_height":     (0x0A, 0, False),
    "key_debounce":       (0xA9, 8, False),
    "motion_sync":        (0xAB, 1, True),
    "led_off_time":       (0xAD, 6, False),
    "linear_correction":  (0xAF, 0, True),
    "ripple_control":     (0xB1, 0, True),
    "move_off_led":       (0xB3, 0, True),
    "sensor_custom_sleep": (0xB5, 0, True),
    "sensor_sleep_time":  (0xB7, 6, False),
    "sensor_power_save":  (0xB9, 0, False),
}

REPORT_RATES = {1: 1000, 2: 500, 4: 250, 8: 125, 16: 2000, 32: 4000}

KEY_CLASSES = {
    0: "Desativado", 1: "Botão do mouse", 2: "Trocar DPI", 3: "Roda lateral",
    4: "Disparo rápido", 5: "Atalho", 6: "Macro", 7: "Taxa de report",
    8: "Luz decorativa", 9: "Trocar perfil", 10: "Travar DPI",
}
MOUSE_KEYS = {1: "Esquerdo", 2: "Direito", 4: "Meio", 8: "Voltar", 16: "Avançar"}


def chk1(b):
    return (0x55 - sum(b)) & 0xFF


@dataclass
class DPIStage:
    x: int = 0x40
    y: int = 0x40
    ex: int = 0
    color: tuple = (255, 0, 255)

    @property
    def dpi(self):
        return self.x * 100  # sensor 8960: codigo = DPI / 100

    @staticmethod
    def code_for(dpi):
        return max(1, min(0xA0, round(dpi / 100)))


@dataclass
class KeyFn:
    type: int = 0
    p1: int = 0
    p2: int = 0


@dataclass
class MacroEvent:
    state: int = 2   # 0 pressionar, 1 soltar, 2 nenhum
    type: int = 0
    value: int = 0
    delay: int = 0


@dataclass
class Macro:
    name: str = ""
    events: list = field(default_factory=list)


@dataclass
class Shortcut:
    events: list = field(default_factory=list)  # (state,type,v1,v2)


class Flash:
    def __init__(self, raw=None):
        self.raw = bytearray(raw if raw is not None else b"\xff" * FLASH_SIZE)
        if len(self.raw) != FLASH_SIZE:
            raise ValueError("Flash deve ter %d bytes" % FLASH_SIZE)
        self.original = bytes(self.raw)

    # --- pares valor/checksum --------------------------------------------
    def _pair(self, off, default):
        v = self.raw[off]
        return v if self.raw[off + 1] == (0x55 - v) & 0xFF else default

    def _set_pair(self, off, v):
        self.raw[off] = v & 0xFF
        self.raw[off + 1] = (0x55 - v) & 0xFF

    # --- configuracao do mouse -------------------------------------------
    def get(self, name):
        off, default, is_bool = CONFIG_FIELDS[name]
        v = self._pair(off, default)
        if name == "current_dpi" and v >= self.get("max_dpi"):
            return default
        return (v > 0) if is_bool else v

    def set(self, name, value):
        off, _, is_bool = CONFIG_FIELDS[name]
        self._set_pair(off, (1 if value else 0) if is_bool else int(value))

    # --- DPI ---------------------------------------------------------------
    def dpi_stage(self, i):
        o = OFF_DPI + 4 * i
        b = self.raw[o:o + 3]
        x, y, ex = (b if self.raw[o + 3] == chk1(b) else (0xFF, 0xFF, 0))
        c = self.raw[OFF_DPI_COLOR + 4 * i:OFF_DPI_COLOR + 4 * i + 4]
        col = tuple(c[:3]) if c[3] == chk1(c[:3]) else (255, 255, 255)
        return DPIStage(x, y, ex, col)

    def set_dpi_stage(self, i, st):
        o = OFF_DPI + 4 * i
        self.raw[o:o + 3] = bytes((st.x, st.y, st.ex))
        self.raw[o + 3] = chk1(self.raw[o:o + 3])
        o = OFF_DPI_COLOR + 4 * i
        self.raw[o:o + 3] = bytes(st.color)
        self.raw[o + 3] = chk1(self.raw[o:o + 3])

    # --- LED do DPI e barra de LED ------------------------------------------
    def dpi_led(self):
        return dict(
            mode=self._pair(OFF_DPI_LED, 2), brightness=self._pair(OFF_DPI_LED + 2, 0x80),
            speed=self._pair(OFF_DPI_LED + 4, 3), enable=bool(self._pair(OFF_DPI_LED + 6, 1)))

    def set_dpi_led(self, mode, brightness, speed, enable):
        for k, v in enumerate((mode, brightness, speed, 1 if enable else 0)):
            self._set_pair(OFF_DPI_LED + 2 * k, v)

    def led_bar(self):
        b = self.raw[OFF_LEDBAR:OFF_LEDBAR + 6]
        ok = self.raw[OFF_LEDBAR + 6] == chk1(b)
        d = (dict(mode=b[0], color=tuple(b[1:4]), speed=b[4], brightness=b[5]) if ok else
             dict(mode=1, color=(255, 255, 255), speed=8, brightness=9))
        d["enable"] = bool(self._pair(OFF_LEDBAR + 7, 1))
        return d

    def set_led_bar(self, mode, color, speed, brightness, enable):
        self.raw[OFF_LEDBAR:OFF_LEDBAR + 6] = bytes((mode, *color, speed, brightness))
        self.raw[OFF_LEDBAR + 6] = chk1(self.raw[OFF_LEDBAR:OFF_LEDBAR + 6])
        self._set_pair(OFF_LEDBAR + 7, 1 if enable else 0)

    # --- funcao dos botoes -----------------------------------------------
    def key(self, i):
        o = OFF_KEYS + 4 * i
        b = self.raw[o:o + 3]
        return KeyFn(*b) if self.raw[o + 3] == chk1(b) else KeyFn()

    def set_key(self, i, fn):
        o = OFF_KEYS + 4 * i
        self.raw[o:o + 3] = bytes((fn.type, fn.p1, fn.p2))
        self.raw[o + 3] = chk1(self.raw[o:o + 3])

    # --- atalhos ------------------------------------------------------------
    @staticmethod
    def _decode_entry(b0, b1, b2):
        top = b0 & 0xC0
        state = 0 if top == 0x80 else 1 if top == 0x40 else 2
        return state, b0 & 0x0F, b1, b2

    @staticmethod
    def _encode_entry(state, typ, v1, v2):
        top = 0x80 if state == 0 else 0x40 if state == 1 else 0
        return bytes(((top | (typ & 0x0F)) & 0xFF, v1 & 0xFF, v2 & 0xFF))

    def shortcut(self, i):
        o = OFF_SHORTCUT + 0x20 * i
        n = self.raw[o]
        if not 2 <= n <= 6 or self.raw[o + 3 * n + 1] != chk1(self.raw[o:o + 3 * n + 1]):
            return Shortcut()
        # o checksum cobre os bytes [0 .. 3n] (inclui a contagem)
        ev = [self._decode_entry(*self.raw[o + 1 + 3 * k:o + 4 + 3 * k]) for k in range(n)]
        return Shortcut(ev)

    def set_shortcut(self, i, sc):
        o = OFF_SHORTCUT + 0x20 * i
        n = len(sc.events)
        if not 2 <= n <= 6:
            # Firmware ignora pacotes WRITE_FLASH só de 0xFF; para apagar um atalho já
            # gravado no mouse gravamos contagem=0 + checksum=0x55 (como no app original).
            if self.original[o:o + 0x20] == b"\xff" * 0x20:
                self.raw[o:o + 0x20] = b"\xff" * 0x20
            else:
                self.raw[o] = 0x00
                self.raw[o + 1] = 0x55
                self.raw[o + 2:o + 0x20] = self.original[o + 2:o + 0x20]
            return
        body = bytearray([n])
        for e in sc.events:
            body += self._encode_entry(*e)
        end = len(body) + 1
        self.raw[o:o + len(body)] = body
        self.raw[o + len(body)] = chk1(body)
        self.raw[o + end:o + 0x20] = self.original[o + end:o + 0x20]

    # --- macros --------------------------------------------------------------
    def macro(self, i):
        o = OFF_MACRO + 0x180 * i
        nlen = self.raw[o]
        n = self.raw[o + 0x1F]
        if not (2 <= n <= 0x46) or not (1 <= nlen <= 0x1D):
            return Macro()
        end = o + 0x20 + 5 * n
        if self.raw[end] != chk1(self.raw[o + 0x1F:end]):
            return Macro()
        name = bytes(self.raw[o + 1:o + 1 + nlen]).decode("cp1252", "replace")
        ev = []
        for k in range(n):
            e = self.raw[o + 0x20 + 5 * k:o + 0x25 + 5 * k]
            state, typ, _, _ = self._decode_entry(e[0], e[1], e[2])
            ev.append(MacroEvent(state, typ, e[1] | (e[2] << 8), (e[3] << 8) | e[4]))
        return Macro(name, ev)

    def set_macro(self, i, m):
        o = OFF_MACRO + 0x180 * i
        n = len(m.events)
        name = m.name.encode("cp1252", "replace")[:0x1D]
        if not (2 <= n <= 0x46) or not name:
            # Firmware ignora gravação all-0xFF; apagar via cabeçalho zerado + chk 0x55
            # mantém slots virgens em 0xFF e garante apagamento real nos ocupados.
            if self.original[o:o + 0x180] == b"\xff" * 0x180:
                self.raw[o:o + 0x180] = b"\xff" * 0x180
            else:
                self.raw[o:o + 0x20] = bytes(0x20)
                self.raw[o + 0x20] = 0x55
                self.raw[o + 0x21:o + 0x180] = self.original[o + 0x21:o + 0x180]
            return
        self.raw[o] = len(name)
        self.raw[o + 1:o + 0x1F] = b"\xff" * 0x1E
        self.raw[o + 1:o + 1 + len(name)] = name
        self.raw[o + 0x1F] = n
        for k, e in enumerate(m.events):
            top = 0x80 if e.state == 0 else 0x40 if e.state == 1 else 0
            self.raw[o + 0x20 + 5 * k:o + 0x25 + 5 * k] = bytes((
                top | (e.type & 0x0F), e.value & 0xFF, (e.value >> 8) & 0xFF,
                (e.delay >> 8) & 0xFF, e.delay & 0xFF))
        end = o + 0x20 + 5 * n
        self.raw[end] = chk1(self.raw[o + 0x1F:end])
        self.raw[end + 1:o + 0x180] = self.original[end + 1:o + 0x180]

    # --- diferencas ------------------------------------------------------------
    def changed_ranges(self):
        """Faixas (addr, bytes) que diferem da flash lida do aparelho.

        Atalhos (0x100 + 0x20*i) e macros (0x300 + 0x180*i) sempre são gravados
        a partir do início do slot para que o MCU apague e regrave o bloco inteiro.
        """
        out, i = [], 0
        # 1. Cabeçalho/botões/sensores/LED (0x000 .. 0x0FF)
        while i < OFF_SHORTCUT:
            if self.raw[i] != self.original[i]:
                j = i
                while j < OFF_SHORTCUT and self.raw[j] != self.original[j]:
                    j += 1
                out.append((i, bytes(self.raw[i:j])))
                i = j
            else:
                i += 1
        # 2. Slots de atalho (0x100 + 0x20*s)
        for s in range(N_KEYS):
            o = OFF_SHORTCUT + 0x20 * s
            end = o + 0x20
            if self.raw[o:end] != bytearray(self.original[o:end]):
                last = max(k for k in range(0x20) if self.raw[o + k] != self.original[o + k])
                out.append((o, bytes(self.raw[o:o + last + 1])))
        # 3. Slots de macro (0x300 + 0x180*s)
        for s in range(N_MACROS):
            o = OFF_MACRO + 0x180 * s
            end = min(FLASH_SIZE, o + 0x180)
            sz = end - o
            if self.raw[o:end] != bytearray(self.original[o:end]):
                last = max(k for k in range(sz) if self.raw[o + k] != self.original[o + k])
                out.append((o, bytes(self.raw[o:o + last + 1])))
        return out

    def mark_saved(self):
        self.original = bytes(self.raw)

    def mark_range_saved(self, addr, data):
        o = bytearray(self.original)
        o[addr:addr + len(data)] = data
        self.original = bytes(o)

    def dirty(self):
        return self.raw != bytearray(self.original)

    def apply_device(self, addr, data):
        """Aplica bytes lidos do mouse. Byte sem edicao pendente segue o mouse;
        byte com edicao pendente mantem a edicao do usuario (o "original" passa
        a refletir o estado real do mouse). Devolve True se algo mudou na tela."""
        o = bytearray(self.original)
        changed = False
        for i, v in enumerate(data):
            pos = addr + i
            if self.raw[pos] == o[pos] and self.raw[pos] != v:
                self.raw[pos] = v
                changed = True
            o[pos] = v
        self.original = bytes(o)
        return changed

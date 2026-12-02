"""Conexao com o mouse numa thread propria, com sincronizacao em tempo real.

Eventos para a interface (via notify(evento, *args), na thread da interface):
  ("state", estado, texto)  searching | reading | ready | offline | asleep
  ("progress", fracao)
  ("battery", pct, carregando, mV)
  ("loaded",)               flash lida por inteiro
  ("synced",)               o proprio mouse mudou algo (botoes de DPI, 3+5, 3+6...)
  ("info",)                 versao, CID/MID, longo alcance atualizados
  ("dirty", bool)           ha alteracoes nao gravadas
  ("saving",) / ("saved", ok, texto)
"""
import os
import queue
import threading
import time

from gi.repository import GLib

from .flash import Flash
from .protocol import DeviceError, Mouse

BACKUP_DIR = os.path.expanduser("~/.local/share/redragon-m719")
POLL_S = 2.5  # bateria e presenca

# bits do aviso 0x0A -> trechos da flash a reler
NOTICE_RANGES = {
    0x01: [(0x04, 0x06)],            # DPI mudou
    0x02: [(0x00, 0x02)],            # taxa de resposta
    0x08: [(0x4C, 0x54)],            # luz do DPI
    0x10: [(0xA0, 0xA8)],            # luz do logo
    0x20: [(0xA0, 0xA8)],            # barra de LED
}
HEADER_RANGES = [(0x00, 0x0C), (0x4C, 0x54), (0xA0, 0xA8)]


class Backend:
    def __init__(self, notify):
        self.notify = notify
        self.mouse = None
        self.flash = None
        self.state = "searching"
        self.battery = None
        self.version = None
        self.cidmid = None
        self.long_range = None
        self.pid = None
        self.autosave = True
        self.q = queue.Queue()
        self._stop = False
        self._save_src = None
        self._last_poll = 0.0
        self._ignore_until = 0.0
        self.thread = threading.Thread(target=self._run, daemon=True)

    # ------------------------------------------------------------------ ciclo
    def start(self):
        self.thread.start()

    def stop(self):
        self._stop = True
        self.q.put(None)
        try:
            if self.mouse:
                self.mouse.close()
        except OSError:
            pass

    def _emit(self, *args):
        GLib.idle_add(lambda: (self.notify(*args), False)[1])

    def _set_state(self, state, text=""):
        self.state = state
        self._emit("state", state, text)

    def _run(self):
        while not self._stop:
            if self.flash is None:
                if not self._connect():
                    time.sleep(2.0)
                    continue
            try:
                job = self.q.get(timeout=0.2)
            except queue.Empty:
                job = None
            if self._stop:
                break
            try:
                if job:
                    job()
                self._service()
            except (DeviceError, OSError) as e:
                self._lost(str(e))

    def _lost(self, msg):
        try:
            if self.mouse:
                self.mouse.close()
        except OSError:
            pass
        self.mouse = None
        self.flash = None
        self._set_state("offline", msg or "Conexão com o mouse perdida.")

    # --------------------------------------------------------------- conexao
    def _connect(self):
        if os.environ.get("RD_DEMO"):
            return self._connect_demo()
        try:
            if self.mouse:
                self.mouse.close()
                self.mouse = None
            self._set_state("searching", "Procurando o receptor ou o mouse no cabo...")
            m = Mouse().open()
            self.mouse, self.pid = m, m.pid
            while not m.online():     # mouse sem fio dorme: so o receptor responde
                if self._stop:
                    return False
                self._set_state("waking", "O mouse está dormindo ou desligado. Mexa o mouse para acordá-lo.")
                time.sleep(1.0)
            self._set_state("reading", "Lendo as configurações do mouse...")
            self.version = m.version()
            try:
                self.cidmid = m.cid_mid()
            except DeviceError:
                self.cidmid = None
            raw = m.read_all_flash(lambda p: self._emit("progress", p))
            os.makedirs(BACKUP_DIR, exist_ok=True)
            first = os.path.join(BACKUP_DIR, "flash-original.bin")
            if not os.path.exists(first):
                with open(first, "wb") as f:
                    f.write(raw)
            self.flash = Flash(raw)
            self.battery = m.battery()
            self.long_range = None
            if self.pid == 0xF5D5:   # longo alcance so existe no receptor
                try:
                    self.long_range = m.long_range()
                except DeviceError:
                    pass
            self._last_poll = time.time()
            self._emit("battery", *self.battery)
            self._set_state("ready", "")
            self._emit("loaded")
            self._emit("info")
            self._emit("dirty", False)
            return True
        except DeviceError as e:
            if self.mouse:
                self.mouse.close()
                self.mouse = None
            self._set_state("offline", str(e))
            return False
        except OSError as e:
            self._set_state("offline", f"Erro de acesso ao dispositivo: {e}")
            return False

    def _connect_demo(self):
        demo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "res", "demo-flash.bin")
        self.flash = Flash(open(demo, "rb").read())
        self.version, self.pid, self.battery, self.cidmid = (4, 1), 0xF5D5, (82, False, 4000), (23, 41, 21)
        self.long_range = False
        self._emit("battery", *self.battery)
        self._set_state("ready", "")
        self._emit("loaded")
        self._emit("info")
        self._emit("dirty", False)
        if os.environ.get("RD_DEMO_SYNC"):       # simula o mouse mudando sozinho
            def fake():
                time.sleep(6)
                GLib.idle_add(lambda: (self._apply(0x04, bytes([3, 0x55 - 3]), True), False)[1])
                self.battery = (79, True, 4040)
                self._emit("battery", *self.battery)
            threading.Thread(target=fake, daemon=True).start()
        return True

    # ------------------------------------------------------ vigia e sincronia
    def _service(self):
        if self.mouse is None or self.flash is None:
            return
        for bits in self.mouse.poll_notices(0.0):
            self._on_notice(bits)
        if time.time() - self._last_poll >= POLL_S:
            self._last_poll = time.time()
            self._poll()

    def _poll(self):
        if not self.mouse.online():
            if self.state != "asleep":
                self._set_state("asleep", "O mouse foi dormir. Mexa-o para voltar a sincronizar.")
            return
        if self.state == "asleep":            # acordou: confere se algo mudou
            self._set_state("ready", "")
            self._merge(HEADER_RANGES)
        self.battery = self.mouse.battery()
        self._emit("battery", *self.battery)

    def _on_notice(self, bits):
        if os.environ.get("RD_DEBUG"):
            print(f"[{time.strftime('%H:%M:%S')}] aviso do mouse bits={bits:#04x}", flush=True)
        if time.time() < self._ignore_until:  # eco das nossas proprias gravacoes
            return
        ranges, full = [], bool(bits & 0x04)
        for b, rs in NOTICE_RANGES.items():
            if bits & b:
                ranges += rs
        if bits & 0x40:
            self.battery = self.mouse.battery()
            self._emit("battery", *self.battery)
        if full:
            raw = self.mouse.read_all_flash()
            GLib.idle_add(lambda: (self._apply(0, raw, True), False)[1])
        elif ranges:
            self._merge(ranges)
        elif bits & ~0x40:
            self._merge(HEADER_RANGES)

    def _merge(self, ranges):
        for a, b in ranges:
            data = self.mouse.read_flash(a, b - a)
            GLib.idle_add(lambda a=a, d=data: (self._apply(a, d, True), False)[1])

    def _apply(self, addr, data, notify):
        """Na thread da interface: aplica o que veio do mouse."""
        if self.flash is None:
            return
        changed = self.flash.apply_device(addr, data)
        if os.environ.get("RD_DEBUG"):
            print(f"[{time.strftime('%H:%M:%S')}] leitura {addr:#06x}+{len(data)} mudou={changed}", flush=True)
        if changed and notify:
            self.notify("synced")
        self.notify("dirty", self.flash.dirty())

    # ------------------------------------------------------------- gravacao
    def request_save(self, delay_ms=600):
        """Chamado quando o usuario edita algo (thread da interface)."""
        if self.flash is None:
            return
        self.notify("dirty", self.flash.dirty())
        if not self.autosave:
            return
        if self._save_src:
            GLib.source_remove(self._save_src)
        self._save_src = GLib.timeout_add(delay_ms, self.save_now)

    def save_now(self):
        self._save_src = None
        if self.flash is None:
            return False
        ranges = self.flash.changed_ranges()
        if not ranges:
            self.notify("dirty", False)
            return False
        self.notify("saving")
        flash = self.flash

        def job():
            try:
                for addr, data in ranges:
                    if self.mouse is not None:
                        self.mouse.write_flash(addr, data)
                    GLib.idle_add(lambda a=addr, d=data: (flash.mark_range_saved(a, d), False)[1])
                self._ignore_until = time.time() + 1.5
                self._emit("saved", True, "Salvo")
                GLib.idle_add(lambda: (self.notify("dirty", flash.dirty()), False)[1])
            except DeviceError as e:
                self._emit("saved", False, str(e))
                raise

        self.q.put(job)
        return False

    def discard_changes(self):
        if self.flash is not None:
            self.flash.raw[:] = self.flash.original
            self.notify("dirty", False)
            self.notify("synced")

    # ------------------------------------------------------ longo alcance
    def set_long_range(self, on):
        def job():
            if self.mouse is not None:
                self.mouse.set_long_range(on)
                self.long_range = self.mouse.long_range()
            else:
                self.long_range = on
            self._emit("info")
        self.q.put(job)

    def reload(self):
        self.flash = None

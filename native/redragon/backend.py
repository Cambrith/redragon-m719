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
import math
import os
import queue
import sys
import threading
import time

from gi.repository import GLib

from . import platform_utils
from .flash import Flash
from .i18n import tr
from .profile import validate_raw_flash
from .protocol import (
    BT_PID,
    BT_VID,
    DeviceError,
    Mouse,
    VID,
    find_bluetooth,
    find_hidraw,
    has_dongle,
    has_linux_bluetooth_hidraw,
    read_usb_serial,
)

BACKUP_DIR = platform_utils.data_dir()
LAST_FLASH_FILE = os.path.join(BACKUP_DIR, "last-flash.bin")
STAGED_BASE_FILE = os.path.join(BACKUP_DIR, "staged-base.bin")
STAGED_FLASH_FILE = os.path.join(BACKUP_DIR, "staged-flash.bin")
POLL_S = 2.5           # bateria e presenca ao vivo (suave no receptor 2,4 GHz)
SLEEP_POLL_S = 0.8     # verificacao rapida ao entrar/sair de repouso
TRANSPORT_POLL_S = 0.6 # deteccao rapida de troca de transporte (apenas sysfs local)
BT_FAST_POLL_S = 0.6   # deteccao rapida de USB-C / 2,4 GHz / desconexao BT
BT_POLL_S = 2.0        # leitura periodica de bateria BLE via BlueZ
SLEEP_MISSES = 2       # falhas consecutivas antes de considerar repouso/desligado

# Curva de descarga Li-ion 3.7V (milivolts -> porcentagem real)
_LIION_CURVE = (
    (3300, 0.0),
    (3500, 5.0),
    (3600, 10.0),
    (3680, 20.0),
    (3740, 30.0),
    (3790, 40.0),
    (3840, 50.0),
    (3900, 60.0),
    (3960, 70.0),
    (4020, 80.0),
    (4090, 90.0),
    (4160, 97.0),
    (4200, 100.0),
)


def round_half_up(value: float) -> int:
    """Arredondamento padrao: fracao >= 0.5 sobe, < 0.5 desce."""
    return int(math.floor(value + 0.5))


def mv_to_percent(mv: float) -> float:
    """Interpolacao linear por trechos da curva Li-ion (0.0 a 100.0)."""
    if mv <= _LIION_CURVE[0][0]:
        return 0.0
    if mv >= _LIION_CURVE[-1][0]:
        return 100.0
    for (v0, p0), (v1, p1) in zip(_LIION_CURVE, _LIION_CURVE[1:]):
        if v0 <= mv <= v1:
            return p0 + (mv - v0) * (p1 - p0) / (v1 - v0)
    return 100.0


class BatteryTracker:
    """Suaviza a leitura de tensao (mV) e calcula porcentagem estavel com histerese."""

    HYSTERESIS = 0.65       # banda morta (%) para evitar oscilar no limite de 0,5%
    CHG_DROP_GUARD = 3.5    # carregando: ignora microquedas de tensao da fonte/LED
    DISCHG_RISE_GUARD = 4.0 # descarregando: ignora rebote momentaneo de tensao em repouso

    def __init__(self, alpha=0.22):
        self.alpha = alpha
        self._ema_mv = None
        self._charging = None
        self._display_pct = None
        self.last_exact = None

    def reset(self):
        self._ema_mv = None
        self._charging = None
        self._display_pct = None
        self.last_exact = None

    def _stabilize_pct(self, exact: float, charging: bool, state_changed: bool) -> int:
        clamped = max(0.0, min(100.0, exact))
        if self._display_pct is None:
            self._display_pct = round_half_up(clamped)
            return self._display_pct

        cur = self._display_pct
        if state_changed:
            # Ao conectar/desconectar cabo, evita salto de 1% por diferenca residual de compensacao IR
            if abs(clamped - cur) >= 2.0:
                self._display_pct = round_half_up(clamped)
            return self._display_pct

        if charging:
            if clamped >= cur + self.HYSTERESIS:
                # Sobe suavemente conforme a carga real avanca
                new_pct = round_half_up(clamped)
                self._display_pct = max(cur + 1, new_pct) if new_pct >= cur + 1 else cur + 1
            elif clamped <= cur - self.CHG_DROP_GUARD:
                self._display_pct = round_half_up(clamped)
        else:
            if clamped <= cur - self.HYSTERESIS:
                new_pct = round_half_up(clamped)
                self._display_pct = min(cur - 1, new_pct) if new_pct <= cur - 1 else cur - 1
            elif clamped >= cur + self.DISCHG_RISE_GUARD:
                self._display_pct = round_half_up(clamped)

        self._display_pct = max(0, min(100, self._display_pct))
        return self._display_pct

    def update(self, fw_pct: int, charging: bool, mv: int):
        """Recebe leitura bruta do mouse e devolve (pct_estavel, carregando, mv_suavizado)."""
        state_changed = self._charging is not None and charging != self._charging
        if state_changed:
            self._ema_mv = None
        self._charging = charging

        if 2800 <= mv <= 4500:
            # Durante a carga a tensao medida sobe levemente pela resistencia interna
            eff_mv = float(mv)
            if charging and mv < 4190:
                taper = max(0.0, (4190 - mv) / 400.0)
                eff_mv -= min(90.0, 90.0 * taper)

            if self._ema_mv is None:
                self._ema_mv = eff_mv
            else:
                self._ema_mv = self.alpha * eff_mv + (1.0 - self.alpha) * self._ema_mv

            if charging and fw_pct >= 100 and mv >= 4180:
                exact = 100.0
            else:
                exact = mv_to_percent(self._ema_mv)
            self.last_exact = exact
            pct = self._stabilize_pct(exact, charging, state_changed)
            return pct, charging, round_half_up(self._ema_mv)

        # Fallback caso o firmware nao informe mV valido
        exact = float(max(0, min(100, fw_pct)))
        self.last_exact = exact
        pct = self._stabilize_pct(exact, charging, state_changed)
        return pct, charging, mv

# bits do aviso 0x0A -> trechos da flash a reler
NOTICE_RANGES = {
    0x01: [(0x04, 0x06)],            # DPI mudou
    0x02: [(0x00, 0x02)],            # taxa de resposta
    0x08: [(0x4C, 0x54)],            # luz do DPI
    0x10: [(0xA0, 0xA8)],            # luz do logo
    0x20: [(0xA0, 0xA8)],            # barra de LED
}
HEADER_RANGES = [(0x00, 0x0C), (0x4C, 0x54), (0xA0, 0xA8)]


def _save_last_flash(raw: bytes):
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        tmp = f"{LAST_FLASH_FILE}.tmp"
        with open(tmp, "wb") as f:
            f.write(raw)
        os.replace(tmp, LAST_FLASH_FILE)
    except OSError:
        pass


def _load_last_flash():
    try:
        with open(LAST_FLASH_FILE, "rb") as f:
            raw = f.read()
        return Flash(raw) if validate_raw_flash(raw) else None
    except (OSError, ValueError):
        return None


def _save_staged_flash(base_raw: bytes, staged_raw: bytes):
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        for path, data in ((STAGED_BASE_FILE, base_raw), (STAGED_FLASH_FILE, staged_raw)):
            tmp = f"{path}.tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, path)
    except OSError:
        pass


def _clear_staged_files():
    for path in (STAGED_BASE_FILE, STAGED_FLASH_FILE):
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass


def _load_staged_flash():
    try:
        with open(STAGED_BASE_FILE, "rb") as f:
            base_raw = f.read()
        with open(STAGED_FLASH_FILE, "rb") as f:
            staged_raw = f.read()
        if (
            validate_raw_flash(base_raw)
            and validate_raw_flash(staged_raw)
            and base_raw != staged_raw
        ):
            return base_raw, staged_raw
    except OSError:
        pass
    return None


class Backend:
    def __init__(self, notify):
        self.notify = notify
        self.mouse = None
        self.flash = None
        self.state = "searching"
        self._state_text = ""
        self.conn_mode = None   # None | "usb" | "dongle" | "bluetooth"
        self.has_staged = False
        self.battery = None
        self.battery_exact = None
        self._batt_tracker = BatteryTracker()
        self.version = None
        self.cidmid = None
        self.long_range = None
        self.vid = None
        self.pid = None
        self.serial = None
        self.bt_address = None
        self.dongle_present = False
        self.autosave = True
        self.q = queue.Queue()
        self._stop = False
        self._save_src = None
        self._last_poll = 0.0
        self._last_transport_poll = 0.0
        self._bt_poll_t = 0.0
        self._bt_fast_poll_t = 0.0
        self._bt_dongle_probe_t = 0.0
        self._ignore_until = 0.0
        self._sleep_misses = 0
        self._fast_reconnect = False
        self._seen_usb_path = None
        self._seen_usb_at = 0.0
        self.thread = threading.Thread(target=self._run, daemon=True)

    # ------------------------------------------------------------------ ciclo
    def start(self):
        self.thread.start()

    def _cancel_save_source(self):
        if self._save_src is not None:
            GLib.source_remove(self._save_src)
            self._save_src = None
        return False

    def stop(self):
        self._stop = True
        self.q.put(None)
        try:
            if self.mouse:
                try:
                    self.mouse.set_pc_driver_status(False)
                except (DeviceError, OSError):
                    pass
                self.mouse.close()
        except OSError:
            pass

    def _emit(self, *args):
        GLib.idle_add(lambda: (self.notify(*args), False)[1])

    def _set_state(self, state, text=""):
        if self.state == state and self._state_text == text:
            return
        self.state = state
        self._state_text = text
        self._emit("state", state, text)

    def _run(self):
        while not self._stop:
            if self.state == "bluetooth":
                try:
                    job = self.q.get(timeout=0.15)
                except queue.Empty:
                    job = None
                if self._stop:
                    break
                self._service_bluetooth()
                continue

            if self.flash is None or (self.mouse is None and not os.environ.get("RD_DEMO")):
                if os.environ.get("RD_DEMO"):
                    self._connect_demo()
                    continue
                if not self._connect():
                    delay = 0.35 if self._fast_reconnect else 1.2
                    self._fast_reconnect = False
                    time.sleep(delay)
                else:
                    self._fast_reconnect = False
                continue

            try:
                job = self.q.get(timeout=0.05)
            except queue.Empty:
                job = None
            if self._stop:
                break
            try:
                if job:
                    job()
                if self.state != "bluetooth":
                    self._service()
            except OSError as e:
                if self.flash is not None and self._try_seamless_handoff():
                    continue
                self._lost(str(e))
            except DeviceError:
                # Timeout pontual no link 2.4G nao significa que o receptor foi desconectado:
                # só conta como repouso se online() realmente retornar False.
                try:
                    if self.mouse is not None and not self.mouse.online():
                        bt = find_bluetooth()
                        if bt is not None:
                            self._enter_bluetooth(bt, keep_flash=True)
                        else:
                            self._register_miss()
                except (DeviceError, OSError):
                    self._register_miss()

    def _refresh_dongle_present(self, emit=True) -> bool:
        if os.environ.get("RD_DEMO"):
            return self.dongle_present
        present = bool(has_dongle())
        if present != self.dongle_present:
            self.dongle_present = present
            if emit:
                self._emit("info")
        return present

    def _usb_settle_wait(self, path, pid):
        """Aguarda a estabilização inicial do USB-C (0xF55E) antes de abrir hidraw vendor."""
        if pid != 0xF55E or os.environ.get("RD_DEMO"):
            if pid != 0xF55E:
                self._seen_usb_path = None
            return
        if path and path != self._seen_usb_path:
            self._seen_usb_path = path
            self._seen_usb_at = time.monotonic()
            end = self._seen_usb_at + 0.45
            while not self._stop and time.monotonic() < end:
                time.sleep(0.05)

    def _try_seamless_handoff(self) -> bool:
        """Tenta migrar diretamente para outro transporte ativo antes de exibir offline."""
        was_usb = (self.conn_mode == "usb")
        if self.mouse:
            try:
                self.mouse.close()
            except OSError:
                pass
            self.mouse = None
        deadline = time.monotonic() + (1.4 if was_usb else 0.0)
        while not self._stop:
            new_path, new_pid = find_hidraw()
            if new_path:
                m = None
                handed_off = False
                try:
                    self._usb_settle_wait(new_path, new_pid)
                    m = Mouse(new_path).open()
                    m.pid = new_pid
                    if m.online(timeout=0.25, retries=1):
                        if self._switch_device(new_path, new_pid, opened_mouse=m):
                            handed_off = True
                            try:
                                self._merge(HEADER_RANGES)
                            except DeviceError:
                                pass
                            return True
                except (DeviceError, OSError):
                    pass
                finally:
                    if m is not None and not handed_off:
                        try:
                            m.close()
                        except OSError:
                            pass
            bt = find_bluetooth()
            if bt is not None:
                self._enter_bluetooth(bt, keep_flash=True)
                return True
            if time.monotonic() >= deadline:
                break
            time.sleep(0.25)
        return False

    def _register_miss(self):
        self._sleep_misses += 1
        if self._sleep_misses >= SLEEP_MISSES and self.state != "asleep":
            self._set_state("asleep", tr("banner.asleep"))

    def _lost(self, msg):
        GLib.idle_add(self._cancel_save_source)
        if self.flash is not None and self.flash.dirty():
            _save_staged_flash(self.flash.original, bytes(self.flash.raw))
            self.has_staged = True
        try:
            if self.mouse:
                self.mouse.close()
        except OSError:
            pass
        self.mouse = None
        self.flash = None
        self.conn_mode = None
        self.vid = None
        self.pid = None
        self.serial = None
        self.bt_address = None
        self.version = None
        self.cidmid = None
        self.long_range = None
        self.battery = None
        self.battery_exact = None
        self._refresh_dongle_present(emit=False)
        self._sleep_misses = 0
        self._fast_reconnect = True
        self._seen_usb_path = None
        self._batt_tracker.reset()
        if not find_hidraw()[0] and find_bluetooth() is None:
            clean_msg = tr("err.not_found")
        else:
            clean_msg = msg or tr("wait.offline.lost")
        self._set_state("offline", clean_msg)

    def _lost_bluetooth(self):
        GLib.idle_add(self._cancel_save_source)
        self.mouse = None
        self.flash = None
        self.conn_mode = None
        self.vid = None
        self.pid = None
        self.serial = None
        self.bt_address = None
        self.version = None
        self.cidmid = None
        self.long_range = None
        self.battery = None
        self.battery_exact = None
        self._refresh_dongle_present(emit=False)
        self._sleep_misses = 0
        self._fast_reconnect = True
        self._seen_usb_path = None
        self._batt_tracker.reset()
        if not find_hidraw()[0]:
            self._set_state("offline", tr("err.not_found"))
        else:
            self._set_state("searching", tr("wait.searching.sub"))

    def _read_battery(self, force_emit=False, timeout=0.5, retries=2):
        raw = self.mouse.battery(timeout=timeout, retries=retries)
        cur = self._batt_tracker.update(*raw)
        prev = self.battery
        prev_exact = self.battery_exact
        self.battery = cur
        self.battery_exact = self._batt_tracker.last_exact
        exact_changed = (
            prev_exact is None
            or self.battery_exact is None
            or abs(self.battery_exact - prev_exact) >= 0.05
        )
        if force_emit or prev is None or cur[0] != prev[0] or cur[1] != prev[1] or abs(cur[2] - prev[2]) >= 5 or exact_changed:
            self._emit("battery", *cur)

    # --------------------------------------------------------------- conexao
    def _enter_bluetooth(self, bt_info, keep_flash=False):
        GLib.idle_add(self._cancel_save_source)
        if self.mouse:
            try:
                self.mouse.close()
            except OSError:
                pass
            self.mouse = None
        if keep_flash and self.flash is not None:
            if self.flash.dirty():
                _save_staged_flash(self.flash.original, bytes(self.flash.raw))
                self.has_staged = True
            else:
                self.has_staged = False
        else:
            staged = _load_staged_flash()
            if staged is not None:
                f = Flash(staged[1])
                f.original = bytes(staged[0])
                self.flash = f
                self.has_staged = True
            else:
                self.flash = _load_last_flash()
                self.has_staged = False
        self.conn_mode = "bluetooth"
        self.vid = bt_info.vid
        self.pid = bt_info.pid
        self.serial = None
        self.bt_address = (bt_info.address or "").strip() or None
        self._refresh_dongle_present(emit=False)
        self.version = None
        self.cidmid = None
        self.long_range = None
        self._sleep_misses = 0
        self._batt_tracker.reset()
        self.battery = (bt_info.battery_pct, False, 0) if bt_info.battery_pct is not None else None
        self.battery_exact = float(bt_info.battery_pct) if bt_info.battery_pct is not None else None
        self._bt_poll_t = time.time()
        self._set_state("bluetooth", "")
        if self.battery is not None:
            self._emit("battery", *self.battery)
        if self.flash is not None:
            self._emit("loaded")
        self._emit("staged", self.has_staged)
        self._emit("info")
        self._emit("dirty", self.has_staged)

    def _finish_hid_connect(self, m, pid):
        prev_staged = (
            (bytes(self.flash.original), bytes(self.flash.raw))
            if self.has_staged and self.flash is not None and self.flash.dirty()
            else _load_staged_flash()
        )
        self.mouse, self.vid, self.pid = m, VID, pid
        self.conn_mode = "usb" if pid == 0xF55E else "dongle"
        self.bt_address = None
        self.serial = read_usb_serial(getattr(m, "path", None))
        self._refresh_dongle_present(emit=False)
        self._set_state("reading", tr("wait.reading.sub"))
        try:
            m.set_pc_driver_status(True)
        except DeviceError:
            pass
        try:
            self.version = m.version()
        except DeviceError:
            self.version = None
        try:
            self.cidmid = m.cid_mid()
        except DeviceError:
            self.cidmid = None
        live_raw = m.read_all_flash(lambda p: self._emit("progress", p))
        os.makedirs(BACKUP_DIR, exist_ok=True)
        first = os.path.join(BACKUP_DIR, "flash-original.bin")
        if not os.path.exists(first):
            with open(first, "wb") as f:
                f.write(live_raw)

        live_flash = Flash(live_raw)
        staged_result = None
        if prev_staged is not None:
            base_raw, staged_raw = prev_staged
            diff = Flash(staged_raw)
            diff.original = bytes(base_raw)
            for addr, data in diff.changed_ranges():
                live_flash.raw[addr:addr + len(data)] = data
            write_ranges = live_flash.changed_ranges()
            if write_ranges:
                try:
                    for addr, data in write_ranges:
                        m.write_flash(addr, data)
                    live_flash.mark_saved()
                    _clear_staged_files()
                    self.has_staged = False
                    _save_last_flash(bytes(live_flash.raw))
                    self._ignore_until = time.time() + 1.5
                    staged_result = (True, "")
                except DeviceError as e:
                    live_flash = Flash(live_raw)
                    staged_result = (False, str(e))
            else:
                _clear_staged_files()
                self.has_staged = False
                _save_last_flash(bytes(live_flash.raw))
        else:
            _clear_staged_files()
            self.has_staged = False
            _save_last_flash(live_raw)

        self.flash = live_flash
        self._batt_tracker.reset()
        self._read_battery(force_emit=True)
        self.long_range = None
        if self.pid == 0xF5D5:   # longo alcance so existe no receptor
            try:
                self.long_range = m.long_range()
            except DeviceError:
                pass
        self._last_poll = time.time()
        self._sleep_misses = 0
        self._set_state("ready", "")
        self._emit("loaded")
        self._emit("staged", self.has_staged)
        self._emit("info")
        self._emit("dirty", self.has_staged)
        if staged_result is not None:
            self._emit("staged_synced", *staged_result)

    def _connect(self):
        if os.environ.get("RD_DEMO"):
            return self._connect_demo()
        try:
            if self.mouse:
                self.mouse.close()
                self.mouse = None
            self.conn_mode = None
            path, pid = find_hidraw()
            if not path:
                bt = find_bluetooth()
                if bt is not None:
                    self._enter_bluetooth(bt, keep_flash=False)
                    return True
                raise DeviceError(tr("err.not_found"))
            if self.state not in ("offline", "waking", "reading"):
                self._set_state("searching", tr("wait.searching.sub"))

            self._usb_settle_wait(path, pid)
            m = Mouse(path).open()
            m.pid = pid
            self.mouse, self.vid, self.pid = m, VID, pid
            if pid != 0xF55E:
                bt = find_bluetooth()
                if bt is not None:
                    if m.online(timeout=0.18, retries=1):
                        online = True
                    else:
                        self._enter_bluetooth(bt, keep_flash=False)
                        return True
                else:
                    online = m.online()
            else:
                online = m.online()
            if not online and not self._stop:
                time.sleep(0.25)
                online = m.online()
            if not online:
                bt = find_bluetooth()
                if bt is not None:
                    self._enter_bluetooth(bt, keep_flash=False)
                    return True
            while not online:     # mouse sem fio dorme: so o receptor responde
                if self._stop:
                    return False
                if self.state != "waking":
                    self._set_state("waking", tr("wait.waking.sub"))
                time.sleep(0.8)
                new_path, new_pid = find_hidraw()
                if new_path and (new_path, new_pid) != (m.path, m.pid):
                    m.close()
                    m = Mouse(new_path).open()
                    m.pid = new_pid
                    self.mouse, self.vid, self.pid = m, VID, new_pid
                online = m.online()
                if not online:
                    bt = find_bluetooth()
                    if bt is not None:
                        self._enter_bluetooth(bt, keep_flash=False)
                        return True
            self._finish_hid_connect(m, m.pid)
            return True
        except DeviceError as e:
            if self.pid == 0xF55E:
                self._fast_reconnect = False
            if self.mouse:
                self.mouse.close()
                self.mouse = None
            self._set_state("offline", str(e))
            return False
        except OSError as e:
            if self.pid == 0xF55E:
                self._fast_reconnect = False
            if self.mouse:
                try:
                    self.mouse.close()
                except OSError:
                    pass
                self.mouse = None
            self._set_state("offline", tr("err.device_access", e=e))
            return False

    def _connect_demo(self):
        demo_mode = os.environ.get("RD_DEMO", "1").strip().lower()
        demo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "res", "demo-flash.bin")
        if demo_mode in ("bt", "bluetooth", "bt_empty"):
            from .protocol import BluetoothInfo
            self.flash = None if demo_mode == "bt_empty" else Flash(open(demo, "rb").read())
            self._enter_bluetooth(
                BluetoothInfo(BT_VID, BT_PID, "BT5.1 Mouse", "00:00:00:00:00:00", 25),
                keep_flash=(self.flash is not None),
            )
            return True
        self.flash = Flash(open(demo, "rb").read())
        self.conn_mode = "dongle"
        self.vid = VID
        self.version, self.pid, self.battery, self.cidmid = (4, 1), 0xF5D5, (82, False, 4000), (23, 41, 21)
        self.battery_exact = mv_to_percent(4000)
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
                self.battery_exact = mv_to_percent(4040)
                self._emit("battery", *self.battery)
            threading.Thread(target=fake, daemon=True).start()
        return True

    # ------------------------------------------------------ vigia e sincronia
    def _service_bluetooth(self):
        if os.environ.get("RD_DEMO"):
            return
        now = time.time()
        do_fast = (now - self._bt_fast_poll_t >= BT_FAST_POLL_S)
        do_slow = (now - self._bt_poll_t >= BT_POLL_S)
        if not do_fast and not do_slow:
            return

        if do_fast:
            self._bt_fast_poll_t = now
            self._refresh_dongle_present(emit=True)
            bt_still_hid = (not sys.platform.startswith("linux")) or has_linux_bluetooth_hidraw()

            # 1. Verifica se USB-C foi conectado ou se o mouse voltou para o receptor 2,4 GHz
            new_path, new_pid = find_hidraw()
            if new_path:
                should_probe = (
                    new_pid == 0xF55E
                    or not bt_still_hid
                    or (now - self._bt_dongle_probe_t >= 1.2)
                )
                if should_probe:
                    if new_pid == 0xF5D5:
                        self._bt_dongle_probe_t = now
                    m = None
                    handed_off = False
                    try:
                        self._usb_settle_wait(new_path, new_pid)
                        m = Mouse(new_path).open()
                        m.pid = new_pid
                        if m.online(timeout=0.3, retries=1):
                            handed_off = True
                            self._finish_hid_connect(m, new_pid)
                            return
                    except (DeviceError, OSError):
                        pass
                    finally:
                        if m is not None and not handed_off:
                            try:
                                m.close()
                            except OSError:
                                pass

            # 2. Se o dispositivo HID Bluetooth sumiu no Linux, sai imediatamente sem esperar 2s
            if not bt_still_hid:
                bt = find_bluetooth()
                if bt is None:
                    self._lost_bluetooth()
                    return
                do_slow = False

        if not do_slow:
            return
        self._bt_poll_t = now

        # 3. Atualiza status/bateria Bluetooth via BlueZ / hidapi
        bt = find_bluetooth()
        if bt is None:
            self._lost_bluetooth()
            return
        if bt.battery_pct is not None:
            cur = (bt.battery_pct, False, 0)
            if self.battery != cur:
                self.battery = cur
                self.battery_exact = float(bt.battery_pct)
                self._emit("battery", *cur)

    def _check_transport(self) -> bool:
        """Detecção rápida (local/sysfs) de plug-in USB-C, remoção física ou troca para Bluetooth."""
        if os.environ.get("RD_DEMO") or self.mouse is None:
            return False
        mpath = getattr(self.mouse, "path", None)
        if isinstance(mpath, str) and mpath.startswith("/dev/hidraw") and not os.path.exists(mpath):
            raise OSError("Device disconnected")

        new_path, new_pid = find_hidraw()
        self._refresh_dongle_present(emit=True)
        cur_pair = (mpath, getattr(self.mouse, "pid", None))
        if new_path and cur_pair[0] is not None and (new_path, new_pid) != cur_pair:
            if new_pid == 0xF55E:
                switched = self._switch_device(new_path, new_pid)
                if not switched:
                    time.sleep(0.25)
                    switched = self._switch_device(new_path, new_pid)
                if switched:
                    try:
                        self._merge(HEADER_RANGES)
                    except DeviceError:
                        pass
                    return False

        if self.conn_mode == "dongle" and sys.platform.startswith("linux") and has_linux_bluetooth_hidraw():
            try:
                is_online = self.mouse.online(timeout=0.25, retries=1)
            except DeviceError:
                is_online = False
            if not is_online:
                bt = find_bluetooth()
                if bt is not None:
                    self._enter_bluetooth(bt, keep_flash=True)
                    return True
        return False

    def _service(self):
        if os.environ.get("RD_DEMO"):
            return
        if self.mouse is None or self.flash is None:
            return
        for bits in self.mouse.poll_notices(0.0):
            self._on_notice(bits)
        now = time.time()
        if now - self._last_transport_poll >= TRANSPORT_POLL_S:
            self._last_transport_poll = now
            if self._check_transport():
                return
        interval = SLEEP_POLL_S if (self.state == "asleep" or self._sleep_misses > 0) else POLL_S
        if now - self._last_poll >= interval:
            self._last_poll = now
            self._poll()

    def _switch_device(self, new_path, new_pid, opened_mouse=None):
        old = self.mouse
        if opened_mouse is not None:
            m = opened_mouse
            m.pid = new_pid
        else:
            try:
                self._usb_settle_wait(new_path, new_pid)
                m = Mouse(new_path).open()
                m.pid = new_pid
            except (DeviceError, OSError):
                return False
        if old and old is not m:
            try:
                old.close()
            except OSError:
                pass
        self.mouse, self.vid, self.pid = m, VID, new_pid
        self.conn_mode = "usb" if new_pid == 0xF55E else "dongle"
        self.bt_address = None
        self.serial = read_usb_serial(getattr(m, "path", None))
        self._refresh_dongle_present(emit=False)
        self._sleep_misses = 0
        self._batt_tracker.reset()
        try:
            m.set_pc_driver_status(True)
        except DeviceError:
            pass
        try:
            self.version = m.version()
        except DeviceError:
            pass
        try:
            self.cidmid = m.cid_mid()
        except DeviceError:
            pass
        self.long_range = None
        if new_pid == 0xF5D5:
            try:
                self.long_range = m.long_range()
            except DeviceError:
                pass
        try:
            self._read_battery(force_emit=True)
        except DeviceError:
            pass
        if self.state != "ready":
            self._set_state("ready", "")
        self._emit("info")
        return True

    def _poll(self):
        new_path, new_pid = find_hidraw()
        cur_pair = (getattr(self.mouse, "path", None), getattr(self.mouse, "pid", None))
        if new_path and cur_pair[0] is not None and (new_path, new_pid) != cur_pair:
            if new_pid == 0xF55E or self.state == "asleep" or not self.mouse.online():
                switched = self._switch_device(new_path, new_pid)
                if not switched and new_pid == 0xF55E:
                    time.sleep(0.25)
                    switched = self._switch_device(new_path, new_pid)
        if not self.mouse.online():
            chk_path, chk_pid = find_hidraw()
            if chk_path and chk_pid == 0xF55E and (chk_path, chk_pid) != (
                getattr(self.mouse, "path", None), getattr(self.mouse, "pid", None)
            ):
                if self._switch_device(chk_path, chk_pid):
                    return
            bt = find_bluetooth()
            if bt is not None:
                self._enter_bluetooth(bt, keep_flash=True)
                return
            self._register_miss()
            return
        self._sleep_misses = 0
        if self.state == "asleep":            # acordou: confere se algo mudou
            self._set_state("ready", "")
            self._batt_tracker.reset()
            try:
                self.mouse.set_pc_driver_status(True)
                self._merge(HEADER_RANGES)
                self._read_battery(force_emit=True)
            except DeviceError:
                pass
            if self.flash is not None and self.flash.dirty() and self.autosave:
                GLib.idle_add(self.save_now)
            return
        try:
            self._read_battery()
        except DeviceError:
            # Falha pontual de bateria com online()==True nao significa repouso
            pass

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
            self._read_battery(force_emit=True)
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
        if self.conn_mode == "bluetooth" or self.state == "bluetooth":
            dirty = self.flash.dirty()
            if dirty:
                _save_staged_flash(self.flash.original, bytes(self.flash.raw))
            else:
                _clear_staged_files()
            self.has_staged = dirty
            self.notify("staged", dirty)
            self.notify("dirty", dirty)
            return
        if self.mouse is None and not os.environ.get("RD_DEMO"):
            return
        self.notify("dirty", self.flash.dirty())
        if not self.autosave:
            return
        if self._save_src:
            GLib.source_remove(self._save_src)
        self._save_src = GLib.timeout_add(delay_ms, self.save_now)

    def discard_staged(self):
        """Descarta alterações enfileiradas durante o modo Bluetooth."""
        _clear_staged_files()
        self.has_staged = False
        if self.flash is not None:
            self.flash.raw[:] = self.flash.original
        self.notify("staged", False)
        self.notify("dirty", False)
        self.notify("loaded")

    def save_now(self):
        self._save_src = None
        if self.flash is None or self.conn_mode == "bluetooth" or self.state == "bluetooth":
            return False
        if self.mouse is None and not os.environ.get("RD_DEMO"):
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
                _save_last_flash(bytes(flash.raw))
                self._ignore_until = time.time() + 1.5
                self._sleep_misses = 0
                self._emit("saved", True, tr("status.saved"))
                GLib.idle_add(lambda: (self.notify("dirty", flash.dirty()), False)[1])
            except DeviceError as e:
                self._emit("saved", False, str(e))
                try:
                    if self.mouse is not None and not self.mouse.online():
                        self._register_miss()
                except (DeviceError, OSError):
                    self._register_miss()

        self.q.put(job)
        return False

    def discard_changes(self):
        if self.flash is not None:
            self.flash.raw[:] = self.flash.original
            self.notify("dirty", False)
            self.notify("synced")

    # ------------------------------------------------------ longo alcance
    def set_long_range(self, on):
        if self.conn_mode == "bluetooth" or self.state == "bluetooth" or self.mouse is None:
            return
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

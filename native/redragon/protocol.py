"""Protocolo HID do Redragon Invader Pro M719RGB-PRO V2 (receptor 3554:F5D5 / cabo 3554:F55E).

Reimplementado a partir da engenharia reversa do aplicativo original (hidusb32.dll):
pacote de 17 bytes no relatório ID 8 (coleção vendor 0xFF02):
    [0x08][cmd][0][addrH][addrL][len][dados<=10 em 6..15][chk]
    chk = (0x55 - soma(bytes 0..15)) & 0xFF

Transporte multiplataforma:
  - Linux: /dev/hidraw* nativo (zero dependências extras)
  - Windows / macOS: hidapi (`pip install hidapi`)
"""
from dataclasses import dataclass
import glob
import os
import select
import sys
import threading
import time

from .i18n import tr

VID = 0x3554
PIDS = (0xF5D5, 0xF55E)  # receptor sem fio, mouse por cabo USB-C
BT_VID = 0x25A7
BT_PID = 0xFA67          # BT5.1 Mouse (BLE HID / HOGP)
BRAND_NAME = "Redragon"
PRODUCT_LINE = "Invader Pro"
MODEL_CODE = "M719RGB-PRO"
HARDWARE_REV = "V2"
MODEL_DISPLAY = f"{BRAND_NAME} {PRODUCT_LINE}"
MODEL_NAME = f"{BRAND_NAME} {PRODUCT_LINE} {MODEL_CODE} {HARDWARE_REV}"
VENDOR_USAGE_PAGE = 0xFF02
REPORT_ID = 0x08
FLASH_SIZE = 0x1B00
CHUNK = 10

CMD = dict(
    ENCRYPTION=1, PC_DRIVER_STATUS=2, ONLINE=3, BATTERY=4, DONGLE_PAIR=5,
    PAIR_STATE=6, WRITE_FLASH=7, READ_FLASH=8, CLEAR_SETTING=9,
    STATUS_CHANGED=10, GET_CONFIG=14, SET_CONFIG=15, READ_CIDMID=16,
    READ_VERSION=18, SET_LONG_RANGE=22, GET_LONG_RANGE=23,
)


def checksum(b):
    return (0x55 - sum(b[:16])) & 0xFF


def make_packet(cmd, addr=0, length=0, data=b""):
    b = bytearray(17)
    b[0] = REPORT_ID
    b[1] = cmd
    b[3] = (addr >> 8) & 0xFF
    b[4] = addr & 0xFF
    b[5] = length
    b[6:6 + len(data)] = data
    b[16] = checksum(b)
    return bytes(b)


class DeviceError(Exception):
    pass


def _import_hidapi():
    try:
        import hid
        return hid
    except ImportError:
        return None


def _has_vendor_report8(descriptor: bytes) -> bool:
    """True se o descritor HID declara Report ID 8 (coleção vendor)."""
    i = 0
    while i < len(descriptor):
        h = descriptor[i]
        size = (0, 1, 2, 4)[h & 3]
        if (h & 0xFC) == 0x84 and descriptor[i + 1:i + 1 + size] == b"\x08":
            return True
        i += 1 + size
    return False


def _usb_wired_pointer_ready(sysdir: str) -> bool:
    """Confirma que a interface de ponteiro (:1.2) do mouse USB-C já foi vinculada ao usbhid."""
    try:
        cur = os.path.realpath(os.path.join(sysdir, "device"))
        for _ in range(6):
            if os.path.isfile(os.path.join(cur, "idVendor")):
                n_path = os.path.join(cur, "bNumInterfaces")
                if os.path.isfile(n_path):
                    with open(n_path, encoding="utf-8", errors="ignore") as fh:
                        if int(fh.read().strip(), 0) >= 3:
                            ifaces = sorted(glob.glob(os.path.join(cur, "*:1.2")))
                            if not ifaces:
                                return False
                            return any(os.path.exists(os.path.join(ifd, "driver")) for ifd in ifaces)
                return True
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            cur = parent
    except (OSError, ValueError):
        return True
    return True


def _find_linux_hidraw():
    """Procura /dev/hidrawN com VID 3554 e Report ID 8, priorizando cabo USB-C (0xF55E)."""
    found = []
    for sysdir in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        try:
            with open(os.path.join(sysdir, "device/uevent"), encoding="utf-8", errors="ignore") as fh:
                uevent = fh.read().upper()
            ids = [l for l in uevent.splitlines() if l.startswith("HID_ID=")]
            if not ids:
                continue
            _, vid, pid = ids[0].split("=")[1].split(":")
            pid_i = int(pid, 16)
            if int(vid, 16) != VID or pid_i not in PIDS:
                continue
            with open(os.path.join(sysdir, "device/report_descriptor"), "rb") as fh:
                desc = fh.read()
            if _has_vendor_report8(desc):
                if pid_i == 0xF55E and not _usb_wired_pointer_ready(sysdir):
                    continue
                found.append(("/dev/" + os.path.basename(sysdir), pid_i))
        except OSError:
            continue
    if not found:
        return None, None
    found.sort(key=lambda item: 0 if item[1] == 0xF55E else 1)
    return found[0]


def _find_hidapi_device(hid_mod=None):
    """Procura a coleção vendor (0xFF02) do dispositivo via hidapi (Windows / macOS)."""
    if hid_mod is None:
        hid_mod = _import_hidapi()
    if hid_mod is None:
        raise DeviceError(tr("err.hidapi_missing"))

    try:
        entries = list(hid_mod.enumerate(VID, 0))
    except TypeError:
        entries = []
        for pid in PIDS:
            entries.extend(hid_mod.enumerate(VID, pid))

    candidates = [e for e in entries if e.get("product_id") in PIDS and e.get("path")]
    if not candidates:
        return None, None

    vendor = [e for e in candidates if e.get("usage_page") == VENDOR_USAGE_PAGE]
    if not vendor:
        # Fallback caso o backend não preencha usage_page em alguma versão do SO
        vendor = [e for e in candidates if e.get("interface_number") in (1, 2)] or candidates

    vendor.sort(key=lambda e: 0 if e.get("product_id") == 0xF55E else 1)
    top = vendor[0]
    return top["path"], top["product_id"]


def find_hidraw(platform_override=None, hid_mod=None):
    """Localiza o dispositivo/receptor (priorizando cabo USB-C 0xF55E).

    No Linux usa /dev/hidraw*; no Windows e macOS usa hidapi.
    """
    plat = platform_override if platform_override is not None else sys.platform
    if plat.startswith("linux"):
        path, pid = _find_linux_hidraw()
        if path or _import_hidapi() is None:
            return path, pid
    return _find_hidapi_device(hid_mod=hid_mod)


def has_dongle(platform_override=None, hid_mod=None) -> bool:
    """True se o receptor sem fio 2,4 GHz (3554:F5D5) estiver conectado ao computador."""
    plat = platform_override if platform_override is not None else sys.platform
    if plat.startswith("linux"):
        for sysdir in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
            try:
                with open(os.path.join(sysdir, "device/uevent"), encoding="utf-8", errors="ignore") as fh:
                    uevent = fh.read().upper()
                ids = [l for l in uevent.splitlines() if l.startswith("HID_ID=")]
                if not ids:
                    continue
                _, vid, pid = ids[0].split("=")[1].split(":")
                if int(vid, 16) == VID and int(pid, 16) == 0xF5D5:
                    with open(os.path.join(sysdir, "device/report_descriptor"), "rb") as fh:
                        if _has_vendor_report8(fh.read()):
                            return True
            except (OSError, ValueError):
                continue
        if _import_hidapi() is None:
            return False
    if hid_mod is None:
        hid_mod = _import_hidapi()
    if hid_mod is None:
        return False
    try:
        try:
            entries = list(hid_mod.enumerate(VID, 0xF5D5))
        except TypeError:
            entries = [e for e in hid_mod.enumerate(VID, 0) if e.get("product_id") == 0xF5D5]
        return bool(entries)
    except Exception:
        return False


def read_usb_serial(hidraw_path, platform_override=None, hid_mod=None):
    """Lê o número de série USB real do dispositivo conectado, se exposto pelo hardware/SO."""
    plat = platform_override if platform_override is not None else sys.platform
    if plat.startswith("linux") and isinstance(hidraw_path, str) and hidraw_path.startswith("/dev/hidraw"):
        try:
            cur = os.path.realpath(f"/sys/class/hidraw/{os.path.basename(hidraw_path)}/device")
            for _ in range(6):
                vp = os.path.join(cur, "idVendor")
                if os.path.isfile(vp):
                    with open(vp, encoding="utf-8", errors="ignore") as fh:
                        vid_s = fh.read().strip()
                    if int(vid_s, 16) != VID:
                        return None
                    sp = os.path.join(cur, "serial")
                    if os.path.isfile(sp):
                        with open(sp, encoding="utf-8", errors="ignore") as fh:
                            val = fh.read().strip()
                        return val or None
                    return None
                parent = os.path.dirname(cur)
                if parent == cur:
                    break
                cur = parent
        except (OSError, ValueError):
            return None
        return None
    if hid_mod is None:
        hid_mod = _import_hidapi()
    if hid_mod is None or not hidraw_path:
        return None
    try:
        try:
            entries = list(hid_mod.enumerate(VID, 0))
        except TypeError:
            entries = []
            for pid in PIDS:
                entries.extend(hid_mod.enumerate(VID, pid))
        for e in entries:
            if e.get("path") == hidraw_path:
                val = (e.get("serial_number") or "").strip()
                if val:
                    return val
    except Exception:
        return None
    return None


find_device = find_hidraw


@dataclass
class BluetoothInfo:
    vid: int
    pid: int
    name: str
    address: str
    battery_pct: int | None = None


def _find_linux_bluetooth_hidraw():
    """Procura /dev/hidraw* de Bluetooth (bus 0x0005) do M719 (25A7:FA67)."""
    for sysdir in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        try:
            with open(os.path.join(sysdir, "device/uevent"), encoding="utf-8", errors="ignore") as fh:
                uevent = fh.read()
            kv = dict(l.split("=", 1) for l in uevent.splitlines() if "=" in l)
            parts = kv.get("HID_ID", "").upper().split(":")
            if len(parts) != 3:
                continue
            bus, vid_s, pid_s = parts
            if int(bus, 16) != 5:
                continue
            vid_i, pid_i = int(vid_s, 16), int(pid_s, 16)
            if (vid_i, pid_i) == (BT_VID, BT_PID):
                name = kv.get("HID_NAME", "").strip() or "BT5.1 Mouse"
                addr = kv.get("HID_UNIQ", "").strip().upper()
                return (vid_i, pid_i, name, addr)
        except (OSError, ValueError):
            continue
    return None


def has_linux_bluetooth_hidraw() -> bool:
    """Checagem rápida (apenas sysfs local, sem D-Bus) da presença HID Bluetooth do M719."""
    return _find_linux_bluetooth_hidraw() is not None


def _query_bluez_bt_mouse(match_addr: str = ""):
    """Consulta o BlueZ via D-Bus para confirmar conexão BT e ler bateria BLE (0x180F)."""
    try:
        from gi.repository import Gio
        bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
        res = bus.call_sync(
            "org.bluez",
            "/",
            "org.freedesktop.DBus.ObjectManager",
            "GetManagedObjects",
            None,
            None,
            Gio.DBusCallFlags.NONE,
            1000,
            None,
        )
        objs = res.unpack()[0]
    except Exception:
        return None

    target_mod = f"V{BT_VID:04X}P{BT_PID:04X}"
    match_addr = (match_addr or "").strip().upper()
    for ifaces in objs.values():
        dev = ifaces.get("org.bluez.Device1")
        if not dev or not dev.get("Connected"):
            continue
        mod = str(dev.get("Modalias", "")).upper()
        addr = str(dev.get("Address", "")).upper()
        if target_mod in mod or (match_addr and addr == match_addr):
            name = str(dev.get("Name") or dev.get("Alias") or "BT5.1 Mouse")
            batt = ifaces.get("org.bluez.Battery1")
            pct = None
            if batt and "Percentage" in batt:
                try:
                    pct = max(0, min(100, int(batt["Percentage"])))
                except (TypeError, ValueError):
                    pct = None
            return BluetoothInfo(BT_VID, BT_PID, name, addr, pct)
    return None


def _find_hidapi_bluetooth(hid_mod=None):
    """Detecta o mouse em modo Bluetooth via hidapi no Windows / macOS."""
    if hid_mod is None:
        hid_mod = _import_hidapi()
    if hid_mod is None:
        return None
    try:
        entries = list(hid_mod.enumerate(BT_VID, BT_PID))
    except Exception:
        return None
    for e in entries:
        if e.get("vendor_id") == BT_VID and e.get("product_id") == BT_PID:
            name = (e.get("product_string") or "").strip() or "BT5.1 Mouse"
            return BluetoothInfo(BT_VID, BT_PID, name, "", None)
    return None


def find_bluetooth(platform_override=None, hid_mod=None):
    """Detecta se o M719 está conectado em modo Bluetooth 5.1 (somente leitura)."""
    plat = platform_override if platform_override is not None else sys.platform
    if plat.startswith("linux"):
        hr = _find_linux_bluetooth_hidraw()
        bz = _query_bluez_bt_mouse(hr[3] if hr else "")
        if bz is not None:
            return bz
        if hr is not None:
            return BluetoothInfo(hr[0], hr[1], hr[2], hr[3], None)
        return None
    return _find_hidapi_bluetooth(hid_mod=hid_mod)


class _HidrawTransport:
    """Transporte nativo Linux via /dev/hidraw*."""

    def __init__(self, path):
        self.path = path
        self.fd = None

    def open(self):
        try:
            self.fd = os.open(self.path, os.O_RDWR | os.O_NONBLOCK)
        except PermissionError as e:
            raise DeviceError(tr("err.permission", path=self.path)) from e

    def close(self):
        if self.fd is not None:
            try:
                os.close(self.fd)
            finally:
                self.fd = None

    def write(self, packet: bytes):
        os.write(self.fd, packet)

    def read_nowait(self, size: int = 64):
        try:
            d = os.read(self.fd, size)
            return d if d else None
        except BlockingIOError:
            return None

    def wait_readable(self, timeout: float) -> bool:
        if timeout <= 0 or self.fd is None:
            return False
        return bool(select.select([self.fd], [], [], timeout)[0])


class _HidapiTransport:
    """Transporte multiplataforma via hidapi (Windows / macOS / fallback Linux)."""

    def __init__(self, path, hid_mod=None):
        self.path = path
        self.hid_mod = hid_mod
        self.dev = None

    def open(self):
        hid_mod = self.hid_mod or _import_hidapi()
        if hid_mod is None:
            raise DeviceError(tr("err.hidapi_missing"))
        path = self.path
        if hasattr(hid_mod, "device"):
            dev = hid_mod.device()
            bpath = path.encode("utf-8") if isinstance(path, str) else path
            try:
                dev.open_path(bpath)
            except TypeError:
                spath = path.decode("utf-8", errors="ignore") if isinstance(path, (bytes, bytearray)) else path
                dev.open_path(spath)
            except OSError as e:
                raise DeviceError(tr("err.device_access", e=e)) from e
            dev.set_nonblocking(1)
            self.dev = dev
        elif hasattr(hid_mod, "Device"):
            try:
                dev = hid_mod.Device(path=path)
            except OSError as e:
                raise DeviceError(tr("err.device_access", e=e)) from e
            dev.nonblocking = True
            self.dev = dev
        else:
            raise DeviceError(tr("err.hidapi_missing"))

    def close(self):
        if self.dev is not None:
            try:
                self.dev.close()
            finally:
                self.dev = None

    def write(self, packet: bytes):
        if self.dev is None:
            raise OSError("Device closed")
        try:
            n = self.dev.write(packet)
            if isinstance(n, int) and n < 0:
                raise OSError("HID write failed")
        except (ValueError, RuntimeError) as e:
            raise OSError(str(e)) from e

    def read_nowait(self, size: int = 64):
        if self.dev is None:
            return None
        try:
            d = self.dev.read(size)
        except (ValueError, RuntimeError) as e:
            raise OSError(str(e)) from e
        if not d:
            return None
        raw = bytes(d)
        # Alguns drivers no macOS podem entregar apenas os 16 bytes sem o Report ID 0x08 na frente
        if len(raw) == 16 and raw[0] != REPORT_ID:
            cand = bytes([REPORT_ID]) + raw
            if cand[16] == checksum(cand):
                return cand
        return raw

    def wait_readable(self, timeout: float) -> bool:
        if timeout <= 0 or self.dev is None:
            return False
        time.sleep(min(0.004, timeout))
        return True


class Mouse:
    def __init__(self, path=None, hid_mod=None, platform_override=None):
        if path is not None:
            self.path, self.pid = path, None
        else:
            self.path, self.pid = find_hidraw(platform_override=platform_override, hid_mod=hid_mod)
        if not self.path:
            raise DeviceError(tr("err.not_found"))
        self._hid_mod = hid_mod
        self._plat = platform_override if platform_override is not None else sys.platform
        self._transport = None
        self.lock = threading.RLock()
        self.last_input = []  # relatórios ID != 8 (movimento etc.), ignorados
        self.notices = []     # avisos do mouse (cmd 0x0A): bits do primeiro byte de dados

    @property
    def fd(self):
        return getattr(self._transport, "fd", None)

    # --- conexão -----------------------------------------------------------
    def open(self):
        use_hidraw = (
            self._plat.startswith("linux")
            and isinstance(self.path, str)
            and self.path.startswith("/dev/hidraw")
        )
        t = _HidrawTransport(self.path) if use_hidraw else _HidapiTransport(self.path, self._hid_mod)
        t.open()
        self._transport = t
        return self

    def close(self):
        if self._transport is not None:
            self._transport.close()
            self._transport = None

    def __enter__(self):
        return self.open()

    def __exit__(self, *a):
        self.close()

    # --- transferência -----------------------------------------------------
    def _note(self, d):
        """Guarda avisos de mudança de status do mouse (cmd 0x0A)."""
        if len(d) >= 17 and d[0] == REPORT_ID and d[1] == 0x0A and d[16] == checksum(d):
            self.notices.append(d[6])
            return True
        return False

    def _drain(self):
        deadline = time.monotonic() + 0.025
        for _ in range(512):
            if time.monotonic() >= deadline or self._transport is None:
                break
            d = self._transport.read_nowait(64)
            if d is None:
                break
            self._note(d)

    def poll_notices(self, timeout=0.0):
        """Lê avisos assíncronos enviados pelo mouse e devolve a lista de bits."""
        with self.lock:
            if self._transport is None:
                return []
            end = time.monotonic() + timeout
            while True:
                for _ in range(512):
                    d = self._transport.read_nowait(64)
                    if d is None:
                        break
                    self._note(d)
                rem = end - time.monotonic()
                if rem <= 0:
                    break
                self._transport.wait_readable(rem)
            out, self.notices = self.notices, []
            return out

    def xfer(self, packet, timeout=1.0, retries=4):
        """Envia 1 pacote e devolve a resposta (17 bytes, ID 8) do mesmo cmd."""
        is_read = packet[1] == CMD["READ_FLASH"]
        is_write = packet[1] == CMD["WRITE_FLASH"]
        with self.lock:
            if self._transport is None:
                raise OSError("Device closed")
            for _ in range(retries):
                self._drain()
                self._transport.write(packet)
                end = time.monotonic() + timeout
                while time.monotonic() < end:
                    got_any = False
                    for _ in range(512):
                        d = self._transport.read_nowait(64)
                        if d is None:
                            break
                        got_any = True
                        if self._note(d) and packet[1] != 0x0A:
                            continue
                        if len(d) >= 17 and d[0] == REPORT_ID and d[1] == packet[1] and d[16] == checksum(d):
                            if is_read and d[3:6] != packet[3:6]:
                                continue
                            if is_write and d[:17] != packet[:17]:
                                continue
                            time.sleep(0.008)  # intervalo de segurança usado pelo app original
                            return d
                        if d and d[0] != REPORT_ID:
                            self.last_input.append(d)
                            del self.last_input[:-8]
                    if not got_any:
                        rem = max(0.0, min(0.05, end - time.monotonic()))
                        if rem > 0:
                            self._transport.wait_readable(rem)
            raise DeviceError(tr("err.no_response", cmd=f"{packet[1]:#x}"))

    # --- comandos ----------------------------------------------------------
    def read_flash(self, addr, length):
        out = bytearray()
        while length > 0:
            n = min(CHUNK, length)
            r = self.xfer(make_packet(CMD["READ_FLASH"], addr, n))
            out += r[6:6 + n]
            addr += n
            length -= n
        return bytes(out)

    def read_all_flash(self, progress=None):
        out = bytearray()
        for addr in range(0, FLASH_SIZE, 0x100):
            chunk_len = min(0x100, FLASH_SIZE - addr)
            for attempt in range(3):
                try:
                    out += self.read_flash(addr, chunk_len)
                    break
                except DeviceError:
                    if attempt == 2 or not self.online():
                        raise
                    time.sleep(0.05)
            if progress:
                progress(len(out) / FLASH_SIZE)
        return bytes(out)

    def write_flash(self, addr, data):
        """Grava `data` na flash em blocos de até 10 bytes (cmd 7) e verifica."""
        data = bytes(data)
        if not data:
            return
        for attempt in range(3):
            pos = 0
            while pos < len(data):
                part = data[pos:pos + CHUNK]
                self.xfer(make_packet(CMD["WRITE_FLASH"], addr + pos, len(part), part))
                pos += len(part)
            back = self.read_flash(addr, len(data))
            if back == data:
                return
            if attempt < 2:
                time.sleep(0.03)
        raise DeviceError(tr("err.verify_failed", addr=f"{addr:#06x}"))

    def battery(self, timeout=1.0, retries=4):
        """-> (porcentagem, carregando, milivolts)"""
        d = self.xfer(make_packet(CMD["BATTERY"]), timeout=timeout, retries=retries)
        return d[6], bool(d[7]), (d[8] << 8) | d[9]

    def version(self):
        d = self.xfer(make_packet(CMD["READ_VERSION"]))
        return d[6], d[7]

    def online(self, timeout=0.6, retries=2):
        d = self.xfer(make_packet(CMD["ONLINE"]), timeout=timeout, retries=retries)
        return bool(d[6])

    def long_range(self):
        """Modo de longo alcance (somente receptor sem fio): True/False."""
        d = self.xfer(make_packet(CMD["GET_LONG_RANGE"]))
        return bool(d[6])

    def set_long_range(self, on):
        self.xfer(make_packet(CMD["SET_LONG_RANGE"], 0, 10, bytes([1 if on else 0])))

    def cid_mid(self):
        d = self.xfer(make_packet(CMD["READ_CIDMID"]))
        return d[6], d[7], d[8]

    def set_pc_driver_status(self, on):
        self.xfer(make_packet(CMD["PC_DRIVER_STATUS"], 0, 1, bytes([1 if on else 0])))

"""Protocolo HID do Redragon M719-WL (receptor 3554:F5D5 / cabo 3554:F55E).

Reimplementado a partir da engenharia reversa do app original (hidusb32.dll):
pacote de 17 bytes no relatório ID 8 (coleção vendor 0xff02):
    [0x08][cmd][0][addrH][addrL][len][dados<=10 em 6..15][chk]
    chk = (0x55 - soma(bytes 0..15)) & 0xFF
"""
import glob
import os
import select
import threading
import time

from .i18n import tr

VID = 0x3554
PIDS = (0xF5D5, 0xF55E)  # receptor sem fio, mouse por cabo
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


def _has_vendor_report8(descriptor: bytes) -> bool:
    """True se o descritor HID declara Report ID 8 (colecao vendor)."""
    i = 0
    while i < len(descriptor):
        h = descriptor[i]
        size = (0, 1, 2, 4)[h & 3]
        if (h & 0xFC) == 0x84 and descriptor[i + 1:i + 1 + size] == b"\x08":
            return True
        i += 1 + size
    return False


def find_hidraw():
    """Procura /dev/hidrawN com VID 3554 e Report ID 8, priorizando cabo USB-C (0xF55E)."""
    found = []
    for sysdir in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        try:
            uevent = open(os.path.join(sysdir, "device/uevent")).read().upper()
            ids = [l for l in uevent.splitlines() if l.startswith("HID_ID=")]
            if not ids:
                continue
            _, vid, pid = ids[0].split("=")[1].split(":")
            pid_i = int(pid, 16)
            if int(vid, 16) != VID or pid_i not in PIDS:
                continue
            desc = open(os.path.join(sysdir, "device/report_descriptor"), "rb").read()
            if _has_vendor_report8(desc):
                found.append(("/dev/" + os.path.basename(sysdir), pid_i))
        except OSError:
            continue
    if not found:
        return None, None
    found.sort(key=lambda item: 0 if item[1] == 0xF55E else 1)
    return found[0]


class Mouse:
    def __init__(self, path=None):
        self.path, self.pid = (path, None) if path else find_hidraw()
        if not self.path:
            raise DeviceError(tr("err.not_found"))
        self.fd = None
        self.lock = threading.RLock()
        self.last_input = []  # relatorios ID != 8 (movimento etc.), ignorados
        self.notices = []     # avisos do mouse (cmd 0x0A): bits do primeiro byte de dados

    # --- conexao -----------------------------------------------------------
    def open(self):
        try:
            self.fd = os.open(self.path, os.O_RDWR | os.O_NONBLOCK)
        except PermissionError as e:
            raise DeviceError(tr("err.permission", path=self.path)) from e
        return self

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def __enter__(self):
        return self.open()

    def __exit__(self, *a):
        self.close()

    # --- transferencia -----------------------------------------------------
    def _note(self, d):
        """Guarda avisos de mudanca de status do mouse (cmd 0x0A)."""
        if len(d) >= 17 and d[0] == REPORT_ID and d[1] == 0x0A and d[16] == checksum(d):
            self.notices.append(d[6])
            return True
        return False

    def _drain(self):
        deadline = time.monotonic() + 0.025
        for _ in range(512):
            if time.monotonic() >= deadline:
                break
            try:
                d = os.read(self.fd, 64)
            except BlockingIOError:
                break
            self._note(d)

    def poll_notices(self, timeout=0.0):
        """Le o que o mouse mandou sozinho e devolve a lista de avisos (bits)."""
        with self.lock:
            end = time.monotonic() + timeout
            while True:
                for _ in range(512):
                    try:
                        d = os.read(self.fd, 64)
                    except BlockingIOError:
                        break
                    self._note(d)
                rem = end - time.monotonic()
                if rem <= 0:
                    break
                select.select([self.fd], [], [], rem)
            out, self.notices = self.notices, []
            return out

    def xfer(self, packet, timeout=1.0, retries=4):
        """Envia 1 pacote e devolve a resposta (17 bytes, ID 8) do mesmo cmd."""
        check_addr = packet[1] in (CMD["READ_FLASH"], CMD["WRITE_FLASH"])
        with self.lock:
            for _ in range(retries):
                self._drain()
                os.write(self.fd, packet)
                end = time.monotonic() + timeout
                while time.monotonic() < end:
                    rem = max(0.0, min(0.05, end - time.monotonic()))
                    if not select.select([self.fd], [], [], rem)[0]:
                        continue
                    for _ in range(512):
                        try:
                            d = os.read(self.fd, 64)
                        except BlockingIOError:
                            break
                        if self._note(d) and packet[1] != 0x0A:
                            continue
                        if len(d) >= 17 and d[0] == REPORT_ID and d[1] == packet[1] and d[16] == checksum(d):
                            if check_addr and d[3:6] != packet[3:6]:
                                continue
                            time.sleep(0.008)  # o app original espera 8 ms
                            return d
                        if d and d[0] != REPORT_ID:
                            self.last_input.append(d)
                            del self.last_input[:-8]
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
        """Grava `data` na flash em blocos de ate 10 bytes (cmd 7) e confere."""
        data = bytes(data)
        pos = 0
        while pos < len(data):
            part = data[pos:pos + CHUNK]
            self.xfer(make_packet(CMD["WRITE_FLASH"], addr + pos, len(part), part))
            pos += len(part)
        back = self.read_flash(addr, len(data))
        if back != data:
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
        """Modo de longo alcance (so sem fio): True/False."""
        d = self.xfer(make_packet(CMD["GET_LONG_RANGE"]))
        return bool(d[6])

    def set_long_range(self, on):
        self.xfer(make_packet(CMD["SET_LONG_RANGE"], 0, 10, bytes([1 if on else 0])))

    def cid_mid(self):
        d = self.xfer(make_packet(CMD["READ_CIDMID"]))
        return d[6], d[7], d[8]

    def set_pc_driver_status(self, on):
        self.xfer(make_packet(CMD["PC_DRIVER_STATUS"], 0, 1, bytes([1 if on else 0])))

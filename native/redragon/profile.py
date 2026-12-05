"""Exportação e importação verificada de perfis (.invader.json e .bin legado)."""
import base64
from dataclasses import dataclass
import datetime
import hashlib
import json
import os

from .flash import CONFIG_FIELDS, FLASH_SIZE, Flash, N_MACROS, REPORT_RATES

FORMAT_ID = "invader-control-profile"
SCHEMA_VERSION = 1
MODEL_NAME = "Redragon Invader Pro M719RGB-PRO V2"
MAX_PROFILE_BYTES = 2 * 1024 * 1024

_CORE_FIELDS = ("report_rate", "max_dpi", "current_dpi", "key_debounce", "led_off_time")


class ProfileError(Exception):
    """Erro ao validar ou carregar arquivo de configuração."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass
class LoadedProfile:
    raw: bytes
    format_kind: str
    filename: str
    exported_at: str | None
    firmware: str | None
    summary: dict


def default_export_filename() -> str:
    return f"invader-pro-{datetime.date.today().isoformat()}.invader.json"


def validate_raw_flash(raw: bytes) -> bool:
    """Confirma que os bytes têm 6912 bytes e estrutura válida de flash do M719."""
    if not isinstance(raw, (bytes, bytearray)) or len(raw) != FLASH_SIZE:
        return False
    valid_pairs = 0
    for name in _CORE_FIELDS:
        off, _, _ = CONFIG_FIELDS[name]
        if raw[off + 1] == ((0x55 - raw[off]) & 0xFF):
            valid_pairs += 1
    if valid_pairs < 3:
        return False
    f = Flash(raw)
    if not (1 <= f.get("max_dpi") <= 8):
        return False
    if f.get("report_rate") not in REPORT_RATES:
        return False
    return True


def summarize_flash(raw: bytes) -> dict:
    """Extrai resumo legível de um dump de 6912 bytes."""
    f = Flash(raw)
    n = max(1, min(8, f.get("max_dpi")))
    cur = min(f.get("current_dpi"), n - 1) + 1
    macros = [f.macro(i) for i in range(N_MACROS)]
    active_macros = [m for m in macros if m.events]
    return {
        "polling_rate_hz": REPORT_RATES.get(f.get("report_rate"), 1000),
        "active_dpi_stages": n,
        "current_dpi_stage": cur,
        "dpi_values": [f.dpi_stage(i).dpi for i in range(n)],
        "debounce_ms": min(20, f.get("key_debounce")),
        "macros_count": len(active_macros),
        "macro_names": [m.name for m in active_macros],
    }


def export_profile(
    raw: bytes,
    *,
    vid: int | None = None,
    pid: int | None = None,
    firmware: tuple[int, int] | None = None,
) -> str:
    """Serializa a memória do dispositivo em JSON estruturado com checksum SHA-256."""
    raw_bytes = bytes(raw)
    if len(raw_bytes) != FLASH_SIZE:
        raise ValueError(f"Expected {FLASH_SIZE} bytes, got {len(raw_bytes)}")

    device = {"model": MODEL_NAME}
    if vid is not None:
        device["vid"] = f"{vid:04X}"
    if pid is not None:
        device["pid"] = f"{pid:04X}"
    if firmware is not None:
        device["firmware"] = f"{firmware[0]}.{firmware[1]:02d}"

    payload = {
        "format": FORMAT_ID,
        "schema_version": SCHEMA_VERSION,
        "app": "Invader Control",
        "device": device,
        "exported_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "summary": summarize_flash(raw_bytes),
        "flash": {
            "size": FLASH_SIZE,
            "sha256": hashlib.sha256(raw_bytes).hexdigest(),
            "encoding": "base64",
            "data": base64.b64encode(raw_bytes).decode("ascii"),
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def load_profile(path: str) -> LoadedProfile:
    """Carrega e valida arquivo `.invader.json` (com SHA-256) ou `.bin` legado."""
    size = os.path.getsize(path)
    if size > MAX_PROFILE_BYTES:
        raise ProfileError("set.cfg.import_invalid")
    with open(path, "rb") as fh:
        data = fh.read()

    fname = os.path.basename(path)
    looks_json = fname.lower().endswith(".json") or data.lstrip().startswith(b"{")
    if looks_json:
        try:
            obj = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            raise ProfileError("set.cfg.import_invalid") from e
        if not isinstance(obj, dict) or obj.get("format") != FORMAT_ID:
            raise ProfileError("set.cfg.import_unsupported")
        if obj.get("schema_version") != SCHEMA_VERSION:
            raise ProfileError("set.cfg.import_unsupported")
        flash_obj = obj.get("flash")
        if not isinstance(flash_obj, dict) or flash_obj.get("encoding") != "base64":
            raise ProfileError("set.cfg.import_invalid")
        b64 = flash_obj.get("data")
        if not isinstance(b64, str):
            raise ProfileError("set.cfg.import_invalid")
        try:
            raw = base64.b64decode(b64.encode("ascii"), validate=True)
        except Exception as e:
            raise ProfileError("set.cfg.import_corrupt") from e
        if len(raw) != FLASH_SIZE:
            raise ProfileError("set.cfg.import_corrupt")
        expected_sha = str(flash_obj.get("sha256", "")).strip().lower()
        if hashlib.sha256(raw).hexdigest() != expected_sha:
            raise ProfileError("set.cfg.import_corrupt")
        if not validate_raw_flash(raw):
            raise ProfileError("set.cfg.import_invalid")
        dev = obj.get("device") if isinstance(obj.get("device"), dict) else {}
        return LoadedProfile(
            raw=raw,
            format_kind="json",
            filename=fname,
            exported_at=obj.get("exported_at") if isinstance(obj.get("exported_at"), str) else None,
            firmware=dev.get("firmware") if isinstance(dev.get("firmware"), str) else None,
            summary=summarize_flash(raw),
        )

    if not validate_raw_flash(data):
        raise ProfileError("set.cfg.import_invalid")
    return LoadedProfile(
        raw=data,
        format_kind="bin",
        filename=fname,
        exported_at=None,
        firmware=None,
        summary=summarize_flash(data),
    )

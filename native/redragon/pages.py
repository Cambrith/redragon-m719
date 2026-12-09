"""Telas do configurador: Botoes, Sensor, Macros, Luz e Ajustes."""
import json
import os

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk  # noqa: E402

from . import i18n, keys, platform_utils, profile, widgets as W
from .backend import mv_to_percent
from .flash import (
    DPIStage,
    KeyFn,
    Macro,
    MacroEvent,
    N_MACROS,
    REPORT_RATES as FLASH_REPORT_RATES,
    Shortcut,
)
from .i18n import tr
from .protocol import (
    BRAND_NAME,
    BT_PID,
    HARDWARE_REV,
    MODEL_CODE,
    PRODUCT_LINE,
)
from .widgets import (action_button, combo_row, group, scale_row, set_combo, set_scale, set_spin,
                      set_switch, spin_row, switch_row)

# ---- tabelas copiadas do app original (valores da flash) --------------------
REPORT_RATES = [(125, 8), (250, 4), (500, 2), (1000, 1)]   # o manual so lista ate 1000 Hz
LOD = [("lod.07", 3), ("lod.1", 1), ("lod.2", 2)]
MODES = [("sensor.mode.lp", 0), ("sensor.mode.hp", 1), ("sensor.mode.wired", 0x10)]
FULL_PERF = [3, 6, 12, 30, 60, 90]
DPI_EFFECT = [("dpiled.off", 0), ("dpiled.steady", 1), ("dpiled.breathing", 2)]
POWER_TIMES = [1, 3, 6, 15, 18, 30, 60, 90, 120, 150, 180, 210, 240]
LED_MODES = [
    ("light.mode.off", 0),
    ("light.mode.rainbow_flow", 1),
    ("light.mode.solid", 2),
    ("light.mode.rainbow_static", 3),
    ("light.mode.neon", 4),
    ("light.mode.rainbow_flash", 5),
    ("light.mode.colorful_static", 6),
]
DPI_BRIGHT = {1: 16, 2: 30, 3: 60, 4: 90, 5: 128, 6: 150, 7: 180, 8: 210, 9: 230, 10: 255}

# 8 botoes fisicos: (numero do manual, indice na flash, x, y do centro sobre dev1.png, chave i18n)
PHYS_SPEC = [
    (1, 0, 184, 212, "phys.1"),
    (2, 1, 94, 140, "phys.2"),
    (3, 2, 126, 179, "phys.3"),
    (4, 5, 240, 252, "phys.4"),
    (5, 4, 296, 192, "phys.5"),
    (6, 3, 342, 173, "phys.6"),
    (7, 9, 191, 113, "phys.7"),
    (8, 10, 227, 89, "phys.8"),
]


def _load_local_device_info() -> dict:
    path = os.path.join(platform_utils.config_dir(), "device-local.json")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _mask_bullets(text: str) -> str:
    parts = [p.strip() for p in str(text).split("·") if p.strip()]
    if len(parts) > 1:
        return "  ·  ".join("•" * max(6, min(12, len(p))) for p in parts)
    return "•" * max(8, min(18, len(str(text).strip())))


def phys_buttons():
    return [(n, idx, cx, cy, tr(key)) for n, idx, cx, cy, key in PHYS_SPEC]


def index_of(table, value, default=0):
    for i, (_, v) in enumerate(table):
        if v == value:
            return i
    return default


def bright_index(raw):
    for i, v in DPI_BRIGHT.items():
        if v == raw:
            return i
    return 5


def _palette():
    """Cor central de cada 5Light/colorN.png (as cores prontas do app original)."""
    from gi.repository import GdkPixbuf
    out = []
    for i in range(1, 15):
        pb = GdkPixbuf.Pixbuf.new_from_file(os.path.join(W.RES, f"5Light/color{i}.png"))
        px, o = pb.get_pixels(), 14 * pb.get_rowstride() + 14 * pb.get_n_channels()
        out.append((px[o], px[o + 1], px[o + 2]))
    return out


PALETTE = _palette()


class Page(Gtk.ScrolledWindow):
    max_width = 900
    hardware_only = True

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.loading = False
        self._layout_mode = "standard"
        self.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.set_vexpand(True)
        self.clamp = Adw.Clamp(maximum_size=self.max_width, tightening_threshold=self.max_width - 120)
        self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        for side in ("top", "bottom", "start", "end"):
            getattr(self.box, f"set_margin_{side}")(24)
        self.clamp.set_child(self.box)
        if self.hardware_only:
            self._view_stack = Gtk.Stack()
            self._view_stack.set_vexpand(True)
            self._view_stack.add_named(self.clamp, "content")
            self._view_stack.add_named(
                W.make_bluetooth_notice(on_open_settings=lambda: self.ctx.select_tab(4)),
                "bt_notice",
            )
            self._view_stack.set_visible_child_name("content")
            self.set_child(self._view_stack)
        else:
            self._view_stack = None
            self.set_child(self.clamp)

    @property
    def f(self):
        return self.ctx.backend.flash

    def set_layout_mode(self, mode):
        self._layout_mode = mode
        margin = 14 if mode == "compact" else 28 if mode == "wide" else 24
        for side in ("top", "bottom", "start", "end"):
            getattr(self.box, f"set_margin_{side}")(margin)
        max_sz = min(1540, int(self.max_width * 1.24)) if mode == "wide" else self.max_width
        self.clamp.set_maximum_size(max_sz)
        self.clamp.set_tightening_threshold(max(480, max_sz - 120))
        self._on_layout_mode(mode)

    def _on_layout_mode(self, mode):
        pass

    @staticmethod
    def _apply_two_col(row, mode):
        compact = mode == "compact"
        row.set_orientation(Gtk.Orientation.VERTICAL if compact else Gtk.Orientation.HORIZONTAL)
        row.set_homogeneous(not compact)
        row.set_spacing(18 if compact else 24)

    def changed(self):
        if not self.loading:
            self.ctx.backend.request_save()

    def reload(self):
        if self.hardware_only and self.f is None:
            return
        self.loading = True
        try:
            self.refresh()
        finally:
            self.loading = False

    def set_hardware_editable(self, editable: bool, has_flash: bool):
        if self._view_stack is not None:
            self._view_stack.set_visible_child_name("content" if has_flash else "bt_notice")
        self.box.set_sensitive(editable)

    def refresh(self):
        pass

    def refresh_info(self):
        pass


def two_columns(spacing=24, homogeneous=True):
    """Layout em duas colunas lado a lado para aproveitar melhor a tela."""
    row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=spacing)
    row.set_homogeneous(homogeneous)
    left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
    right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
    left.set_hexpand(True)
    right.set_hexpand(True)
    left.set_valign(Gtk.Align.START)
    right.set_valign(Gtk.Align.START)
    row.append(left)
    row.append(right)
    return row, left, right


# ============================================================================
class ButtonPage(Page):
    max_width = 1200

    def __init__(self, ctx):
        super().__init__(ctx)
        self.sel = 0                      # indice na flash do botao em edicao
        self.sub_items = []
        self.phys = phys_buttons()
        self.main_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        self.box.append(self.main_row)

        # ---- esquerda: foto original do mouse + editor do botao selecionado
        self.left_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        self.left_col.set_size_request(480, -1)
        self.left_col.set_hexpand(False)
        self.view = W.MousePhoto(self.phys, self._select)
        self.left_col.append(self.view)
        self.main_row.append(self.left_col)

        # ---- direita: lista dos 8 botoes + restaurar
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        right.set_hexpand(True)
        self.main_row.append(right)
        g = group(tr("buttons.group.title"), tr("buttons.group.desc"))
        self.rows = {}
        for n, idx, cx, cy, name in self.phys:
            r = Adw.ActionRow(title=name)
            r.set_activatable(True)
            num = Gtk.Label(label=str(n))
            num.add_css_class("keynum")
            num.set_halign(Gtk.Align.CENTER)
            num.set_valign(Gtk.Align.CENTER)
            num.set_size_request(28, 28)
            r.add_prefix(num)
            r.add_suffix(Gtk.Image.new_from_icon_name("go-next-symbolic"))
            r.connect("activated", lambda _r, i=idx: self._select(i))
            g.add(r)
            self.rows[idx] = r
        right.append(g)

        self.edit = group()
        self.dd_main = combo_row(tr("buttons.field.function"),
                                 [keys.fn_label(k[0]) for k in keys.KEY_FUNCTIONS], self._main)
        self.dd_sub = combo_row(tr("buttons.field.option"), ["—"], self._sub)
        self.combo_row_ = action_button(tr("buttons.field.combo"), tr("buttons.field.record"),
                                        self._record_combo, css="suggested-action")
        self.fire_t = spin_row(tr("buttons.field.repeats"), 0, 3, 1, lambda v: self._fire(),
                               tr("buttons.field.repeats_sub"))
        self.fire_i = spin_row(tr("buttons.field.interval"), 10, 255, 1, lambda v: self._fire(),
                               tr("buttons.field.interval_sub"))
        for w in (self.dd_main, self.dd_sub, self.combo_row_, self.fire_t, self.fire_i):
            self.edit.add(w)
        self.view.add_editor(self.edit)

        tools = group()
        tools.add(action_button(tr("buttons.reset.title"), tr("common.restore"), self._reset_keys,
                                tr("buttons.reset.sub")))
        right.append(tools)

    def _on_layout_mode(self, mode):
        compact = mode == "compact"
        wide = mode == "wide"
        self.main_row.set_orientation(Gtk.Orientation.VERTICAL if compact else Gtk.Orientation.HORIZONTAL)
        self.main_row.set_spacing(18 if compact else 24)
        self.left_col.set_size_request(-1 if compact else (530 if wide else 480), -1)
        self.view.set_scale(0.84 if compact else (1.12 if wide else 1.0))

    # ---------------------------------------------------------------- dados
    def _macros(self):
        return [self.f.macro(i) for i in range(N_MACROS)]

    def _sub_list(self, fn_id):
        if fn_id == "macro":
            m = [(mc.name or tr("buttons.macro.empty_slot", n=i + 1), 6, i)
                 for i, mc in enumerate(self._macros()) if mc.events]
            return m or [(tr("buttons.macro.none"), 6, 0)]
        return [(keys.sub_label(k), tt, vv) for k, tt, vv in keys.SUB_FUNCTIONS.get(fn_id, [])]

    def refresh(self):
        macros = self._macros()
        for n, idx, cx, cy, name in self.phys:
            fn, sc = self.f.key(idx), self.f.shortcut(idx)
            self.rows[idx].set_subtitle(keys.describe_key(fn, macros, sc))
            on = idx == self.sel
            (self.rows[idx].add_css_class if on else self.rows[idx].remove_css_class)("selected-key")
        self.view.set_selected(self.sel)
        self._load_key()

    def _classify(self, fn, sc):
        ids = [k[0] for k in keys.KEY_FUNCTIONS]
        v = fn.p1 | (fn.p2 << 8)
        if fn.type == 5:
            if sc.events and sc.events[0][1] == 2:
                usage = sc.events[0][2] | (sc.events[0][3] << 8)
                subs = keys.SUB_FUNCTIONS["media"]
                return ids.index("media"), next((i for i, (_, _, val) in enumerate(subs) if val == usage), 0)
            return ids.index("combo"), None
        for i, (fn_id, t, val, sub) in enumerate(keys.KEY_FUNCTIONS):
            if sub:
                for k, (_, tt, vv) in enumerate(self._sub_list(fn_id)):
                    if tt == fn.type and (vv == fn.p1 if tt == 6 else vv == v) and fn.type != 5:
                        return i, k
            elif t == fn.type and (val == v or t in (4, 7, 0)):
                return i, None
        return ids.index("disabled"), None

    def _load_key(self):
        fn, sc = self.f.key(self.sel), self.f.shortcut(self.sel)
        mi, si = self._classify(fn, sc)
        fn_id = keys.KEY_FUNCTIONS[mi][0]
        set_combo(self.dd_main, mi)
        has_sub = keys.KEY_FUNCTIONS[mi][3]
        self.dd_sub.set_visible(has_sub)
        if has_sub:
            self.sub_items = self._sub_list(fn_id)
            set_combo(self.dd_sub, si or 0, [n for n, _, _ in self.sub_items])
        combo, fire = fn_id == "combo", fn_id == "fire"
        self.combo_row_.set_visible(combo)
        if combo:
            self.combo_row_.set_subtitle(self._combo_text(sc))
        self.fire_t.set_visible(fire)
        self.fire_i.set_visible(fire)
        if fire:
            set_spin(self.fire_t, fn.p1)
            set_spin(self.fire_i, max(10, fn.p2))

    @staticmethod
    def _combo_text(sc):
        if not sc.events:
            return tr("buttons.combo.none")
        parts = []
        for st, typ, a, b in sc.events:
            if st != 0:
                continue
            parts.append(keys.format_mods(a) if typ == keys.EV_MODIFIER else keys.hid_name(a, f"{a:#x}"))
        return " + ".join(parts)

    # ---------------------------------------------------------------- acoes
    def _select(self, idx):
        self.sel = idx
        self.reload()

    def _set_key(self, fn):
        self.f.set_key(self.sel, fn)
        self.reload()
        self.changed()

    def _fn_for(self, tt, vv):
        if tt == 5:                          # tecla de midia: vai para a tabela de atalhos
            lo, hi = vv & 0xFF, vv >> 8
            self.f.set_shortcut(self.sel, Shortcut([(0, 2, lo, hi), (1, 2, lo, hi)]))
            return KeyFn(5, 0, 0)
        return KeyFn(tt, vv & 0xFF, vv >> 8)

    def _main(self, i):
        if self.loading:
            return
        fn_id, t, val, sub = keys.KEY_FUNCTIONS[i]
        if sub:
            _, tt, vv = self._sub_list(fn_id)[0]
            fn = self._fn_for(tt, vv)
        elif fn_id == "fire":
            fn = KeyFn(4, 0, 20)
        else:
            fn = KeyFn(t, val & 0xFF, val >> 8)
        self._set_key(fn)

    def _sub(self, i):
        if self.loading or not self.sub_items:
            return
        _, tt, vv = self.sub_items[i]
        self._set_key(self._fn_for(tt, vv))

    def _fire(self):
        if self.loading:
            return
        self._set_key(KeyFn(4, int(self.fire_t.get_value()), max(10, int(self.fire_i.get_value()))))

    def _record_combo(self):
        self.ctx.record_combo(self._combo_done)

    def _combo_done(self, events):
        if not events:
            return
        down = [(0, t, a, b) for t, a, b in events[:3]]
        up = [(1, t, a, b) for t, a, b in reversed(events[:3])]
        self.f.set_shortcut(self.sel, Shortcut(down + up))
        self._set_key(KeyFn(5, 0, 0))

    def _reset_keys(self):
        defaults = {0: KeyFn(1, 1, 0), 1: KeyFn(1, 2, 0), 2: KeyFn(1, 4, 0), 3: KeyFn(1, 8, 0), 4: KeyFn(1, 16, 0)}
        for idx, fn in defaults.items():
            self.f.set_key(idx, fn)
        self.reload()
        self.changed()
        self.ctx.toast(tr("bt.staged.queued" if self.ctx.backend.conn_mode == "bluetooth" else "buttons.reset.toast"))


# ============================================================================
class SensorPage(Page):
    max_width = 1200

    def __init__(self, ctx):
        super().__init__(ctx)
        self.sel = None
        self._last_cur = None
        self._cols, left, right = two_columns()
        self.box.append(self._cols)

        # ---- coluna esquerda: DPI + Luz do DPI
        g = group(tr("sensor.dpi.title"), tr("sensor.dpi.desc"))
        self.dd_n = combo_row(tr("sensor.dpi.active_count"), [str(i) for i in range(1, 9)],
                              self._n_changed, tr("sensor.dpi.active_count_sub"))
        g.add(self.dd_n)
        self.chips_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        for s in ("top", "bottom", "start", "end"):
            getattr(self.chips_box, f"set_margin_{s}")(10)
        self._chips_n = None
        self.chips = []
        for i in range(8):
            c = W.StageChip()
            c.connect("toggled", lambda b, i=i: b.get_active() and self._select(i))
            if self.chips:
                c.set_group(self.chips[0])
            self.chips.append(c)
        crow = Adw.PreferencesRow()
        crow.set_activatable(False)
        crow.set_child(self.chips_box)
        g.add(crow)
        self.sc_dpi = scale_row(tr("sensor.dpi.selected"), 100, 16000, 100, self._dpi,
                                tr("sensor.dpi.range"), width=190)
        g.add(self.sc_dpi)
        self.color_row = Adw.ActionRow(title=tr("sensor.dpi.color"), subtitle=tr("sensor.dpi.color_sub"))
        self.color_btn = W.ColorButton(on_change=self._color, parent_fn=lambda: self.ctx.win)
        self.color_row.add_suffix(self.color_btn)
        g.add(self.color_row)
        g.add(action_button(tr("sensor.dpi.use_now"), tr("sensor.dpi.use_now_btn"), self._use_now,
                            tr("sensor.dpi.use_now_sub"), css="suggested-action"))
        left.append(g)

        g4 = group(tr("sensor.dpiled.title"), tr("sensor.dpiled.desc"))
        self.dd_eff = combo_row(tr("sensor.dpiled.effect"), [tr(m[0]) for m in DPI_EFFECT], self._effect)
        self.sc_speed = scale_row(tr("sensor.dpiled.speed"), 1, 5, 1, self._dpi_speed, width=190)
        self.sc_bright = scale_row(tr("sensor.dpiled.bright"), 1, 10, 1, self._dpi_bright, width=190)
        for w in (self.dd_eff, self.sc_speed, self.sc_bright):
            g4.add(w)
        left.append(g4)

        # ---- coluna direita: Taxa de resposta + Sensor
        g2 = group(tr("sensor.rate.title"))
        r = Adw.ActionRow(title=tr("sensor.rate.freq"), subtitle=tr("sensor.rate.freq_sub"))
        seg = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        seg.add_css_class("linked")
        seg.set_valign(Gtk.Align.CENTER)
        self.rate_btns = []
        for hz, val in REPORT_RATES:
            b = Gtk.ToggleButton(label=f"{hz} Hz")
            b.connect("toggled", lambda btn, v=val: btn.get_active() and self._rate(v))
            if self.rate_btns:
                b.set_group(self.rate_btns[0][1])
            seg.append(b)
            self.rate_btns.append((val, b))
        r.add_suffix(seg)
        g2.add(r)
        right.append(g2)

        g3 = group(tr("sensor.group.title"))
        self.dd_mode = combo_row(tr("sensor.mode"), [tr(m[0]) for m in MODES], self._mode)
        self.dd_lod = combo_row(tr("sensor.lod"), [tr(m[0]) for m in LOD], self._lod, tr("sensor.lod_sub"))
        self.sw_ripple = switch_row(tr("sensor.ripple"), lambda v: self._bool("ripple_control", v),
                                    tr("sensor.ripple_sub"))
        self.sw_fix = switch_row(tr("sensor.linear"), lambda v: self._bool("linear_correction", v),
                                 tr("sensor.linear_sub"))
        self.sw_sync = switch_row(tr("sensor.sync"), lambda v: self._bool("motion_sync", v),
                                  tr("sensor.sync_sub"))
        self.sw_full = switch_row(tr("sensor.full"), self._full_sw, tr("sensor.full_sub"))
        self.dd_full = combo_row(tr("sensor.full_dur"), [i18n.format_duration(v) for v in FULL_PERF], self._full)
        for w in (self.dd_mode, self.dd_lod, self.sw_ripple, self.sw_fix, self.sw_sync, self.sw_full, self.dd_full):
            g3.add(w)
        right.append(g3)

    def _on_layout_mode(self, mode):
        self._apply_two_col(self._cols, mode)

    def _layout_chips(self, n):
        """Organiza 1–8 níveis de DPI de forma equilibrada (1–5 em linha reta; 6=3+3; 7=4+3; 8=4+4)."""
        if n == self._chips_n:
            return
        for c in self.chips:
            p = c.get_parent()
            if p is not None:
                p.remove(c)
        while (row := self.chips_box.get_first_child()) is not None:
            self.chips_box.remove(row)

        if n <= 5:
            slices = [range(0, n)]
        elif n == 6:
            slices = [range(0, 3), range(3, 6)]
        elif n == 7:
            slices = [range(0, 4), range(4, 7)]
        else:
            slices = [range(0, 4), range(4, 8)]

        for sl in slices:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            row.set_homogeneous(True)
            for i in sl:
                self.chips[i].set_visible(True)
                row.append(self.chips[i])
            self.chips_box.append(row)
        self._chips_n = n

    # ------------------------------------------------------------------ carga
    def refresh(self):
        f = self.f
        n = max(1, min(8, f.get("max_dpi")))
        cur = min(f.get("current_dpi"), n - 1)
        if self.sel is None or (self._last_cur is not None and cur != self._last_cur):
            self.sel = cur
        else:
            self.sel = min(self.sel, n - 1)
        self._last_cur = cur
        set_combo(self.dd_n, n - 1)
        self._layout_chips(n)
        for i, c in enumerate(self.chips):
            st = f.dpi_stage(i)
            c.set_visible(i < n)
            c.set_data(st.dpi, st.color, i == cur)
            if i == self.sel and not c.get_active():
                c.set_active(True)
        st = f.dpi_stage(self.sel)
        set_scale(self.sc_dpi, max(100, min(16000, st.dpi)))
        self.color_btn.set_rgb(st.color)
        rate = f.get("report_rate")
        for val, b in self.rate_btns:
            if val == rate and not b.get_active():
                b.set_active(True)
        set_combo(self.dd_mode, index_of(MODES, f.get("sensor_power_save")))
        set_combo(self.dd_lod, index_of(LOD, f.get("silence_height")))
        set_switch(self.sw_ripple, f.get("ripple_control"))
        set_switch(self.sw_fix, f.get("linear_correction"))
        set_switch(self.sw_sync, f.get("motion_sync"))
        set_switch(self.sw_full, f.get("sensor_custom_sleep"))
        set_combo(self.dd_full, FULL_PERF.index(v) if (v := f.get("sensor_sleep_time")) in FULL_PERF else 1)
        self.dd_full.set_sensitive(f.get("sensor_custom_sleep"))
        led = f.dpi_led()
        set_combo(self.dd_eff, index_of(DPI_EFFECT, led["mode"] if led["enable"] else 0))
        set_scale(self.sc_speed, max(1, min(5, led["speed"])))
        set_scale(self.sc_bright, bright_index(led["brightness"]))

    # ----------------------------------------------------------------- acoes
    def _n_changed(self, idx):
        if self.loading or not self.f:
            return
        self.f.set("max_dpi", idx + 1)
        if self.f.get("current_dpi") > idx:
            self.f.set("current_dpi", idx)
        self.reload()
        self.changed()

    def _select(self, i):
        if self.loading:
            return
        self.sel = i
        self.reload()

    def _use_now(self):
        self.f.set("current_dpi", self.sel)
        self.reload()
        self.changed()

    def _dpi(self, v):
        if self.loading or not self.f:
            return
        v = max(100, round(v / 100) * 100)
        st = self.f.dpi_stage(self.sel)
        st.x = st.y = DPIStage.code_for(v)
        st.ex = 0
        self.f.set_dpi_stage(self.sel, st)
        self.chips[self.sel].set_data(st.dpi, st.color, self.sel == self.f.get("current_dpi"))
        self.changed()

    def _color(self, rgb):
        if self.loading or not self.f:
            return
        st = self.f.dpi_stage(self.sel)
        st.color = tuple(rgb)
        self.f.set_dpi_stage(self.sel, st)
        self.chips[self.sel].set_data(st.dpi, st.color, self.sel == self.f.get("current_dpi"))
        self.changed()

    def _rate(self, val):
        if self.loading or not self.f:
            return
        self.f.set("report_rate", val)
        self.changed()

    def _mode(self, i):
        self.f.set("sensor_power_save", MODES[i][1])
        self.changed()

    def _lod(self, i):
        self.f.set("silence_height", LOD[i][1])
        self.changed()

    def _full_sw(self, v):
        self.f.set("sensor_custom_sleep", v)
        self.dd_full.set_sensitive(v)
        self.changed()

    def _full(self, i):
        self.f.set("sensor_sleep_time", FULL_PERF[i])
        self.changed()

    def _bool(self, name, v):
        self.f.set(name, v)
        self.changed()

    def _effect(self, i):
        led = self.f.dpi_led()
        mode = DPI_EFFECT[i][1]
        self.f.set_dpi_led(mode if mode else led["mode"], led["brightness"], led["speed"], mode != 0)
        self.changed()

    def _dpi_speed(self, v):
        if self.loading or not self.f:
            return
        led = self.f.dpi_led()
        self.f.set_dpi_led(led["mode"], led["brightness"], v, led["enable"])
        self.changed()

    def _dpi_bright(self, v):
        if self.loading or not self.f:
            return
        led = self.f.dpi_led()
        self.f.set_dpi_led(led["mode"], DPI_BRIGHT[v], led["speed"], led["enable"])
        self.changed()


# ============================================================================
class MacroPage(Page):
    max_width = 1240

    def __init__(self, ctx):
        super().__init__(ctx)
        self.sel = None
        self.draft_slot = None
        self.rec = False
        self.last_t = None
        self._fixed_delay = False
        self._block = False
        self.macros = [Macro() for _ in range(N_MACROS)]

        self.cols = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        self.cols.set_vexpand(True)
        self.box.append(self.cols)

        # ---- esquerda: barra lateral limpa de macros
        self.sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.sidebar.add_css_class("studio-card")
        self.sidebar.set_size_request(290, -1)
        self.sidebar.set_vexpand(True)

        sb_head = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        sb_title = Gtk.Label(label=tr("macro.col.macros"), xalign=0)
        sb_title.add_css_class("heading")
        sb_title.set_hexpand(True)
        self.slots_pill = Gtk.Label(label="0 / 16")
        self.slots_pill.add_css_class("slot-pill")
        self.slots_pill.set_valign(Gtk.Align.CENTER)
        btn_new = Gtk.Button()
        btn_new.add_css_class("suggested-action")
        btn_new_box = Gtk.Box(spacing=5)
        btn_new_box.append(Gtk.Image.new_from_icon_name("list-add-symbolic"))
        btn_new_box.append(Gtk.Label(label=tr("macro.btn.new_short")))
        btn_new.set_child(btn_new_box)
        btn_new.connect("clicked", lambda *_: self._new())
        sb_head.append(sb_title)
        sb_head.append(self.slots_pill)
        sb_head.append(btn_new)
        self.sidebar.append(sb_head)

        self.sb_stack = Gtk.Stack()
        self.sb_stack.set_vexpand(True)

        sb_empty = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        sb_empty.set_valign(Gtk.Align.CENTER)
        sb_empty.set_halign(Gtk.Align.CENTER)
        sb_empty.set_margin_top(24)
        sb_empty.set_margin_bottom(24)
        e_ico = W.MacroEmptyGlyph(44)
        e_t = Gtk.Label(label=tr("macro.empty_list"))
        e_t.add_css_class("heading")
        e_s = Gtk.Label(label=tr("macro.empty_list_sub"))
        e_s.add_css_class("dim")
        e_s.set_justify(Gtk.Justification.CENTER)
        e_s.set_wrap(True)
        e_s.set_max_width_chars(28)
        for w in (e_ico, e_t, e_s):
            sb_empty.append(w)
        self.sb_stack.add_named(sb_empty, "empty")

        self.lst_macros = Gtk.ListBox()
        self.lst_macros.add_css_class("navigation-sidebar")
        self.lst_macros.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.lst_macros.connect("row-selected", self._macro_selected)
        sw_sb = Gtk.ScrolledWindow()
        sw_sb.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sw_sb.set_child(self.lst_macros)
        sw_sb.set_min_content_height(320)
        sw_sb.set_vexpand(True)
        self.sb_stack.add_named(sw_sb, "list")
        self.sidebar.append(self.sb_stack)
        self.cols.append(self.sidebar)

        # ---- direita: workspace de edicao / boas-vindas
        self.studio_stack = Gtk.Stack()
        self.studio_stack.set_hexpand(True)
        self.studio_stack.set_vexpand(True)

        # Boas-vindas
        welcome = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        welcome.add_css_class("studio-card")
        welcome.set_valign(Gtk.Align.CENTER)
        welcome.set_halign(Gtk.Align.CENTER)
        for s in ("top", "bottom", "start", "end"):
            getattr(welcome, f"set_margin_{s}")(24)
        w_ico = W.MacroGlyph(68)
        w_title = Gtk.Label(label=tr("macro.welcome.title"))
        w_title.add_css_class("title-2")
        w_desc = Gtk.Label(label=tr("macro.welcome.desc"))
        w_desc.add_css_class("dim")
        w_desc.set_wrap(True)
        w_desc.set_max_width_chars(46)
        w_desc.set_justify(Gtk.Justification.CENTER)
        w_cta = Gtk.Button(label=tr("macro.welcome.cta"))
        w_cta.add_css_class("suggested-action")
        w_cta.add_css_class("pill")
        w_cta.set_halign(Gtk.Align.CENTER)
        w_cta.connect("clicked", lambda *_: self._new())
        for w in (w_ico, w_title, w_desc, w_cta):
            welcome.append(w)
        self.studio_stack.add_named(welcome, "welcome")

        # Editor completo
        editor = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        editor.set_vexpand(True)

        # 1. Header Card
        head_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        head_card.add_css_class("studio-card")

        top_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.name_entry = Gtk.Entry()
        self.name_entry.set_placeholder_text(tr("macro.name"))
        self.name_entry.set_max_length(29)
        self.name_entry.set_hexpand(True)
        self.name_entry.add_css_class("macro-name-entry")
        self.name_entry.connect("changed", lambda e: self._rename(e.get_text()))
        top_bar.append(self.name_entry)

        self.rec_btn = Gtk.Button()
        self.rec_btn_box = Gtk.Box(spacing=6)
        self.rec_ico = Gtk.Image.new_from_icon_name("media-record-symbolic")
        self.rec_lbl = Gtk.Label(label=tr("macro.rec.start_short"))
        self.rec_btn_box.append(self.rec_ico)
        self.rec_btn_box.append(self.rec_lbl)
        self.rec_btn.set_child(self.rec_btn_box)
        self.rec_btn.connect("clicked", lambda *_: self._toggle_rec())
        top_bar.append(self.rec_btn)

        self.revert_btn = Gtk.Button()
        rev_box = Gtk.Box(spacing=5)
        rev_box.append(Gtk.Image.new_from_icon_name("edit-undo-symbolic"))
        rev_box.append(Gtk.Label(label=tr("macro.btn.revert")))
        self.revert_btn.set_child(rev_box)
        self.revert_btn.set_visible(False)
        self.revert_btn.connect("clicked", lambda *_: self._revert())
        top_bar.append(self.revert_btn)

        self.save_btn = Gtk.Button(label=tr("macro.btn.save_short"))
        self.save_btn.add_css_class("suggested-action")
        self.save_btn.connect("clicked", lambda *_: self._save())
        top_bar.append(self.save_btn)
        head_card.append(top_bar)

        meta_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.cap_lbl = Gtk.Label(label="", xalign=0)
        self.cap_lbl.add_css_class("dim")
        self.cap_lbl.set_hexpand(True)
        self.unsaved_pill = Gtk.Label(label=tr("macro.unsaved"))
        self.unsaved_pill.add_css_class("unsaved-pill")
        self.unsaved_pill.set_visible(False)
        meta_bar.append(self.cap_lbl)
        meta_bar.append(self.unsaved_pill)
        head_card.append(meta_bar)

        self.cap_bar = Gtk.ProgressBar()
        self.cap_bar.add_css_class("cap-bar")
        head_card.append(self.cap_bar)

        # Timing strip
        timing_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        timing_row.set_margin_top(2)
        t_lbl = Gtk.Label(label=tr("macro.timing.label"), xalign=0)
        t_lbl.add_css_class("dim")
        timing_row.append(t_lbl)

        seg = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        seg.add_css_class("linked")
        self.btn_rt = Gtk.ToggleButton(label=tr("macro.timing.realtime"))
        self.btn_fx = Gtk.ToggleButton(label=tr("macro.timing.fixed"))
        self.btn_fx.set_group(self.btn_rt)
        self.btn_rt.set_active(True)
        self.btn_rt.connect("toggled", lambda b: self._set_timing_mode(False) if b.get_active() else None)
        self.btn_fx.connect("toggled", lambda b: self._set_timing_mode(True) if b.get_active() else None)
        seg.append(self.btn_rt)
        seg.append(self.btn_fx)
        timing_row.append(seg)

        self.delay_spin = Gtk.SpinButton.new_with_range(10, 2000, 10)
        self.delay_spin.set_value(50)
        self.delay_spin.set_numeric(True)
        self.delay_spin.set_width_chars(4)
        self.delay_spin.set_sensitive(False)
        ms_lbl = Gtk.Label(label="ms")
        ms_lbl.add_css_class("dim")
        timing_row.append(self.delay_spin)
        timing_row.append(ms_lbl)
        head_card.append(timing_row)
        editor.append(head_card)

        # 2. Recording Banner
        self.rec_rev = Gtk.Revealer()
        self.rec_rev.set_transition_type(Gtk.RevealerTransitionType.SLIDE_DOWN)
        rec_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        rec_bar.add_css_class("rec-banner")
        r_dot = Gtk.Image.new_from_icon_name("media-record-symbolic")
        r_dot.add_css_class("rec-dot")
        r_txt = Gtk.Label(label=tr("macro.rec.banner"), xalign=0)
        r_txt.set_wrap(True)
        rec_bar.append(r_dot)
        rec_bar.append(r_txt)
        self.rec_rev.set_child(rec_bar)
        editor.append(self.rec_rev)

        # 3. Timeline Card + Quick-Insert Bar
        tl_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        tl_card.add_css_class("studio-card")
        tl_card.set_vexpand(True)

        self.tl_stack = Gtk.Stack()
        self.tl_stack.set_vexpand(True)

        tl_empty = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        tl_empty.set_valign(Gtk.Align.CENTER)
        tl_empty.set_halign(Gtk.Align.CENTER)
        tl_empty.set_margin_top(36)
        tl_empty.set_margin_bottom(36)
        te_t = Gtk.Label(label=tr("macro.timeline.empty"))
        te_t.add_css_class("heading")
        te_s = Gtk.Label(label=tr("macro.timeline.empty_sub"))
        te_s.add_css_class("dim")
        te_s.set_wrap(True)
        te_s.set_max_width_chars(46)
        te_s.set_justify(Gtk.Justification.CENTER)
        tl_empty.append(te_t)
        tl_empty.append(te_s)
        self.tl_stack.add_named(tl_empty, "empty")

        self.lst_events = Gtk.ListBox()
        self.lst_events.add_css_class("boxed-list")
        self.lst_events.set_selection_mode(Gtk.SelectionMode.NONE)
        sw_ev = Gtk.ScrolledWindow()
        sw_ev.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sw_ev.set_child(self.lst_events)
        sw_ev.set_min_content_height(300)
        sw_ev.set_vexpand(True)
        self.tl_stack.add_named(sw_ev, "list")
        tl_card.append(self.tl_stack)

        # Quick-insert bar (quebra linha automaticamente em telas compactas)
        qbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        qbar.add_css_class("quick-bar")

        if hasattr(Adw, "WrapBox"):
            qflow = Adw.WrapBox(child_spacing=6, line_spacing=6)
            add_q = qflow.append
        else:
            qflow = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            add_q = qflow.append
        qflow.set_hexpand(True)

        qlbl = Gtk.Label(label=tr("macro.ins.label"))
        qlbl.add_css_class("dim")
        qlbl.set_margin_end(2)
        qlbl.set_valign(Gtk.Align.CENTER)
        add_q(qlbl)

        for lbl, fn in (
            ("+ " + tr("macro.ins.delay"), lambda: self._insert_delay()),
            ("+ " + tr("macro.ins.lclick"), lambda: self._insert_click(1)),
            ("+ " + tr("macro.ins.rclick"), lambda: self._insert_click(2)),
            ("+ " + tr("macro.ins.mclick"), lambda: self._insert_click(4)),
        ):
            b = Gtk.Button(label=lbl)
            b.connect("clicked", lambda *_, fn=fn: fn())
            add_q(b)

        # Popover + Tecla rápida
        key_btn = Gtk.MenuButton(label="+ " + tr("macro.ins.key"))
        kpop = Gtk.Popover()
        kgrid = Gtk.Grid(column_spacing=4, row_spacing=4)
        quick_keys = [
            ("Enter", keys.EV_KEY, 0x28),
            ("Tab", keys.EV_KEY, 0x2B),
            ("Esc", keys.EV_KEY, 0x29),
            (tr("key.space"), keys.EV_KEY, 0x2C),
            ("Backspace", keys.EV_KEY, 0x2A),
            ("Delete", keys.EV_KEY, 0x4C),
            ("Ctrl", keys.EV_MODIFIER, 0x01),
            ("Shift", keys.EV_MODIFIER, 0x02),
            ("Alt", keys.EV_MODIFIER, 0x04),
            ("Win", keys.EV_MODIFIER, 0x08),
        ]
        for idx_k, (klab, ktyp, kval) in enumerate(quick_keys):
            kb = Gtk.Button(label=klab)
            kb.add_css_class("flat")
            kb.connect("clicked", lambda *_, t=ktyp, v=kval, p=kpop: (p.popdown(), self._insert_key(t, v)))
            kgrid.attach(kb, idx_k % 2, idx_k // 2, 1, 1)
        kpop.set_child(kgrid)
        key_btn.set_popover(kpop)
        add_q(key_btn)

        more_btn = Gtk.MenuButton(label=tr("macro.ins.more"))
        pop = Gtk.Popover()
        pop_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        for lbl, mask in ((tr("fn.forward"), 16), (tr("fn.back"), 8)):
            mb = Gtk.Button(label=lbl)
            mb.add_css_class("flat")
            mb.connect("clicked", lambda *_, m=mask, p=pop: (p.popdown(), self._insert_click(m)))
            pop_box.append(mb)
        pop.set_child(pop_box)
        more_btn.set_popover(pop)
        add_q(more_btn)

        qbar.append(qflow)

        self.clear_btn = Gtk.Button(label=tr("macro.timeline.clear"))
        self.clear_btn.add_css_class("flat")
        self.clear_btn.set_valign(Gtk.Align.CENTER)
        self.clear_btn.connect("clicked", lambda *_: self._clear_events())
        qbar.append(self.clear_btn)
        tl_card.append(qbar)
        editor.append(tl_card)

        self.studio_stack.add_named(editor, "editor")
        self.cols.append(self.studio_stack)

    def _on_layout_mode(self, mode):
        compact = mode == "compact"
        wide = mode == "wide"
        self.cols.set_orientation(Gtk.Orientation.VERTICAL if compact else Gtk.Orientation.HORIZONTAL)
        self.cols.set_spacing(14 if compact else 20)
        self.sidebar.set_size_request(-1 if compact else (320 if wide else 290), 210 if compact else -1)
        self.sidebar.set_vexpand(not compact)

    # ------------------------------------------------------------------ estado
    def _visible_slots(self):
        return [i for i, m in enumerate(self.macros) if m.events or i == self.draft_slot]

    def _is_slot_unsaved(self, idx):
        if self.f is None or idx is None:
            return False
        cur = self.macros[idx]
        saved = self.f.macro(idx)
        if cur.name != saved.name or len(cur.events) != len(saved.events):
            return True
        return any(
            (a.state, a.type, a.value, a.delay) != (b.state, b.type, b.value, b.delay)
            for a, b in zip(cur.events, saved.events)
        )

    def refresh(self):
        self.stop_rec()
        self.macros = [self.f.macro(i) for i in range(N_MACROS)]
        self.draft_slot = None
        vis = self._visible_slots()
        if self.sel not in vis:
            self.sel = vis[0] if vis else None
        self._fill_macros()
        self._sync_editor()

    def _fill_macros(self):
        while (r := self.lst_macros.get_first_child()):
            self.lst_macros.remove(r)
        vis = self._visible_slots()
        used = sum(1 for m in self.macros if m.events)
        self.slots_pill.set_text(tr("macro.slots_used", used=used, total=N_MACROS))
        self.sb_stack.set_visible_child_name("list" if vis else "empty")

        selected_row = None
        for idx in vis:
            m = self.macros[idx]
            n_ev = len(m.events)
            sub = (
                tr("macro.draft_sub")
                if n_ev == 0
                else tr("macro.actions_count_one") if n_ev == 1
                else tr("macro.actions_count", n=n_ev)
            )
            if self._is_slot_unsaved(idx):
                sub += "  ·  ●"
            row = Adw.ActionRow(title=m.name or tr("macro.default_name", n=idx + 1), subtitle=sub)
            num = Gtk.Label(label=str(idx + 1))
            num.add_css_class("slot-pill")
            num.set_valign(Gtk.Align.CENTER)
            row.add_prefix(num)

            del_btn = Gtk.Button.new_from_icon_name("user-trash-symbolic")
            del_btn.add_css_class("flat")
            del_btn.set_valign(Gtk.Align.CENTER)
            del_btn.set_tooltip_text(tr("common.delete"))
            del_btn.connect("clicked", lambda *_b, slot=idx: self._delete_slot(slot))
            row.add_suffix(del_btn)

            row._idx = idx
            self.lst_macros.append(row)
            if idx == self.sel:
                selected_row = row

        self._block = True
        self.lst_macros.select_row(selected_row)
        self._block = False

    def _macro_selected(self, _lst, row):
        if self._block or row is None:
            return
        if self.rec:
            self.stop_rec()
        self.sel = row._idx
        self._sync_editor()

    def _sync_editor(self):
        if self.sel is None:
            self.studio_stack.set_visible_child_name("welcome")
            return
        self.studio_stack.set_visible_child_name("editor")
        m = self.macros[self.sel]
        self._block = True
        self.name_entry.set_text(m.name)
        self._block = False
        self._update_meta()
        self._fill_events(m)

    def _update_meta(self):
        if self.sel is None:
            return
        m = self.macros[self.sel]
        n = len(m.events)
        total_ms = sum(e.delay for e in m.events)
        self.cap_lbl.set_text(tr("macro.slot_cap_dur", slot=self.sel + 1, n=n, ms=total_ms))
        self.cap_bar.set_fraction(min(1.0, n / 70.0))
        dirty = self._is_slot_unsaved(self.sel)
        self.unsaved_pill.set_visible(dirty)
        self.revert_btn.set_visible(dirty)
        self.clear_btn.set_sensitive(n > 0)

    def _fill_events(self, m):
        while (r := self.lst_events.get_first_child()):
            self.lst_events.remove(r)
        if not m.events:
            self.tl_stack.set_visible_child_name("empty")
            self._update_meta()
            return
        self.tl_stack.set_visible_child_name("list")

        for i, ev in enumerate(m.events):
            kind, name = keys.event_parts(ev)
            row = Gtk.ListBoxRow()
            row.set_activatable(False)
            line = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            line.add_css_class("step-row")

            idx_lbl = Gtk.Label(label=f"{i + 1:02d}")
            idx_lbl.add_css_class("step-idx")
            line.append(idx_lbl)

            badge_text = {
                "key_down": tr("macro.ev.press"),
                "key_up": tr("macro.ev.release"),
                "mouse_down": tr("macro.ev.press"),
                "mouse_up": tr("macro.ev.release"),
                "delay": tr("macro.ev.delay"),
            }[kind]
            badge_css = {
                "key_down": "ev-down",
                "key_up": "ev-up",
                "mouse_down": "ev-mouse",
                "mouse_up": "ev-up",
                "delay": "ev-delay",
            }[kind]
            badge = Gtk.Label(label=badge_text)
            badge.add_css_class("ev-badge")
            badge.add_css_class(badge_css)
            line.append(badge)

            if kind != "delay":
                cap = Gtk.Label(label=name)
                cap.add_css_class("keycap")
                line.append(cap)

            spacer = Gtk.Box()
            spacer.set_hexpand(True)
            line.append(spacer)

            lo = 10 if ev.type == keys.EV_DELAY else 0
            sp = Gtk.SpinButton.new_with_range(lo, 65535, 10)
            sp.set_value(max(lo, ev.delay))
            sp.set_numeric(True)
            sp.set_width_chars(5)
            sp.set_tooltip_text(tr("macro.ev.delay_tip"))
            sp.connect("value-changed", self._on_step_delay, i)
            ms = Gtk.Label(label="ms")
            ms.add_css_class("dim")
            line.append(sp)
            line.append(ms)

            dup_b = Gtk.Button.new_from_icon_name("edit-copy-symbolic")
            dup_b.add_css_class("flat")
            dup_b.set_sensitive(len(m.events) < 70)
            dup_b.set_tooltip_text(tr("macro.ev.duplicate"))
            dup_b.connect("clicked", lambda *_, pos=i: self._duplicate_event(pos))

            up_b = Gtk.Button.new_from_icon_name("go-up-symbolic")
            up_b.add_css_class("flat")
            up_b.set_sensitive(i > 0)
            up_b.set_tooltip_text(tr("macro.ev.move_up"))
            up_b.connect("clicked", lambda *_, pos=i: self._move(pos, -1))

            dn_b = Gtk.Button.new_from_icon_name("go-down-symbolic")
            dn_b.add_css_class("flat")
            dn_b.set_sensitive(i < len(m.events) - 1)
            dn_b.set_tooltip_text(tr("macro.ev.move_down"))
            dn_b.connect("clicked", lambda *_, pos=i: self._move(pos, 1))

            rm_b = Gtk.Button.new_from_icon_name("window-close-symbolic")
            rm_b.add_css_class("flat")
            rm_b.set_tooltip_text(tr("macro.ev.remove"))
            rm_b.connect("clicked", lambda *_, pos=i: self._delete_event(pos))

            line.append(dup_b)
            line.append(up_b)
            line.append(dn_b)
            line.append(rm_b)

            row.set_child(line)
            self.lst_events.append(row)
        self._update_meta()

    # ------------------------------------------------------------------ acoes
    def _set_timing_mode(self, fixed):
        self._fixed_delay = fixed
        self.delay_spin.set_sensitive(fixed)

    def _on_step_delay(self, spin, idx):
        if self.sel is None:
            return
        ev = self.macros[self.sel].events
        if 0 <= idx < len(ev):
            ev[idx].delay = int(spin.get_value())
            self._update_meta()

    def _new(self):
        self.stop_rec()
        for i, m in enumerate(self.macros):
            if not m.events and i != self.draft_slot:
                self.macros[i] = Macro(tr("macro.default_name", n=i + 1), [])
                self.draft_slot = i
                self.sel = i
                self._fill_macros()
                self._sync_editor()
                return
        self.ctx.toast(tr("macro.toast.full"))

    def _rename(self, text):
        if self._block or self.sel is None:
            return
        self.macros[self.sel].name = text.strip()[:29]
        self._fill_macros()
        self._update_meta()

    def _delete_slot(self, slot):
        if self.rec and self.sel == slot:
            self.stop_rec()
        self.macros[slot] = Macro()
        if self.draft_slot == slot:
            self.draft_slot = None
        if self.f is not None:
            self.f.set_macro(slot, Macro())
            self.changed()
            self.ctx.win.pages[0].reload()
        vis = self._visible_slots()
        if self.sel == slot:
            self.sel = vis[0] if vis else None
        self._fill_macros()
        self._sync_editor()
        self.ctx.toast(tr("bt.staged.queued" if self.ctx.backend.conn_mode == "bluetooth" else "macro.toast.deleted"))

    def _delete_event(self, pos):
        if self.sel is None:
            return
        ev = self.macros[self.sel].events
        if 0 <= pos < len(ev):
            del ev[pos]
            self._fill_events(self.macros[self.sel])
            self._fill_macros()

    def _move(self, pos, d):
        if self.sel is None:
            return
        ev = self.macros[self.sel].events
        j = pos + d
        if 0 <= pos < len(ev) and 0 <= j < len(ev):
            ev[pos], ev[j] = ev[j], ev[pos]
            self._fill_events(self.macros[self.sel])
            self._fill_macros()

    def _clear_events(self):
        if self.sel is None:
            return
        self.macros[self.sel].events = []
        self._fill_events(self.macros[self.sel])
        self._fill_macros()

    def _insert_delay(self):
        if self.sel is None:
            return
        m = self.macros[self.sel]
        if len(m.events) >= 70:
            self.ctx.toast(tr("macro.toast.max"))
            return
        m.events.append(MacroEvent(2, keys.EV_DELAY, 0, 100))
        self._fill_events(m)
        self._fill_macros()

    def _insert_click(self, mask):
        if self.sel is None:
            return
        m = self.macros[self.sel]
        if len(m.events) > 68:
            self.ctx.toast(tr("macro.toast.max"))
            return
        m.events.append(MacroEvent(0, keys.EV_MOUSE, mask, 20))
        m.events.append(MacroEvent(1, keys.EV_MOUSE, mask, 20))
        self._fill_events(m)
        self._fill_macros()

    def _insert_key(self, typ, val):
        if self.sel is None:
            return
        m = self.macros[self.sel]
        if len(m.events) > 68:
            self.ctx.toast(tr("macro.toast.max"))
            return
        m.events.append(MacroEvent(0, typ, val, 20))
        m.events.append(MacroEvent(1, typ, val, 20))
        self._fill_events(m)
        self._fill_macros()

    def _duplicate_event(self, pos):
        if self.sel is None:
            return
        m = self.macros[self.sel]
        if len(m.events) >= 70:
            self.ctx.toast(tr("macro.toast.max"))
            return
        if 0 <= pos < len(m.events):
            ev = m.events[pos]
            m.events.insert(pos + 1, MacroEvent(ev.state, ev.type, ev.value, ev.delay))
            self._fill_events(m)
            self._fill_macros()

    def _revert(self):
        if self.sel is None or self.f is None:
            return
        self.stop_rec()
        slot = self.sel
        saved = self.f.macro(slot)
        self.macros[slot] = saved
        if not saved.events and self.draft_slot == slot:
            self.draft_slot = None
            vis = self._visible_slots()
            self.sel = vis[0] if vis else None
        self._fill_macros()
        self._sync_editor()
        self.ctx.toast(tr("macro.toast.reverted"))

    def _save(self):
        if self.sel is None:
            return
        self.stop_rec()
        m = self.macros[self.sel]
        m.name = self.name_entry.get_text().strip()[:29] or tr("macro.default_name", n=self.sel + 1)
        if len(m.events) < 2:
            self.ctx.toast(tr("macro.toast.min"))
            return
        if len(m.events) > 70:
            self.ctx.toast(tr("macro.toast.max"))
            return
        self.f.set_macro(self.sel, m)
        if self.draft_slot == self.sel:
            self.draft_slot = None
        self.changed()
        self.ctx.win.pages[0].reload()
        self._fill_macros()
        self._sync_editor()
        self.ctx.toast(tr("bt.staged.queued" if self.ctx.backend.conn_mode == "bluetooth" else "macro.toast.saved"))

    def _toggle_rec(self):
        if self.sel is None:
            return
        if self.rec:
            self.stop_rec()
            return
        root = self.get_root()
        if root is not None:
            root.set_focus(None)
        self.macros[self.sel].events = []
        self._fill_events(self.macros[self.sel])
        self._fill_macros()
        self.rec, self.last_t = True, None
        self.rec_rev.set_reveal_child(True)
        self.rec_ico.set_from_icon_name("media-playback-stop-symbolic")
        self.rec_lbl.set_text(tr("macro.rec.stop_short"))
        self.rec_btn.add_css_class("destructive-action")
        self.ctx.set_key_capture(self.on_key)

    def stop_rec(self):
        if not self.rec:
            return
        self.rec = False
        self.rec_rev.set_reveal_child(False)
        self.rec_ico.set_from_icon_name("media-record-symbolic")
        self.rec_lbl.set_text(tr("macro.rec.start_short"))
        self.rec_btn.remove_css_class("destructive-action")
        self.ctx.set_key_capture(None)

    def on_key(self, down, keyval, keycode=None):
        if self.sel is None:
            self.stop_rec()
            return
        m = self.macros[self.sel]
        if len(m.events) >= 69:
            self.stop_rec()
            return
        delay_ms = int(self.delay_spin.get_value()) if self._fixed_delay else 0
        now = GLib.get_monotonic_time() / 1000
        mapped = keys.gtk_key_to_hid(keyval, keycode)
        if mapped is None:
            return
        typ, val = mapped
        if m.events and self.last_t is not None:
            m.events[-1].delay = min(65535, max(1, int(now - self.last_t))) if delay_ms == 0 else delay_ms
        m.events.append(MacroEvent(0 if down else 1, typ, val, 0))
        self.last_t = now
        self._fill_events(m)
        self._fill_macros()


# ============================================================================
class LightPage(Page):
    max_width = 1140

    def __init__(self, ctx):
        super().__init__(ctx)
        self.color = (255, 0, 0)
        self._cols, left, right = two_columns()
        self.box.append(self._cols)

        g = group(tr("light.bar.title"), tr("light.bar.desc"))
        self.dd_mode = combo_row(tr("sensor.dpiled.effect"), [tr(m[0]) for m in LED_MODES], self._mode)
        self.sc_bright = scale_row(tr("sensor.dpiled.bright"), 0, 9, 1, lambda v: self._save_bar(), width=190)
        self.sc_speed = scale_row(tr("sensor.dpiled.speed"), 0, 9, 1, lambda v: self._save_bar(), width=190)
        for w in (self.dd_mode, self.sc_bright, self.sc_speed):
            g.add(w)
        left.append(g)

        g3 = group(tr("light.save.title"), tr("light.save.desc"))
        self.sw_move = switch_row(tr("light.save.move"), self._move, tr("light.save.move_sub"))
        g3.add(self.sw_move)
        left.append(g3)

        g2 = group(tr("light.color.title"), tr("light.color.desc"))
        r = Adw.ActionRow(title=tr("light.color.selected"))
        self.cbtn = W.ColorButton(on_change=self._cbtn, parent_fn=lambda: self.ctx.win)
        r.add_suffix(self.cbtn)
        g2.add(r)
        pr = Adw.PreferencesRow()
        pr.set_activatable(False)
        fb = Gtk.FlowBox()
        fb.set_selection_mode(Gtk.SelectionMode.NONE)
        fb.set_max_children_per_line(7)
        fb.set_min_children_per_line(7)
        fb.set_homogeneous(True)
        fb.set_margin_top(10)
        fb.set_margin_bottom(10)
        fb.set_margin_start(12)
        fb.set_margin_end(12)
        fb.set_column_spacing(6)
        fb.set_row_spacing(6)
        for rgb in PALETTE:
            b = Gtk.Button()
            b.add_css_class("flat")
            b.set_child(W.Swatch(30, 30, rgb))
            b.set_tooltip_text("#%02X%02X%02X" % rgb)
            b.connect("clicked", lambda _b, rgb=rgb: self._preset(rgb))
            fb.append(b)
        pr.set_child(fb)
        g2.add(pr)
        self.rgb = {}
        for name, label in (("R", tr("light.color.r")), ("G", tr("light.color.g")), ("B", tr("light.color.b"))):
            sr = scale_row(label, 0, 255, 1, lambda v, n=name: self._rgb(n, v), width=190)
            self.rgb[name] = sr
            g2.add(sr)
        right.append(g2)

    def _on_layout_mode(self, mode):
        self._apply_two_col(self._cols, mode)

    def refresh(self):
        bar = self.f.led_bar()
        set_combo(self.dd_mode, index_of(LED_MODES, bar["mode"] if bar["enable"] else 0))
        set_scale(self.sc_bright, min(9, bar["brightness"]))
        set_scale(self.sc_speed, min(9, bar["speed"]))
        set_switch(self.sw_move, self.f.get("move_off_led"))
        self.color = bar["color"]
        self._show_color()

    def _show_color(self):
        self.cbtn.set_rgb(self.color)
        for n, v in zip("RGB", self.color):
            set_scale(self.rgb[n], v)

    def _save_bar(self, mode=None):
        if self.loading or not self.f:
            return
        bar = self.f.led_bar()
        m = LED_MODES[self.dd_mode.get_selected()][1] if mode is None else mode
        self.f.set_led_bar(m if m else bar["mode"], self.color, int(self.sc_speed.scale.get_value()),
                           int(self.sc_bright.scale.get_value()), m != 0)
        self.changed()

    def _mode(self, i):
        self._save_bar(LED_MODES[i][1])

    def _move(self, v):
        self.f.set("move_off_led", v)
        self.changed()

    def _preset(self, rgb):
        self.color = rgb
        self.loading = True
        self._show_color()
        self.loading = False
        self._save_bar()

    def _rgb(self, n, v):
        if self.loading or not self.f:
            return
        c = list(self.color)
        c["RGB".index(n)] = v
        self.color = tuple(c)
        self.cbtn.set_rgb(self.color)
        self._save_bar()

    def _cbtn(self, rgb):
        if self.loading or not self.f:
            return
        self.color = tuple(rgb)
        self.loading = True
        self._show_color()
        self.loading = False
        self._save_bar()


# ============================================================================
class SettingPage(Page):
    max_width = 1200
    hardware_only = False

    def __init__(self, ctx):
        super().__init__(ctx)
        self._sleep_vals = list(POWER_TIMES)
        self._cols, left, right = two_columns()
        self._col_left, self._col_right = left, right
        left.set_spacing(18)
        right.set_spacing(18)
        self.box.append(self._cols)

        # ---- coluna esquerda: comportamento do hardware
        self.g_buttons = group(tr("set.buttons.title"))
        self.dd_deb = combo_row(tr("set.debounce"), [f"{v} ms" for v in range(21)], self._deb,
                                tr("set.debounce_sub"))
        self.g_buttons.add(self.dd_deb)
        left.append(self.g_buttons)

        self.g_power = group(tr("set.power.title"), tr("set.power.desc"))
        self.sw_awake = switch_row(tr("set.power.awake"), self._awake, tr("set.power.awake_sub"))
        self.dd_sleep = combo_row(tr("set.power.sleep"), [i18n.format_duration(v) for v in POWER_TIMES],
                                  self._sleep, tr("set.power.sleep_sub"))
        self.g_power.add(self.sw_awake)
        self.g_power.add(self.dd_sleep)
        left.append(self.g_power)

        self.g_wireless = group(tr("set.wireless.title"))
        self.sw_long = switch_row(tr("set.wireless.long_range"), self._long, tr("set.wireless.long_range_sub"))
        self.g_wireless.add(self.sw_long)
        left.append(self.g_wireless)

        # ---- coluna direita: dispositivo, sistema e backup
        self._local_dev = _load_local_device_info()
        self._privacy_masks = {"id": True, "serial": True, "certs": True}
        self._last_batt_render = None
        self.g_device = group(tr("set.device.title"))

        self.r_batt = Adw.ActionRow(title=tr("set.device.batt"))
        self._batt_adv_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        self._batt_adv_box.set_valign(Gtk.Align.CENTER)
        self._batt_adv_box.set_halign(Gtk.Align.END)
        self.lb_batt_pct = Gtk.Label(label="—", xalign=1.0)
        self.lb_batt_pct.add_css_class("batt-adv-pct")
        self.lb_batt_pct.add_css_class("numeric")
        self.lb_batt_volt = Gtk.Label(label="", xalign=1.0)
        self.lb_batt_volt.add_css_class("batt-adv-volt")
        self.lb_batt_volt.add_css_class("numeric")
        self.lb_batt_volt.set_visible(False)
        self._batt_adv_box.append(self.lb_batt_pct)
        self._batt_adv_box.append(self.lb_batt_volt)
        self.r_batt.add_suffix(self._batt_adv_box)

        self.r_conn = Adw.ActionRow(title=tr("set.device.conn"))

        self.r_details = Adw.ExpanderRow(
            title=tr("set.device.details_group"),
            subtitle=tr("set.device.details_group_sub"),
        )
        self.r_brand = Adw.ActionRow(title=tr("set.device.brand"), subtitle=BRAND_NAME)
        self.r_line = Adw.ActionRow(title=tr("set.device.line"), subtitle=PRODUCT_LINE)
        self.r_model = Adw.ActionRow(title=tr("set.device.model"), subtitle=MODEL_CODE)
        self.r_version = Adw.ActionRow(title=tr("set.device.version"), subtitle=HARDWARE_REV)
        self.r_fw = Adw.ActionRow(title=tr("set.device.fw"))

        self.r_id = Adw.ActionRow(title=tr("set.device.id"))
        self.btn_eye_id = W.PrivacyToggleButton(
            hidden=self._privacy_masks.get("id", True),
            on_toggle=lambda h: self._toggle_privacy("id", h),
        )
        self.r_id.add_suffix(self.btn_eye_id)

        self.r_serial = Adw.ActionRow(title=tr("set.device.serial"))
        self.btn_eye_serial = W.PrivacyToggleButton(
            hidden=self._privacy_masks.get("serial", True),
            on_toggle=lambda h: self._toggle_privacy("serial", h),
        )
        self.r_serial.add_suffix(self.btn_eye_serial)

        for r in (
            self.r_brand,
            self.r_line,
            self.r_model,
            self.r_version,
            self.r_fw,
            self.r_id,
            self.r_serial,
        ):
            self.r_details.add_row(r)

        self.r_specs = Adw.ExpanderRow(
            title=tr("set.device.specs_group"),
            subtitle=tr("set.device.specs_group_sub"),
        )
        for k_title, val in (
            ("set.device.modes", tr("set.device.modes_val")),
            ("set.device.buttons", "8"),
            ("set.device.charging", tr("set.device.charging_val")),
            ("set.device.specs", tr("set.device.specs_val")),
            ("set.device.shortcuts", tr("set.device.shortcuts_val")),
        ):
            self.r_specs.add_row(Adw.ActionRow(title=tr(k_title), subtitle=val))

        local_rating = str(self._local_dev.get("rating") or "").strip()
        if local_rating:
            self.r_specs.add_row(Adw.ActionRow(title=tr("set.device.rating"), subtitle=local_rating))

        cert_parts = []
        if self._local_dev.get("fcc_id"):
            cert_parts.append(f"FCC {str(self._local_dev['fcc_id']).strip()}")
        if self._local_dev.get("ic_id"):
            cert_parts.append(f"IC {str(self._local_dev['ic_id']).strip()}")
        if self._local_dev.get("anatel"):
            cert_parts.append(f"Anatel {str(self._local_dev['anatel']).strip()}")
        self._local_certs_val = "  ·  ".join(cert_parts) if cert_parts else None
        self.r_local_certs = None
        self.btn_eye_certs = None
        if self._local_certs_val:
            self.r_local_certs = Adw.ActionRow(title=tr("set.device.certifications"), subtitle=self._local_certs_val)
            self.btn_eye_certs = W.PrivacyToggleButton(
                hidden=self._privacy_masks.get("certs", True),
                on_toggle=lambda h: self._toggle_privacy("certs", h),
            )
            self.r_local_certs.add_suffix(self.btn_eye_certs)
            self.r_specs.add_row(self.r_local_certs)

        raw_origin = self._local_dev.get("origin")
        if isinstance(raw_origin, dict):
            local_origin = str(
                raw_origin.get(i18n.get_lang()) or raw_origin.get("en") or raw_origin.get("pt") or ""
            ).strip()
        else:
            local_origin = str(raw_origin or "").strip()
            if local_origin.casefold() in ("made in china", "fabricado na china", "中国制造"):
                local_origin = tr("set.device.origin_cn")
        if local_origin:
            self.r_specs.add_row(Adw.ActionRow(title=tr("set.device.origin"), subtitle=local_origin))

        for r in (
            self.r_batt,
            self.r_conn,
            self.r_details,
            self.r_specs,
        ):
            self.g_device.add(r)
        right.append(self.g_device)

        self.g_sys = group(tr("set.sys.title"))
        self.dd_lang = combo_row(tr("set.sys.lang"), [label for _, label in i18n.LANGUAGES],
                                 self._lang, tr("set.sys.lang_sub"))
        cur_lang_idx = next((i for i, (code, _) in enumerate(i18n.LANGUAGES) if code == i18n.get_lang()), 0)
        set_combo(self.dd_lang, cur_lang_idx)
        self.g_sys.add(self.dd_lang)
        self.sw_auto = None
        if platform_utils.autostart_supported():
            self.sw_auto = switch_row(tr("set.sys.autostart"), self._autostart, tr("set.sys.autostart_sub"))
            self.g_sys.add(self.sw_auto)
        self._mouse_info = platform_utils.detect_mouse_settings()
        self.r_sys_mouse = None
        if self._mouse_info is not None:
            self.r_sys_mouse = action_button(
                tr(self._mouse_info["label_key"]),
                tr("common.open"),
                self._open_system_mouse_settings,
                tr(self._mouse_info["sub_key"]),
            )
            self.r_sys_mouse.set_use_markup(False)
            self.g_sys.add(self.r_sys_mouse)
        right.append(self.g_sys)

        self.g_cfg = group(tr("set.cfg.title"))
        self.r_export = action_button(tr("set.cfg.export"), tr("common.export"), self._export, tr("set.cfg.export_sub"))
        self.r_import = action_button(tr("set.cfg.import"), tr("common.import"), self._import, tr("set.cfg.import_sub"))
        self.r_reset = action_button(tr("set.cfg.reset"), tr("common.restore"), ctx.confirm_reset,
                                     tr("set.cfg.reset_sub"), css="destructive-action")
        self.g_cfg.add(self.r_export)
        self.g_cfg.add(self.r_import)
        self.g_cfg.add(self.r_reset)
        left.append(self.g_cfg)
        self.sw_auto_state()
        self._refresh_sys_mouse_hint()

    def _on_layout_mode(self, mode):
        self._apply_two_col(self._cols, mode)
        if mode == "wide":
            self._cols.set_spacing(28)
        grp_sp = 16 if mode == "compact" else 18
        self._col_left.set_spacing(grp_sp)
        self._col_right.set_spacing(grp_sp)

    def set_hardware_editable(self, editable: bool, has_flash: bool):
        b = self.ctx.backend
        mode = b.conn_mode or ("usb" if b.pid == 0xF55E else "dongle" if b.pid == 0xF5D5 else None)
        self.g_buttons.set_sensitive(editable and has_flash)
        self.g_power.set_sensitive(editable and has_flash)
        self.g_wireless.set_sensitive(editable and has_flash and mode == "dongle" and b.long_range is not None)
        self.r_export.set_sensitive(has_flash)
        self.r_import.set_sensitive(editable and has_flash)
        self.r_reset.set_sensitive(editable and has_flash)
        self.g_device.set_sensitive(True)
        self.g_sys.set_sensitive(True)

    def refresh(self):
        if self.f is not None:
            set_combo(self.dd_deb, min(20, self.f.get("key_debounce")))
            v = self.f.get("led_off_time")
            items = [i18n.format_duration(x) for x in POWER_TIMES]
            if v not in POWER_TIMES:            # valor fora da lista: insere na posição ordenada
                secs = v * 10
                label = (tr("set.power.custom_ms", m=secs // 60, s=secs % 60)
                         if secs % 60 else tr("set.power.custom_m", m=secs // 60))
                pos = next((i for i, x in enumerate(POWER_TIMES) if x > v), len(POWER_TIMES))
                items.insert(pos, label)
                self._sleep_vals = list(POWER_TIMES)
                self._sleep_vals.insert(pos, v)
                idx = pos
            else:
                idx = POWER_TIMES.index(v)
                self._sleep_vals = list(POWER_TIMES)
            set_combo(self.dd_sleep, idx, items)
            set_switch(self.sw_awake, v >= 240)
            self.dd_sleep.set_sensitive(v < 240)
        self.refresh_info()

    def refresh_info(self):
        b = self.ctx.backend
        mode = b.conn_mode or (
            "usb" if b.pid == 0xF55E
            else "dongle" if b.pid == 0xF5D5
            else "bluetooth" if b.pid == BT_PID
            else None
        )
        conn_keys = {
            "usb": "set.device.conn_usb_detail",
            "dongle": "set.device.conn_dongle_detail",
            "bluetooth": "set.device.conn_bt_queue_detail" if b.flash is not None else "set.device.conn_bt_detail",
        }
        has_conn = mode in conn_keys
        self.r_conn.set_visible(has_conn)
        bus_tag = "Bluetooth" if mode == "bluetooth" else "USB"
        if has_conn:
            conn_parts = [tr(conn_keys[mode])]
            if b.vid is not None and b.pid is not None:
                conn_parts.append(f"{bus_tag} {b.vid:04X}:{b.pid:04X}")
            elif b.pid is not None:
                conn_parts.append(f"PID {b.pid:04X}")
            if b.flash is not None:
                hz = FLASH_REPORT_RATES.get(b.flash.get("report_rate"))
                if hz:
                    conn_parts.append(f"{hz} Hz")
            if mode in ("bluetooth", "usb") and getattr(b, "dongle_present", False):
                conn_parts.append(tr("set.device.dongle_standby_detail"))
            self.r_conn.set_subtitle("  ·  ".join(conn_parts))

        has_fw = bool(b.version)
        self.r_fw.set_visible(has_fw)
        if has_fw:
            self.r_fw.set_subtitle(f"{b.version[0]}.{b.version[1]:02d}")

        id_parts = []
        if b.vid is not None and b.pid is not None:
            id_parts.append(f"{bus_tag} {b.vid:04X}:{b.pid:04X}")
        elif b.pid is not None:
            id_parts.append(f"PID {b.pid:04X}")
        if mode == "bluetooth" and getattr(b, "bt_address", None):
            id_parts.append(b.bt_address)
        if b.cidmid:
            id_parts.append(f"CID {b.cidmid[0]}  MID {b.cidmid[1]}  {tr('set.device.type')} {b.cidmid[2]}")
        self.r_id.set_visible(bool(id_parts))
        if id_parts:
            raw_id = "  ·  ".join(id_parts)
            self.r_id.set_subtitle(_mask_bullets(raw_id) if self._privacy_masks.get("id", True) else raw_id)

        serial_val = getattr(b, "serial", None) or (str(self._local_dev.get("serial") or "").strip() or None)
        self.r_serial.set_visible(bool(serial_val))
        if serial_val:
            self.r_serial.set_subtitle(
                _mask_bullets(serial_val) if self._privacy_masks.get("serial", True) else serial_val
            )

        if self.r_local_certs is not None and self._local_certs_val:
            self.r_local_certs.set_subtitle(
                _mask_bullets(self._local_certs_val)
                if self._privacy_masks.get("certs", True)
                else self._local_certs_val
            )

        has_dev = bool(has_conn or has_fw or id_parts or serial_val)
        for row in (self.r_details, self.r_specs):
            row.set_visible(has_dev)

        self.refresh_battery()

        wireless = mode == "dongle"
        self.sw_long.set_sensitive(wireless and b.long_range is not None)
        if b.long_range is not None:
            set_switch(self.sw_long, b.long_range)
        self._refresh_sys_mouse_hint()

    def _active_sys_mouse_device(self) -> str | None:
        b = self.ctx.backend
        mode = b.conn_mode or (
            "usb" if b.pid == 0xF55E
            else "dongle" if b.pid == 0xF5D5
            else "bluetooth" if b.pid == BT_PID
            else None
        )
        return platform_utils.detect_linux_mouse_input_name(b.vid, b.pid, mode)

    def _refresh_sys_mouse_hint(self):
        if self.r_sys_mouse is None or self._mouse_info is None:
            return
        if self._mouse_info.get("per_device_picker"):
            dev_name = self._active_sys_mouse_device()
            if dev_name:
                self.r_sys_mouse.set_subtitle(
                    tr("set.sys.mouse_sub_select", de=self._mouse_info["de_name"], device=dev_name)
                )
            else:
                self.r_sys_mouse.set_subtitle(tr("set.sys.mouse_sub"))
        else:
            self.r_sys_mouse.set_subtitle(
                tr("set.sys.mouse_sub_global", de=self._mouse_info["de_name"])
            )

    def _open_system_mouse_settings(self):
        if self._mouse_info is None:
            return
        if self._mouse_info["open"]():
            if self._mouse_info.get("per_device_picker"):
                dev_name = self._active_sys_mouse_device()
                if dev_name:
                    self.ctx.toast(
                        tr("set.sys.mouse_toast_select", de=self._mouse_info["de_name"], device=dev_name)
                    )
                    return
            self.ctx.toast(tr("set.sys.mouse_toast_global", de=self._mouse_info["de_name"]))

    def refresh_battery(self):
        b = self.ctx.backend
        has_batt = b.battery is not None
        if not has_batt:
            if self._last_batt_render != (False,):
                self._last_batt_render = (False,)
                self.r_batt.set_visible(False)
            return

        pct, chg, mv = b.battery
        mode = b.conn_mode or (
            "usb" if b.pid == 0xF55E
            else "dongle" if b.pid == 0xF5D5
            else "bluetooth" if b.pid == BT_PID
            else None
        )
        has_mv = 2800 <= mv <= 4500
        exact_pct = getattr(b, "battery_exact", None)
        if exact_pct is None:
            exact_pct = mv_to_percent(mv) if has_mv else float(pct)
        exact_pct = max(0.0, min(100.0, float(exact_pct)))

        if b.state == "asleep":
            sub_parts = [tr("batt.state.asleep")]
        else:
            if chg:
                status_key = "batt.state.full" if pct >= 100 else "batt.state.charging"
            else:
                status_key = "batt.state.discharging"
            sub_parts = [tr(status_key)]

        if has_mv:
            sub_parts.append(tr("batt.source.voltage"))
            volt_vis = True
            volt_text = i18n.format_voltage(mv)
        else:
            if mode == "bluetooth":
                sub_parts.append(tr("batt.source.ble"))
            volt_vis = False
            volt_text = ""

        sub_text = "  ·  ".join(sub_parts)
        pct_text = i18n.format_percent(exact_pct, 2) if has_mv else f"{pct}%"
        css_level = "batt-crit" if exact_pct <= 10.0 else ("batt-low" if exact_pct <= 20.0 else "")
        render_key = (True, sub_text, pct_text, volt_vis, volt_text, css_level)
        if render_key == self._last_batt_render:
            return
        self._last_batt_render = render_key

        self.r_batt.set_visible(True)
        self.r_batt.set_subtitle(sub_text)
        self.lb_batt_volt.set_visible(volt_vis)
        if volt_vis:
            self.lb_batt_volt.set_text(volt_text)
        self.lb_batt_pct.set_text(pct_text)
        for c in ("batt-ok", "batt-warn", "batt-bad", "batt-low", "batt-crit"):
            self.lb_batt_pct.remove_css_class(c)
        if css_level:
            self.lb_batt_pct.add_css_class(css_level)

    def sw_auto_state(self):
        if self.sw_auto is not None:
            set_switch(self.sw_auto, platform_utils.autostart_enabled())

    def _toggle_privacy(self, key: str, hidden: bool):
        self._privacy_masks[key] = bool(hidden)
        self.refresh_info()

    def _lang(self, i):
        if self.loading or i >= len(i18n.LANGUAGES):
            return
        code = i18n.LANGUAGES[i][0]
        GLib.idle_add(lambda: (self.ctx.set_language(code), False)[1])

    def _deb(self, i):
        if self.loading:
            return
        self.f.set("key_debounce", i)
        self.changed()

    def _sleep(self, i):
        if self.loading or i >= len(self._sleep_vals):
            return
        val = self._sleep_vals[i]
        self.f.set("led_off_time", val)
        set_switch(self.sw_awake, val >= 240)
        self.dd_sleep.set_sensitive(val < 240)
        self.changed()

    def _awake(self, v):
        if self.loading:
            return
        cur = self.f.get("led_off_time")
        if v:
            if cur < 240:
                self.ctx.win.settings["sleep_prev"] = cur
                self.ctx.win.save_prefs()
            target = 240
        else:
            target = self.ctx.win.settings.get("sleep_prev", 18)
        self.f.set("led_off_time", target)
        self.changed()
        GLib.idle_add(lambda: (self.reload(), False)[1])

    def _long(self, v):
        self.ctx.backend.set_long_range(v)
        self.ctx.toast(tr("set.wireless.toast_on" if v else "set.wireless.toast_off"))

    def _autostart(self, v):
        ok, err = platform_utils.set_autostart(v)
        if not ok and err:
            self.ctx.toast(tr(err) if err.startswith("set.") else tr("err.generic", e=err))
            self.sw_auto_state()

    def _export(self):
        self.ctx.save_file(
            tr("set.cfg.export"),
            profile.default_export_filename(),
            self._write_export,
            filters=[(tr("set.cfg.import_filter"), ["*.invader.json", "*.json"])],
        )

    def _write_export(self, path):
        if not path.lower().endswith(".json"):
            path = f"{path}.invader.json"
        b = self.ctx.backend
        text = profile.export_profile(bytes(self.f.raw), vid=b.vid, pid=b.pid, firmware=b.version)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        self.ctx.toast(tr("set.cfg.export_toast", name=os.path.basename(path)))

    def _import(self):
        self.ctx.open_file(
            tr("set.cfg.import"),
            self._read_import,
            filters=[
                (tr("set.cfg.import_filter"), ["*.invader.json", "*.json", "*.bin"]),
                (tr("set.cfg.filter_all"), ["*"]),
            ],
        )

    def _read_import(self, path):
        try:
            loaded = profile.load_profile(path)
        except profile.ProfileError as e:
            self.ctx.toast(tr(e.code))
            return

        sm = loaded.summary
        vals = " / ".join(str(v) for v in sm["dpi_values"])
        lines = [
            tr("set.cfg.summary_file", name=loaded.filename),
            tr("set.cfg.summary_dpi", n=sm["active_dpi_stages"], vals=vals, cur=sm["current_dpi_stage"]),
            tr("set.cfg.summary_rate", hz=sm["polling_rate_hz"], deb=sm["debounce_ms"]),
            tr("set.cfg.summary_macros", count=sm["macros_count"]),
        ]
        if loaded.exported_at:
            lines.append(tr("set.cfg.summary_exported", dt=loaded.exported_at))
        if loaded.firmware:
            lines.append(tr("set.cfg.summary_fw", fw=loaded.firmware))
        lines.append("")
        lines.append(tr("set.cfg.summary_warn"))

        dlg = Adw.AlertDialog.new(tr("set.cfg.import_confirm_title"), "\n".join(lines))
        dlg.add_response("cancel", tr("common.cancel"))
        dlg.add_response("import", tr("set.cfg.import_confirm_btn"))
        dlg.set_response_appearance("import", Adw.ResponseAppearance.SUGGESTED)
        dlg.set_default_response("cancel")
        dlg.set_close_response("cancel")

        def done(d, res):
            if d.choose_finish(res) == "import" and self.f is not None:
                self.f.raw[:] = loaded.raw
                self.ctx.refresh_all()
                self.changed()
                self.ctx.toast(tr("bt.staged.queued" if self.ctx.backend.conn_mode == "bluetooth" else "set.cfg.import_toast"))

        dlg.choose(self.ctx.win, None, done)

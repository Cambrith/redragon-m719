"""Telas do configurador: Botoes, Sensor, Macros, Luz e Ajustes."""
import os
import subprocess

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

from . import i18n, keys, widgets as W
from .flash import DPIStage, KeyFn, Macro, MacroEvent, N_MACROS, Shortcut
from .i18n import tr
from .widgets import (action_button, combo_row, group, scale_row, set_combo, set_scale, set_spin,
                      set_switch, spin_row, switch_row)

# ---- tabelas copiadas do app original (valores da flash) --------------------
REPORT_RATES = [(125, 8), (250, 4), (500, 2), (1000, 1)]   # o manual so lista ate 1000 Hz
LOD = [("lod.07", 3), ("lod.1", 1), ("lod.2", 2)]
MODES = [("sensor.mode.lp", 0), ("sensor.mode.hp", 1), ("sensor.mode.wired", 0x10)]
FULL_PERF = [("30 s", 3), ("1 min", 6), ("2 min", 12), ("5 min", 30), ("10 min", 60), ("15 min", 90)]
DPI_EFFECT = [("dpiled.off", 0), ("dpiled.steady", 1), ("dpiled.breathing", 2)]
POWER_TIMES = [("10 s", 1), ("30 s", 3), ("1 min", 6), ("3 min", 18), ("5 min", 30), ("10 min", 60),
               ("15 min", 90), ("20 min", 120), ("25 min", 150), ("30 min", 180), ("35 min", 210),
               ("40 min", 240)]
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

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.loading = False
        self.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.set_vexpand(True)
        clamp = Adw.Clamp(maximum_size=self.max_width, tightening_threshold=self.max_width - 120)
        self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        for side in ("top", "bottom"):
            getattr(self.box, f"set_margin_{side}")(24)
        for side in ("start", "end"):
            getattr(self.box, f"set_margin_{side}")(24)
        clamp.set_child(self.box)
        self.set_child(clamp)

    @property
    def f(self):
        return self.ctx.backend.flash

    def changed(self):
        if not self.loading:
            self.ctx.backend.request_save()

    def reload(self):
        self.loading = True
        try:
            self.refresh()
        finally:
            self.loading = False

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
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        self.box.append(row)

        # ---- esquerda: foto original do mouse + editor do botao selecionado
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        left.set_size_request(480, -1)
        left.set_hexpand(False)
        self.view = W.MousePhoto(self.phys, self._select)
        left.append(self.view)
        row.append(left)

        # ---- direita: lista dos 8 botoes + restaurar
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        right.set_hexpand(True)
        row.append(right)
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

        self.edit = group(tr("buttons.edit.title"))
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
        left.append(self.edit)

        tools = group()
        tools.add(action_button(tr("buttons.reset.title"), tr("common.restore"), self._reset_keys,
                                tr("buttons.reset.sub")))
        right.append(tools)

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
        n, idx, _, _, name = next(p for p in self.phys if p[1] == self.sel)
        self.view.set_selected(self.sel)
        self.edit.set_title(tr("buttons.edit.title_n", n=n))
        self.edit.set_description(name)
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
        self.ctx.toast(tr("buttons.reset.toast"))


# ============================================================================
class SensorPage(Page):
    max_width = 1200

    def __init__(self, ctx):
        super().__init__(ctx)
        self.sel = 0
        row, left, right = two_columns()
        self.box.append(row)

        # ---- coluna esquerda: DPI + Luz do DPI
        g = group(tr("sensor.dpi.title"), tr("sensor.dpi.desc"))
        self.dd_n = combo_row(tr("sensor.dpi.active_count"), [str(i) for i in range(1, 9)],
                              self._n_changed, tr("sensor.dpi.active_count_sub"))
        g.add(self.dd_n)
        chips = Gtk.Grid(column_spacing=8, row_spacing=8)
        chips.set_column_homogeneous(True)
        for s in ("top", "bottom", "start", "end"):
            getattr(chips, f"set_margin_{s}")(10)
        self.chips = []
        for i in range(8):
            c = W.StageChip()
            c.connect("toggled", lambda b, i=i: b.get_active() and self._select(i))
            if self.chips:
                c.set_group(self.chips[0])
            chips.attach(c, i % 4, i // 4, 1, 1)
            self.chips.append(c)
        crow = Adw.PreferencesRow()
        crow.set_activatable(False)
        crow.set_child(chips)
        g.add(crow)
        self.sc_dpi = scale_row(tr("sensor.dpi.selected"), 100, 16000, 100, self._dpi,
                                tr("sensor.dpi.range"), width=190)
        g.add(self.sc_dpi)
        self.color_row = Adw.ActionRow(title=tr("sensor.dpi.color"), subtitle=tr("sensor.dpi.color_sub"))
        self.color_btn = Gtk.ColorDialogButton(dialog=Gtk.ColorDialog())
        self.color_btn.set_valign(Gtk.Align.CENTER)
        self.color_btn.connect("notify::rgba", self._color)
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
        self.dd_full = combo_row(tr("sensor.full_dur"), [m[0] for m in FULL_PERF], self._full)
        for w in (self.dd_mode, self.dd_lod, self.sw_ripple, self.sw_fix, self.sw_sync, self.sw_full, self.dd_full):
            g3.add(w)
        right.append(g3)

    # ------------------------------------------------------------------ carga
    def refresh(self):
        f = self.f
        n = max(1, min(8, f.get("max_dpi")))
        cur = min(f.get("current_dpi"), 7)
        self.sel = min(self.sel, n - 1)
        set_combo(self.dd_n, n - 1)
        for i, c in enumerate(self.chips):
            st = f.dpi_stage(i)
            c.set_visible(i < n)
            c.set_data(st.dpi, st.color, i == cur)
            if i == self.sel and not c.get_active():
                c.set_active(True)
        st = f.dpi_stage(self.sel)
        set_scale(self.sc_dpi, max(100, min(16000, st.dpi)))
        self.color_btn.handler_block_by_func(self._color)
        self.color_btn.set_rgba(self._rgba(st.color))
        self.color_btn.handler_unblock_by_func(self._color)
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
        set_combo(self.dd_full, index_of(FULL_PERF, f.get("sensor_sleep_time"), 1))
        self.dd_full.set_sensitive(f.get("sensor_custom_sleep"))
        led = f.dpi_led()
        set_combo(self.dd_eff, index_of(DPI_EFFECT, led["mode"] if led["enable"] else 0))
        set_scale(self.sc_speed, max(1, min(5, led["speed"])))
        set_scale(self.sc_bright, bright_index(led["brightness"]))

    @staticmethod
    def _rgba(c):
        r = Gdk.RGBA()
        r.red, r.green, r.blue, r.alpha = c[0] / 255, c[1] / 255, c[2] / 255, 1
        return r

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

    def _color(self, btn, _):
        if self.loading or not self.f:
            return
        c = btn.get_rgba()
        st = self.f.dpi_stage(self.sel)
        st.color = (round(c.red * 255), round(c.green * 255), round(c.blue * 255))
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
        self.f.set("sensor_sleep_time", FULL_PERF[i][1])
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
        self.sel = 0
        self.rec = False
        self.last_t = None
        self.macros = [Macro() for _ in range(N_MACROS)]
        cols = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=22)
        self.box.append(cols)

        def column(title, width):
            c = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            c.set_size_request(width, -1)
            lb = Gtk.Label(label=title)
            lb.add_css_class("heading")
            lb.set_xalign(0)
            c.append(lb)
            return c

        c1 = column(tr("macro.col.macros"), 300)
        self.lst_macros = Gtk.ListBox()
        self.lst_macros.add_css_class("boxed-list")
        self.lst_macros.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.lst_macros.connect("row-selected", self._macro_selected)
        sw = Gtk.ScrolledWindow()
        sw.set_child(self.lst_macros)
        sw.set_min_content_height(430)
        sw.set_vexpand(True)
        c1.append(sw)
        bar = Gtk.Box(spacing=8)
        b = Gtk.Button(label=tr("macro.btn.new"))
        b.add_css_class("suggested-action")
        b.connect("clicked", lambda *_: self._new())
        d = Gtk.Button(label=tr("common.delete"))
        d.connect("clicked", lambda *_: self._delete_macro())
        bar.append(b)
        bar.append(d)
        c1.append(bar)
        cols.append(c1)

        c2 = column(tr("macro.col.actions"), 320)
        self.lst_events = Gtk.ListBox()
        self.lst_events.add_css_class("boxed-list")
        self.lst_events.set_selection_mode(Gtk.SelectionMode.SINGLE)
        sw2 = Gtk.ScrolledWindow()
        sw2.set_child(self.lst_events)
        sw2.set_min_content_height(430)
        sw2.set_vexpand(True)
        c2.append(sw2)
        bar2 = Gtk.Box(spacing=8)
        for text, fn in (("↑", lambda: self._move(-1)), ("↓", lambda: self._move(1)),
                         (tr("macro.btn.del_action"), self._delete_event)):
            bb = Gtk.Button(label=text)
            bb.connect("clicked", lambda *_, fn=fn: fn())
            bar2.append(bb)
        c2.append(bar2)
        cols.append(c2)

        c3 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        c3.set_hexpand(True)
        g = group(tr("macro.group.rec"))
        self.rec_row = action_button(tr("macro.rec.title"), tr("macro.rec.start"), self._toggle_rec,
                                     tr("macro.rec.sub"), css="suggested-action")
        self.name = Adw.EntryRow(title=tr("macro.name"))
        self.name.connect("changed", lambda e: self._rename(e.get_text()))
        self.delay = spin_row(tr("macro.delay"), 0, 2000, 10, None, tr("macro.delay_sub"))
        self.delay.set_value(50)
        for w in (self.rec_row, self.name, self.delay):
            g.add(w)
        c3.append(g)
        g2 = group(tr("macro.group.insert"))
        self.dd_ins = combo_row(tr("macro.insert.action"), [
            tr("macro.ins.delay"), tr("fn.left"), tr("fn.right"),
            tr("fn.middle"), tr("fn.forward"), tr("fn.back"),
        ])
        g2.add(self.dd_ins)
        g2.add(action_button(tr("macro.insert.add"), tr("common.insert"), self._insert))
        c3.append(g2)
        sv = Gtk.Button(label=tr("macro.btn.save"))
        sv.add_css_class("suggested-action")
        sv.add_css_class("pill")
        sv.connect("clicked", lambda *_: self._save())
        c3.append(sv)
        cols.append(c3)

    def refresh(self):
        self.macros = [self.f.macro(i) for i in range(N_MACROS)]
        self._fill_macros()
        self._select_row(self.sel)

    def _fill_macros(self):
        while (r := self.lst_macros.get_first_child()):
            self.lst_macros.remove(r)
        for i, m in enumerate(self.macros):
            row = Adw.ActionRow(
                title=m.name or tr("macro.empty"),
                subtitle=tr("macro.actions_count", n=len(m.events)) if m.events else tr("macro.free_slot"),
            )
            num = Gtk.Label(label=str(i + 1))
            num.add_css_class("dim")
            num.set_width_chars(2)
            num.set_xalign(1)
            row.add_prefix(num)
            row._idx = i
            self.lst_macros.append(row)

    def _select_row(self, i):
        row = self.lst_macros.get_row_at_index(i)
        if row:
            self.lst_macros.select_row(row)

    def _macro_selected(self, lst, row):
        if row is None:
            return
        self.sel = row._idx
        self._block = True
        self.name.set_text(self.macros[self.sel].name)
        self._block = False
        self._fill_events(self.macros[self.sel])

    def _fill_events(self, m):
        while (r := self.lst_events.get_first_child()):
            self.lst_events.remove(r)
        for e in m.events:
            self.lst_events.append(Adw.ActionRow(title=keys.event_text(e)))

    def _new(self):
        for i, m in enumerate(self.macros):
            if not m.events:
                self.macros[i] = Macro(f"Macro {i + 1}", [])
                self._fill_macros()
                self._select_row(i)
                self.ctx.toast(tr("macro.toast.new"))
                return
        self.ctx.toast(tr("macro.toast.full"))

    def _rename(self, text):
        if not getattr(self, "_block", False):
            self.macros[self.sel].name = text.strip()[:29]

    def _delete_macro(self):
        self.macros[self.sel] = Macro()
        self.f.set_macro(self.sel, Macro())
        self.changed()
        self.reload()

    def _delete_event(self):
        row = self.lst_events.get_selected_row()
        if row:
            del self.macros[self.sel].events[row.get_index()]
            self._fill_events(self.macros[self.sel])

    def _move(self, d):
        row, ev = self.lst_events.get_selected_row(), self.macros[self.sel].events
        if not row:
            return
        i = row.get_index()
        j = i + d
        if 0 <= j < len(ev):
            ev[i], ev[j] = ev[j], ev[i]
            self._fill_events(self.macros[self.sel])
            self.lst_events.select_row(self.lst_events.get_row_at_index(j))

    def _insert(self):
        m, i = self.macros[self.sel], self.dd_ins.get_selected()
        if i == 0:
            m.events.append(MacroEvent(2, keys.EV_DELAY, 0, 100))
        else:
            val = [1, 2, 4, 16, 8][i - 1]
            m.events.append(MacroEvent(0, keys.EV_MOUSE, val, 20))
            m.events.append(MacroEvent(1, keys.EV_MOUSE, val, 20))
        self._fill_events(m)

    def _save(self):
        m = self.macros[self.sel]
        m.name = self.name.get_text().strip()[:29] or f"Macro {self.sel + 1}"
        if len(m.events) < 2:
            self.ctx.toast(tr("macro.toast.min"))
            return
        if len(m.events) > 70:
            self.ctx.toast(tr("macro.toast.max"))
            return
        self.f.set_macro(self.sel, m)
        self.changed()
        self.reload()
        self.ctx.toast(tr("macro.toast.saved"))

    def _toggle_rec(self):
        if self.rec:
            self.stop_rec()
            return
        self.macros[self.sel].events = []
        self._fill_events(self.macros[self.sel])
        self.rec, self.last_t = True, None
        self.rec_row.button.set_label(tr("macro.rec.stop"))
        self.rec_row.button.remove_css_class("suggested-action")
        self.rec_row.button.add_css_class("destructive-action")
        self.ctx.set_key_capture(self.on_key)

    def stop_rec(self):
        self.rec = False
        self.rec_row.button.set_label(tr("macro.rec.start"))
        self.rec_row.button.remove_css_class("destructive-action")
        self.rec_row.button.add_css_class("suggested-action")
        self.ctx.set_key_capture(None)

    def on_key(self, down, evdev):
        m = self.macros[self.sel]
        if len(m.events) >= 69:
            self.stop_rec()
            return
        delay_ms = int(self.delay.get_value())
        now = GLib.get_monotonic_time() / 1000
        if evdev in keys.EVDEV_MOD:
            typ, val = keys.EV_MODIFIER, keys.EVDEV_MOD[evdev]
        elif evdev in keys.EVDEV_TO_HID:
            typ, val = keys.EV_KEY, keys.EVDEV_TO_HID[evdev]
        else:
            return
        if m.events and self.last_t is not None:
            m.events[-1].delay = min(65535, int(now - self.last_t)) if delay_ms == 0 else delay_ms
        m.events.append(MacroEvent(0 if down else 1, typ, val, 0))
        self.last_t = now
        self._fill_events(m)


# ============================================================================
class LightPage(Page):
    max_width = 1140

    def __init__(self, ctx):
        super().__init__(ctx)
        self.color = (255, 0, 0)
        row, left, right = two_columns()
        self.box.append(row)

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
        self.swatch = W.Swatch(44, 28)
        self.cbtn = Gtk.ColorDialogButton(dialog=Gtk.ColorDialog())
        self.cbtn.set_valign(Gtk.Align.CENTER)
        self.cbtn.connect("notify::rgba", self._cbtn)
        r.add_suffix(self.swatch)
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
            b.set_tooltip_text("%d, %d, %d" % rgb)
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

    def refresh(self):
        bar = self.f.led_bar()
        set_combo(self.dd_mode, index_of(LED_MODES, bar["mode"] if bar["enable"] else 0))
        set_scale(self.sc_bright, min(9, bar["brightness"]))
        set_scale(self.sc_speed, min(9, bar["speed"]))
        set_switch(self.sw_move, self.f.get("move_off_led"))
        self.color = bar["color"]
        self._show_color()

    def _show_color(self):
        self.swatch.set_rgb(self.color)
        self.cbtn.handler_block_by_func(self._cbtn)
        self.cbtn.set_rgba(SensorPage._rgba(self.color))
        self.cbtn.handler_unblock_by_func(self._cbtn)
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
        self.swatch.set_rgb(self.color)
        self._save_bar()

    def _cbtn(self, btn, _):
        if self.loading or not self.f:
            return
        c = btn.get_rgba()
        self.color = (round(c.red * 255), round(c.green * 255), round(c.blue * 255))
        self.loading = True
        self._show_color()
        self.loading = False
        self._save_bar()


# ============================================================================
AUTOSTART = os.path.expanduser("~/.config/autostart/br.local.RedragonM719.desktop")


class SettingPage(Page):
    max_width = 1160

    def __init__(self, ctx):
        super().__init__(ctx)
        row, left, right = two_columns()
        self.box.append(row)

        # ---- coluna esquerda: comportamento do hardware
        g = group(tr("set.buttons.title"))
        self.dd_deb = combo_row(tr("set.debounce"), [f"{v} ms" for v in range(21)], self._deb,
                                tr("set.debounce_sub"))
        g.add(self.dd_deb)
        left.append(g)

        ge = group(tr("set.power.title"), tr("set.power.desc"))
        self.sw_awake = switch_row(tr("set.power.awake"), self._awake, tr("set.power.awake_sub"))
        self.dd_sleep = combo_row(tr("set.power.sleep"), [m[0] for m in POWER_TIMES], self._sleep,
                                  tr("set.power.sleep_sub"))
        ge.add(self.sw_awake)
        ge.add(self.dd_sleep)
        left.append(ge)

        g2 = group(tr("set.wireless.title"))
        self.sw_long = switch_row(tr("set.wireless.long_range"), self._long, tr("set.wireless.long_range_sub"))
        g2.add(self.sw_long)
        left.append(g2)

        # ---- coluna direita: dispositivo, sistema e backup
        g3 = group(tr("set.device.title"))
        self.r_conn = Adw.ActionRow(title=tr("set.device.conn"))
        self.r_fw = Adw.ActionRow(title=tr("set.device.fw"))
        self.r_id = Adw.ActionRow(title=tr("set.device.id"))
        self.r_batt = Adw.ActionRow(title=tr("set.device.batt"))
        self.bar = Gtk.LevelBar.new_for_interval(0, 100)
        self.bar.set_min_value(0)
        self.bar.set_max_value(100)
        self.bar.set_size_request(140, 8)
        self.bar.set_valign(Gtk.Align.CENTER)
        self.r_batt.add_suffix(self.bar)
        for r in (self.r_conn, self.r_fw, self.r_id, self.r_batt):
            g3.add(r)
        right.append(g3)

        g4 = group(tr("set.sys.title"))
        self.dd_lang = combo_row(tr("set.sys.lang"), [label for _, label in i18n.LANGUAGES],
                                 self._lang, tr("set.sys.lang_sub"))
        cur_lang_idx = next((i for i, (code, _) in enumerate(i18n.LANGUAGES) if code == i18n.get_lang()), 0)
        set_combo(self.dd_lang, cur_lang_idx)
        g4.add(self.dd_lang)
        self.sw_auto = switch_row(tr("set.sys.autostart"), self._autostart, tr("set.sys.autostart_sub"))
        g4.add(self.sw_auto)
        g4.add(action_button(tr("set.sys.kde"), tr("common.open"), self._kde, tr("set.sys.kde_sub")))
        right.append(g4)

        g5 = group(tr("set.cfg.title"))
        g5.add(action_button(tr("set.cfg.export"), tr("common.export"), self._export, tr("set.cfg.export_sub")))
        g5.add(action_button(tr("set.cfg.import"), tr("common.import"), self._import, tr("set.cfg.import_sub")))
        g5.add(action_button(tr("set.cfg.reset"), tr("common.restore"), ctx.confirm_reset,
                             tr("set.cfg.reset_sub"), css="destructive-action"))
        right.append(g5)
        self.sw_auto_state()

    def refresh(self):
        set_combo(self.dd_deb, min(20, self.f.get("key_debounce")))
        v = self.f.get("led_off_time")
        items = [m[0] for m in POWER_TIMES]
        idx = index_of(POWER_TIMES, v, -1)
        if idx < 0:                       # valor fora da lista (ex.: 2 min 30 s): mostra o atual
            secs = v * 10
            label = (tr("set.power.custom_ms", m=secs // 60, s=secs % 60)
                     if secs % 60 else tr("set.power.custom_m", m=secs // 60))
            pos = next((i for i, m in enumerate(POWER_TIMES) if m[1] > v), len(POWER_TIMES))
            items.insert(pos, label)
            self._sleep_vals = [m[1] for m in POWER_TIMES]
            self._sleep_vals.insert(pos, v)
            idx = pos
        else:
            self._sleep_vals = [m[1] for m in POWER_TIMES]
        set_combo(self.dd_sleep, idx, items)
        set_switch(self.sw_awake, v >= 240)
        self.dd_sleep.set_sensitive(v < 240)
        self.refresh_info()

    def refresh_info(self):
        b = self.ctx.backend
        self.r_conn.set_subtitle(
            tr("set.device.usb") if b.pid == 0xF55E else tr("set.device.dongle") if b.pid else "—"
        )
        self.r_fw.set_subtitle(f"{b.version[0]}.{b.version[1]:02d}" if b.version else "—")
        self.r_id.set_subtitle(
            f"USB 3554:{b.pid:04X}"
            + (f"  ·  CID {b.cidmid[0]}  MID {b.cidmid[1]}  {tr('set.device.type')} {b.cidmid[2]}"
               if b.cidmid else "")
            if b.pid else "—"
        )
        if b.battery:
            pct, chg, mv = b.battery
            sub = f"{pct}%  ·  {mv / 1000:.2f} V" + (tr("batt.charging_suffix") if chg else "")
            self.r_batt.set_subtitle(sub)
            self.bar.set_value(pct)
            for c in ("batt-ok", "batt-warn", "batt-bad"):
                self.bar.remove_css_class(c)
            self.bar.add_css_class("batt-ok" if pct > 40 else "batt-warn" if pct > 15 else "batt-bad")
        wireless = b.pid == 0xF5D5
        self.sw_long.set_sensitive(wireless and b.long_range is not None)
        if b.long_range is not None:
            set_switch(self.sw_long, b.long_range)

    def sw_auto_state(self):
        set_switch(self.sw_auto, os.path.exists(AUTOSTART))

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
        self.f.set("led_off_time", self._sleep_vals[i])
        self.changed()
        self.reload()

    def _awake(self, v):
        if self.loading:
            return
        cur = self.f.get("led_off_time")
        if v:
            if cur < 240:
                self.ctx.win.settings["sleep_prev"] = cur
                self.ctx.win.save_prefs()
            self.f.set("led_off_time", 240)
        else:
            self.f.set("led_off_time", self.ctx.win.settings.get("sleep_prev", 18))
        self.changed()
        self.reload()

    def _long(self, v):
        self.ctx.backend.set_long_range(v)
        self.ctx.toast(tr("set.wireless.toast_on" if v else "set.wireless.toast_off"))

    def _autostart(self, v):
        try:
            if v:
                os.makedirs(os.path.dirname(AUTOSTART), exist_ok=True)
                src = os.path.expanduser("~/.local/share/applications/br.local.RedragonM719.desktop")
                if os.path.exists(src):
                    with open(src, encoding="utf-8") as fh:
                        txt = fh.read()
                    with open(AUTOSTART, "w", encoding="utf-8") as fh:
                        fh.write(txt.replace("StartupNotify=true", "StartupNotify=false"))
                else:
                    self.ctx.toast(tr("set.sys.autostart_missing"))
                    self.sw_auto_state()
            elif os.path.exists(AUTOSTART):
                os.remove(AUTOSTART)
        except OSError as e:
            self.ctx.toast(tr("err.generic", e=e))
            self.sw_auto_state()

    def _kde(self):
        for cmd in (["kcmshell6", "kcm_mouse"], ["systemsettings", "kcm_mouse"]):
            try:
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return
            except OSError:
                continue
        self.ctx.toast(tr("set.sys.kde_missing"))

    def _export(self):
        self.ctx.save_file(tr("set.cfg.export"), "invader-pro-config.bin", self._write_export)

    def _write_export(self, path):
        with open(path, "wb") as fh:
            fh.write(bytes(self.f.raw))
        self.ctx.toast(tr("set.cfg.export_toast"))

    def _import(self):
        self.ctx.open_file(tr("set.cfg.import"), self._read_import)

    def _read_import(self, path):
        data = open(path, "rb").read()
        if len(data) != len(self.f.raw):
            self.ctx.toast(tr("set.cfg.import_invalid"))
            return
        self.f.raw[:] = data
        self.ctx.refresh_all()
        self.changed()

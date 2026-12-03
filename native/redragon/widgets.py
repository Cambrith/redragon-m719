"""Tema e componentes visuais (libadwaita + GTK4)."""
import colorsys
import math
import os

import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

from .i18n import tr

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "res")
RED = "#ff0400"

QUICK_COLORS = [
    (255, 4, 0),      # Redragon Red
    (225, 29, 72),    # Crimson
    (255, 107, 0),    # Orange
    (245, 158, 11),   # Amber
    (250, 204, 21),   # Yellow
    (132, 204, 22),   # Lime
    (34, 197, 94),    # Green
    (16, 185, 129),   # Emerald
    (6, 182, 212),    # Cyan
    (14, 165, 233),   # Sky
    (59, 130, 246),   # Blue
    (99, 102, 241),   # Indigo
    (168, 85, 247),   # Purple
    (236, 72, 153),   # Magenta
    (251, 113, 133),  # Coral
    (255, 255, 255),  # White
]

CSS = f"""
@define-color accent_bg_color {RED};
@define-color accent_color #ff5a54;
@define-color accent_fg_color #ffffff;
@define-color window_bg_color #141417;
@define-color window_fg_color #f2f2f4;
@define-color view_bg_color #1b1b20;
@define-color card_bg_color #202026;
@define-color headerbar_bg_color #0d0d10;
@define-color headerbar_fg_color #f2f2f4;
@define-color popover_bg_color #26262d;
@define-color dialog_bg_color #1b1b20;

.rd-tabs button {{ padding: 6px 14px; min-height: 0; }}
.rd-tabs button:checked {{ background: alpha({RED}, .18); color: #ff6a64; }}
.rd-tabs label {{ font-weight: 600; }}
window.layout-compact .rd-tabs button {{ padding: 5px 10px; }}

.battery-indicator {{ padding: 0 8px; }}
.wait-dim {{ opacity: .5; }}
.wait-model {{ letter-spacing: 2px; font-size: 12px; font-weight: 700; color: #9a9aa4; }}
.hint {{ color: #9a9aa4; font-size: 12px; }}

.mouse-card {{ background: #1d1d23; border: 1px solid alpha(#ffffff, .07);
    border-radius: 16px; padding: 14px 16px; }}
.layout-tag {{ font-size: 10.5px; letter-spacing: 1.6px; font-weight: 700; color: #8e8e9a; }}
.mouse-footer {{ border-top: 1px solid alpha(#ffffff, .07); padding-top: 10px; margin-top: 4px; }}
.mouse-footer-num {{ border-radius: 999px; min-width: 24px; min-height: 24px; font-weight: 800;
    font-size: 12px; background: {RED}; color: #fff; }}
.mouse-footer-name {{ font-weight: 700; font-size: 13px; color: #f2f2f4; }}
.mouse-footer-action {{ background: alpha(#ffffff, .07); border: 1px solid alpha(#ffffff, .09);
    border-radius: 999px; padding: 3px 10px; font-size: 11.5px; font-weight: 600; color: #d6d6e0; }}

.keynum {{ border-radius: 999px; min-width: 28px; min-height: 28px; font-weight: 800;
    background: {RED}; color: #fff; }}
row.selected-key {{ background: alpha({RED}, .16); }}
row.selected-key .keynum {{ background: #fff; color: {RED}; }}

.stage {{ padding: 10px 6px; min-width: 78px; border-radius: 12px; }}
window.layout-wide .stage {{ padding: 12px 10px; min-width: 92px; }}
.stage:checked {{ background: alpha({RED}, .2); box-shadow: inset 0 0 0 2px {RED}; }}
.stage .dpi {{ font-weight: 800; font-size: 15px; }}
.stage .cur {{ font-size: 11px; color: #ff8a84; }}
.bigvalue {{ font-size: 22px; font-weight: 800; }}
.dim {{ color: #9a9aa4; }}
.battery-label {{ font-weight: 800; font-size: 14px; }}
.swatch {{ border-radius: 8px; border: 1px solid #3a3a42; }}

/* Custom color picker & trigger button */
.color-btn {{ background: alpha(#ffffff, .06); border: 1px solid alpha(#ffffff, .12);
    border-radius: 10px; padding: 5px 10px; min-height: 34px; }}
.color-btn:hover {{ background: alpha(#ffffff, .10); border-color: alpha(#ffffff, .22); }}
.color-btn-hex {{ font-family: monospace; font-size: 12.5px; font-weight: 600; color: #e2e2ea; }}
.color-field-label {{ font-size: 10.5px; font-weight: 700; letter-spacing: 0.9px; color: #8e8e9a; }}
.color-hex-entry {{ font-family: monospace; font-weight: 700; min-height: 34px; }}
.color-spin {{ min-height: 34px; }}
.color-swatch-preset {{ padding: 2px; border-radius: 8px; min-width: 0; min-height: 0;
    border: 1.5px solid transparent; background: transparent; }}
.color-swatch-preset:hover {{ border-color: alpha(#ffffff, .45); }}
.color-swatch-preset.active {{ border-color: #ffffff; background: alpha(#ffffff, .14); }}
.rgba-chip {{ background: alpha(#ffffff, .05); border: 1px solid alpha(#ffffff, .09);
    border-radius: 8px; padding: 4px 10px; min-height: 0; font-family: monospace;
    font-size: 12px; font-weight: 600; color: #c8c8d4; }}
.rgba-chip:hover {{ background: alpha(#ffffff, .10); color: #ffffff; }}

/* Macro studio */
.studio-card {{ background: #1d1d23; border: 1px solid alpha(#ffffff, .07);
    border-radius: 14px; padding: 14px; }}
.slot-pill {{ background: alpha(#ffffff, .08); border-radius: 999px; padding: 2px 9px;
    font-size: 11.5px; font-weight: 700; color: #c8c8d4; }}
.unsaved-pill {{ background: alpha(#ffc247, .16); color: #ffd479; border: 1px solid alpha(#ffc247, .35);
    border-radius: 999px; padding: 2px 8px; font-size: 11px; font-weight: 700; }}
.rec-banner {{ background: alpha({RED}, .16); border: 1px solid alpha({RED}, .45);
    border-radius: 10px; padding: 9px 14px; }}
.rec-banner label {{ color: #ffd2d0; font-weight: 600; font-size: 12.5px; }}
.rec-dot {{ color: #ff4c47; }}
.macro-name-entry {{ font-size: 16px; font-weight: 700; min-height: 38px; }}
progressbar.cap-bar trough {{ min-height: 5px; border-radius: 999px; background: alpha(#ffffff, .09); }}
progressbar.cap-bar progress {{ min-height: 5px; border-radius: 999px; background: {RED}; }}
.ev-badge {{ border-radius: 7px; padding: 3px 9px; font-size: 11.5px; font-weight: 700; min-width: 78px; }}
.ev-down {{ background: alpha(#3fd47c, .16); color: #67e69b; }}
.ev-up {{ background: alpha(#9a9aa4, .16); color: #b9b9c4; }}
.ev-mouse {{ background: alpha({RED}, .18); color: #ff807c; }}
.ev-delay {{ background: alpha(#ffc247, .16); color: #ffd16b; }}
.keycap {{ background: #292932; border: 1px solid alpha(#ffffff, .12); border-bottom-width: 2px;
    border-radius: 7px; padding: 3px 10px; font-weight: 700; font-size: 12.5px; color: #f2f2f6; }}
.step-idx {{ font-family: monospace; font-size: 11.5px; color: #7e7e8a; font-weight: 700; min-width: 24px; }}
.step-row {{ padding: 5px 8px; border-radius: 8px; }}
.step-row:hover {{ background: alpha(#ffffff, .035); }}
.quick-bar {{ background: alpha(#ffffff, .03); border-top: 1px solid alpha(#ffffff, .06);
    padding: 10px 12px; border-radius: 0 0 12px 12px; }}

levelbar.batt-ok block.filled {{ background: #3fd47c; }}
levelbar.batt-warn block.filled {{ background: #ffc247; }}
levelbar.batt-bad block.filled {{ background: #ff3b36; }}
levelbar block.empty {{ background: #34343c; }}
"""


def install_theme():
    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    p = Gtk.CssProvider()
    p.load_from_string(CSS)
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), p, Gtk.STYLE_PROVIDER_PRIORITY_USER)


def tex(rel):
    return Gdk.Texture.new_from_filename(os.path.join(RES, rel))


def picture(rel, w=None, h=None):
    """Imagem do res/. Com w/h, reduz de verdade (mantem a proporcao) para nao esticar o layout."""
    from gi.repository import GdkPixbuf
    pb = GdkPixbuf.Pixbuf.new_from_file(os.path.join(RES, rel))
    if w or h:
        k = min((w or 10**6) / pb.get_width(), (h or 10**6) / pb.get_height(), 1.0)
        if k < 1.0:
            pb = pb.scale_simple(max(1, int(pb.get_width() * k)), max(1, int(pb.get_height() * k)),
                                 GdkPixbuf.InterpType.BILINEAR)
    pic = Gtk.Picture.new_for_paintable(Gdk.Texture.new_for_pixbuf(pb))
    pic.set_can_shrink(False)
    pic.set_halign(Gtk.Align.CENTER)
    pic.set_valign(Gtk.Align.CENTER)
    return pic


def scaled_texture(rel, w, h):
    from gi.repository import GdkPixbuf
    pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(os.path.join(RES, rel), w, h, True)
    return Gdk.Texture.new_for_pixbuf(pb)


# ----------------------------------------------------------------- linhas Adw
def _blocked(handler):
    def cb(widget, *_):
        if getattr(widget, "_blk", False):
            return
        handler(widget)
    return cb


def combo_row(title, items, on_change=None, subtitle=None):
    r = Adw.ComboRow(title=title)
    if subtitle:
        r.set_subtitle(subtitle)
    items_list = list(items)
    r._items = items_list
    r.set_model(Gtk.StringList.new(items_list))
    r._blk = False
    if on_change:
        r.connect("notify::selected", _blocked(lambda w: on_change(w.get_selected())))
    return r


def set_combo(row, index, items=None):
    row._blk = True
    if items is not None:
        items_list = list(items)
        if items_list != getattr(row, "_items", None):
            row._items = items_list
            row.set_model(Gtk.StringList.new(items_list))
    row.set_selected(max(0, index))
    row._blk = False


def switch_row(title, on_change=None, subtitle=None):
    r = Adw.SwitchRow(title=title)
    if subtitle:
        r.set_subtitle(subtitle)
    r._blk = False
    if on_change:
        r.connect("notify::active", _blocked(lambda w: on_change(w.get_active())))
    return r


def set_switch(row, value):
    row._blk = True
    row.set_active(bool(value))
    row._blk = False


def spin_row(title, lo, hi, step=1, on_change=None, subtitle=None):
    r = Adw.SpinRow.new_with_range(lo, hi, step)
    r.set_title(title)
    if subtitle:
        r.set_subtitle(subtitle)
    r._blk = False
    if on_change:
        r.connect("notify::value", _blocked(lambda w: on_change(int(w.get_value()))))
    return r


def set_spin(row, value):
    row._blk = True
    row.set_value(value)
    row._blk = False


def scale_row(title, lo, hi, step=1, on_change=None, subtitle=None, width=260):
    """Linha com barra deslizante e o valor ao lado (alinhada pelo Adw)."""
    r = Adw.ActionRow(title=title)
    if subtitle:
        r.set_subtitle(subtitle)
    sc = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, lo, hi, step)
    sc.set_draw_value(False)
    sc.set_size_request(width, -1)
    sc.set_valign(Gtk.Align.CENTER)
    val = Gtk.Label(label=str(lo))
    val.set_width_chars(5)
    val.set_xalign(1)
    val.add_css_class("numeric")
    r.add_suffix(sc)
    r.add_suffix(val)
    r.scale, r.value_label, r._blk = sc, val, False

    def cb(s):
        v = int(round(s.get_value()))
        val.set_text(str(v))
        if not r._blk and on_change:
            on_change(v)
    sc.connect("value-changed", cb)
    return r


def set_scale(row, value):
    row._blk = True
    row.scale.set_value(value)
    row.value_label.set_text(str(int(value)))
    row._blk = False


def action_button(title, label_text, on_click, subtitle=None, css="flat"):
    r = Adw.ActionRow(title=title)
    if subtitle:
        r.set_subtitle(subtitle)
    b = Gtk.Button(label=label_text)
    b.set_valign(Gtk.Align.CENTER)
    if css:
        b.add_css_class(css)
    b.connect("clicked", lambda *_: on_click())
    r.add_suffix(b)
    r.button = b
    return r


def group(title=None, description=None):
    g = Adw.PreferencesGroup()
    if title:
        g.set_title(title)
    if description:
        g.set_description(description)
    return g


# ---------------------------------------------------------------- componentes
class Swatch(Gtk.DrawingArea):
    """Quadrado de cor."""

    def __init__(self, w=36, h=36, rgb=(255, 0, 0)):
        super().__init__()
        self.rgb = rgb
        self.set_content_width(w)
        self.set_content_height(h)
        self.add_css_class("swatch")
        self.set_valign(Gtk.Align.CENTER)
        self.set_draw_func(self._draw)

    def set_rgb(self, rgb):
        self.rgb = tuple(rgb)
        self.queue_draw()

    def _draw(self, area, cr, w, h):
        r, g, b = self.rgb
        cr.set_source_rgb(r / 255, g / 255, b / 255)
        cr.rectangle(0, 0, w, h)
        cr.fill()


def _rounded_rect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.arc(x + w - r, y + r, r, 1.5 * math.pi, 0)
    cr.arc(x + w - r, y + h - r, r, 0, 0.5 * math.pi)
    cr.arc(x + r, y + h - r, r, 0.5 * math.pi, math.pi)
    cr.close_path()


class ColorPickerDialog(Adw.Window):
    """Seletor de cores RGBA/HSV moderno com gradiente 2D, matiz, alfa, HEX, R/G/B/A e paleta."""

    SV_W, SV_H = 356, 180
    HUE_W, HUE_H = 356, 20
    ALPHA_W, ALPHA_H = 356, 18

    def __init__(self, parent, initial_rgb, on_apply):
        super().__init__(transient_for=parent, modal=True, resizable=False, default_width=416)
        self.on_apply = on_apply
        self._syncing = False
        self._copy_timer = 0
        r, g, b = [max(0, min(255, int(c))) for c in initial_rgb]
        self.h, self.s, self.v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        self.rgb = (r, g, b)
        self.alpha = 1.0

        tv = Adw.ToolbarView()
        hb = Adw.HeaderBar()
        hb.set_show_start_title_buttons(False)
        hb.set_show_end_title_buttons(False)
        hb.set_title_widget(Adw.WindowTitle.new(tr("color.title"), ""))
        btn_cancel = Gtk.Button(label=tr("common.cancel"))
        btn_cancel.connect("clicked", lambda *_: self.close())
        btn_apply = Gtk.Button(label=tr("common.apply"))
        btn_apply.add_css_class("suggested-action")
        btn_apply.connect("clicked", self._apply)
        hb.pack_start(btn_cancel)
        hb.pack_end(btn_apply)
        tv.add_top_bar(hb)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
        for side in ("top", "bottom", "start", "end"):
            getattr(body, f"set_margin_{side}")(18)

        # ---- 1. Mapa Saturação / Brilho (2D)
        self.sv_area = Gtk.DrawingArea()
        self.sv_area.set_content_width(self.SV_W)
        self.sv_area.set_content_height(self.SV_H)
        self.sv_area.set_draw_func(self._draw_sv)
        self.sv_area.set_cursor(Gdk.Cursor.new_from_name("crosshair"))
        self._attach_drag(self.sv_area, self._sv_pick)
        body.append(self.sv_area)

        # ---- 2. Barra de Matiz (Hue)
        self.hue_area = Gtk.DrawingArea()
        self.hue_area.set_content_width(self.HUE_W)
        self.hue_area.set_content_height(self.HUE_H)
        self.hue_area.set_draw_func(self._draw_hue)
        self.hue_area.set_cursor(Gdk.Cursor.new_from_name("pointer"))
        self._attach_drag(self.hue_area, self._hue_pick)
        body.append(self.hue_area)

        # ---- 3. Barra de Alfa / Intensidade (RGBA)
        self.alpha_area = Gtk.DrawingArea()
        self.alpha_area.set_content_width(self.ALPHA_W)
        self.alpha_area.set_content_height(self.ALPHA_H)
        self.alpha_area.set_draw_func(self._draw_alpha)
        self.alpha_area.set_cursor(Gdk.Cursor.new_from_name("pointer"))
        self._attach_drag(self.alpha_area, self._alpha_pick)
        body.append(self.alpha_area)

        # ---- 4. Prévia + HEX + R / G / B / A
        inputs = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        inputs.set_valign(Gtk.Align.END)

        self.preview = Swatch(44, 44, self.rgb)
        self.preview.set_valign(Gtk.Align.END)
        inputs.append(self.preview)

        hex_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        hex_col.set_hexpand(True)
        lbl_hex = Gtk.Label(label=tr("color.hex"), xalign=0)
        lbl_hex.add_css_class("color-field-label")
        self.hex_entry = Gtk.Entry()
        self.hex_entry.set_max_length(7)
        self.hex_entry.set_width_chars(8)
        self.hex_entry.add_css_class("color-hex-entry")
        self.hex_entry.connect("changed", self._on_hex_changed)
        self.hex_entry.connect("activate", self._apply)
        hex_col.append(lbl_hex)
        hex_col.append(self.hex_entry)
        inputs.append(hex_col)

        self.rgb_spins = {}
        for comp in ("R", "G", "B"):
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            lbl = Gtk.Label(label=comp, xalign=0)
            lbl.add_css_class("color-field-label")
            sp = Gtk.SpinButton.new_with_range(0, 255, 1)
            sp.set_numeric(True)
            sp.set_width_chars(3)
            sp.add_css_class("color-spin")
            sp.connect("value-changed", self._on_spin_changed)
            col.append(lbl)
            col.append(sp)
            inputs.append(col)
            self.rgb_spins[comp] = sp

        a_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        a_lbl = Gtk.Label(label=tr("color.alpha"), xalign=0)
        a_lbl.add_css_class("color-field-label")
        self.alpha_spin = Gtk.SpinButton.new_with_range(0, 100, 5)
        self.alpha_spin.set_numeric(True)
        self.alpha_spin.set_width_chars(3)
        self.alpha_spin.add_css_class("color-spin")
        self.alpha_spin.connect("value-changed", self._on_alpha_spin_changed)
        a_col.append(a_lbl)
        a_col.append(self.alpha_spin)
        inputs.append(a_col)
        body.append(inputs)

        # ---- 5. Leitura rgba(...) clicável para copiar
        self.rgba_btn = Gtk.Button()
        self.rgba_btn.add_css_class("rgba-chip")
        self.rgba_btn.set_halign(Gtk.Align.START)
        self.rgba_lbl = Gtk.Label(label="")
        self.rgba_btn.set_child(self.rgba_lbl)
        self.rgba_btn.connect("clicked", self._copy_rgba)
        body.append(self.rgba_btn)

        # ---- 6. Cores rápidas
        qbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        qlbl = Gtk.Label(label=tr("color.quick"), xalign=0)
        qlbl.add_css_class("color-field-label")
        qbox.append(qlbl)

        fb = Gtk.FlowBox()
        fb.set_selection_mode(Gtk.SelectionMode.NONE)
        fb.set_min_children_per_line(8)
        fb.set_max_children_per_line(8)
        fb.set_homogeneous(True)
        fb.set_column_spacing(6)
        fb.set_row_spacing(6)
        self.preset_btns = []
        for rgb_p in QUICK_COLORS:
            b = Gtk.Button()
            b.add_css_class("color-swatch-preset")
            b.set_child(Swatch(28, 22, rgb_p))
            b.connect("clicked", lambda _b, c=rgb_p: self._set_rgb(c))
            fb.append(b)
            self.preset_btns.append((rgb_p, b))
        qbox.append(fb)
        body.append(qbox)

        tv.set_content(body)
        self.set_content(tv)

        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", self._on_key)
        self.add_controller(key_ctrl)
        self.connect("close-request", self._on_close)

        self._refresh_controls()

    def _on_close(self, *_):
        if self._copy_timer:
            GLib.source_remove(self._copy_timer)
            self._copy_timer = 0
        return False

    @staticmethod
    def _attach_drag(area, cb):
        click = Gtk.GestureClick()
        click.connect("pressed", lambda _g, _n, x, y: cb(x, y))
        area.add_controller(click)

        drag = Gtk.GestureDrag()
        state = {"sx": 0.0, "sy": 0.0}
        drag.connect("drag-begin", lambda _g, x, y: (state.update(sx=x, sy=y), cb(x, y)))
        drag.connect("drag-update", lambda _g, dx, dy: cb(state["sx"] + dx, state["sy"] + dy))
        area.add_controller(drag)

    def _on_key(self, _c, keyval, _kc, _st):
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        return False

    def _sv_pick(self, x, y):
        w = max(1, self.sv_area.get_width())
        h = max(1, self.sv_area.get_height())
        self.s = max(0.0, min(1.0, x / w))
        self.v = max(0.0, min(1.0, 1.0 - y / h))
        self._sync_from_hsv()

    def _hue_pick(self, x, _y):
        w = max(1, self.hue_area.get_width())
        self.h = max(0.0, min(1.0, x / w))
        self._sync_from_hsv()

    def _alpha_pick(self, x, _y):
        w = max(1, self.alpha_area.get_width())
        self.alpha = max(0.0, min(1.0, x / w))
        self._refresh_controls()

    def _sync_from_hsv(self):
        r, g, b = colorsys.hsv_to_rgb(self.h, self.s, self.v)
        self.rgb = (round(r * 255), round(g * 255), round(b * 255))
        self._refresh_controls()

    def _set_rgb(self, rgb):
        r, g, b = [max(0, min(255, int(c))) for c in rgb]
        self.rgb = (r, g, b)
        h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        if s > 0.001:
            self.h = h
        self.s, self.v = s, v
        self._refresh_controls()

    def _rgba_text(self):
        return f"rgba({self.rgb[0]}, {self.rgb[1]}, {self.rgb[2]}, {self.alpha:.2f})"

    def _copy_rgba(self, *_):
        disp = Gdk.Display.get_default()
        if disp is not None:
            disp.get_clipboard().set(self._rgba_text())
        self.rgba_lbl.set_text(f"{self._rgba_text()}  ·  {tr('color.rgba_copied')}")
        if self._copy_timer:
            GLib.source_remove(self._copy_timer)
        self._copy_timer = GLib.timeout_add(1400, self._restore_rgba_lbl)

    def _restore_rgba_lbl(self):
        self._copy_timer = 0
        self.rgba_lbl.set_text(self._rgba_text())
        return False

    def _refresh_controls(self, skip_hex=False):
        self._syncing = True
        try:
            bg = (20, 20, 23)
            blended = tuple(round(c * self.alpha + bc * (1.0 - self.alpha)) for c, bc in zip(self.rgb, bg))
            self.preview.set_rgb(blended)
            if not skip_hex:
                self.hex_entry.set_text(f"#{self.rgb[0]:02X}{self.rgb[1]:02X}{self.rgb[2]:02X}")
            for comp, val in zip(("R", "G", "B"), self.rgb):
                self.rgb_spins[comp].set_value(val)
            self.alpha_spin.set_value(round(self.alpha * 100))
            if not self._copy_timer:
                self.rgba_lbl.set_text(self._rgba_text())
            for rgb_p, b in self.preset_btns:
                (b.add_css_class if rgb_p == self.rgb else b.remove_css_class)("active")
            self.sv_area.queue_draw()
            self.hue_area.queue_draw()
            self.alpha_area.queue_draw()
        finally:
            self._syncing = False

    def _on_spin_changed(self, _sp):
        if self._syncing:
            return
        self._set_rgb(tuple(int(self.rgb_spins[c].get_value()) for c in ("R", "G", "B")))

    def _on_alpha_spin_changed(self, sp):
        if self._syncing:
            return
        self.alpha = max(0.0, min(1.0, sp.get_value() / 100.0))
        self._refresh_controls()

    def _on_hex_changed(self, entry):
        if self._syncing:
            return
        txt = entry.get_text().strip().lstrip("#")
        if len(txt) == 6:
            try:
                rgb = (int(txt[0:2], 16), int(txt[2:4], 16), int(txt[4:6], 16))
            except ValueError:
                return
            r, g, b = rgb
            self.rgb = rgb
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if s > 0.001:
                self.h = h
            self.s, self.v = s, v
            self._refresh_controls(skip_hex=True)

    def _apply(self, *_):
        cb = self.on_apply
        out_rgb = tuple(max(0, min(255, round(c * self.alpha))) for c in self.rgb)
        self.close()
        if cb:
            cb(out_rgb)

    def _draw_sv(self, _area, cr, w, h):
        _rounded_rect(cr, 0, 0, w, h, 10)
        cr.clip()

        hr, hg, hb = colorsys.hsv_to_rgb(self.h, 1.0, 1.0)
        pat_h = cairo.LinearGradient(0, 0, w, 0)
        pat_h.add_color_stop_rgb(0.0, 1.0, 1.0, 1.0)
        pat_h.add_color_stop_rgb(1.0, hr, hg, hb)
        cr.set_source(pat_h)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        pat_v = cairo.LinearGradient(0, 0, 0, h)
        pat_v.add_color_stop_rgba(0.0, 0.0, 0.0, 0.0, 0.0)
        pat_v.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 1.0)
        cr.set_source(pat_v)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        cr.reset_clip()
        _rounded_rect(cr, 0.5, 0.5, w - 1, h - 1, 10)
        cr.set_line_width(1.0)
        cr.set_source_rgba(1, 1, 1, 0.14)
        cr.stroke()

        px = max(6.0, min(w - 6.0, self.s * w))
        py = max(6.0, min(h - 6.0, (1.0 - self.v) * h))
        cr.new_sub_path()
        cr.arc(px, py, 7.5, 0, math.tau)
        cr.set_source_rgba(0, 0, 0, 0.65)
        cr.set_line_width(3.0)
        cr.stroke()
        cr.new_sub_path()
        cr.arc(px, py, 7.5, 0, math.tau)
        cr.set_source_rgb(1, 1, 1)
        cr.set_line_width(1.8)
        cr.stroke()

    def _draw_hue(self, _area, cr, w, h):
        _rounded_rect(cr, 0, 2, w, h - 4, (h - 4) / 2.0)
        cr.clip()

        pat = cairo.LinearGradient(0, 0, w, 0)
        for i in range(7):
            hr, hg, hb = colorsys.hsv_to_rgb(i / 6.0, 1.0, 1.0)
            pat.add_color_stop_rgb(i / 6.0, hr, hg, hb)
        cr.set_source(pat)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        cr.reset_clip()
        _rounded_rect(cr, 0.5, 2.5, w - 1, h - 5, (h - 5) / 2.0)
        cr.set_line_width(1.0)
        cr.set_source_rgba(1, 1, 1, 0.15)
        cr.stroke()

        px = max(7.5, min(w - 7.5, self.h * w))
        py = h / 2.0
        cr.new_sub_path()
        cr.arc(px, py, 7.5, 0, math.tau)
        cr.set_source_rgba(0, 0, 0, 0.55)
        cr.set_line_width(3.0)
        cr.stroke()
        cr.new_sub_path()
        cr.arc(px, py, 6.8, 0, math.tau)
        hr, hg, hb = colorsys.hsv_to_rgb(self.h, 1.0, 1.0)
        cr.set_source_rgb(hr, hg, hb)
        cr.fill_preserve()
        cr.set_source_rgb(1, 1, 1)
        cr.set_line_width(2.0)
        cr.stroke()

    def _draw_alpha(self, _area, cr, w, h):
        _rounded_rect(cr, 0, 2, w, h - 4, (h - 4) / 2.0)
        cr.clip()

        # Quadriculado discreto para transparencia
        sq = 6
        for row in range(0, h, sq):
            for col in range(0, w, sq):
                v = 0.28 if ((row // sq + col // sq) & 1) == 0 else 0.18
                cr.set_source_rgb(v, v, v + 0.03)
                cr.rectangle(col, row, sq, sq)
                cr.fill()

        r, g, b = [c / 255.0 for c in self.rgb]
        pat = cairo.LinearGradient(0, 0, w, 0)
        pat.add_color_stop_rgba(0.0, r, g, b, 0.0)
        pat.add_color_stop_rgba(1.0, r, g, b, 1.0)
        cr.set_source(pat)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        cr.reset_clip()
        _rounded_rect(cr, 0.5, 2.5, w - 1, h - 5, (h - 5) / 2.0)
        cr.set_line_width(1.0)
        cr.set_source_rgba(1, 1, 1, 0.15)
        cr.stroke()

        px = max(7.0, min(w - 7.0, self.alpha * w))
        py = h / 2.0
        cr.new_sub_path()
        cr.arc(px, py, 7.0, 0, math.tau)
        cr.set_source_rgba(0, 0, 0, 0.55)
        cr.set_line_width(3.0)
        cr.stroke()
        cr.new_sub_path()
        cr.arc(px, py, 6.2, 0, math.tau)
        cr.set_source_rgb(r, g, b)
        cr.fill_preserve()
        cr.set_source_rgb(1, 1, 1)
        cr.set_line_width(2.0)
        cr.stroke()


class ColorButton(Gtk.Button):
    """Botão compacto com amostra de cor e código HEX que abre o ColorPickerDialog."""

    def __init__(self, rgb=(255, 0, 0), on_change=None, parent_fn=None):
        super().__init__()
        self.rgb = tuple(rgb)
        self.on_change = on_change
        self.parent_fn = parent_fn
        self.add_css_class("color-btn")
        self.set_valign(Gtk.Align.CENTER)

        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.swatch = Swatch(24, 16, self.rgb)
        self.hex_lbl = Gtk.Label(label=self._fmt_hex(self.rgb))
        self.hex_lbl.add_css_class("color-btn-hex")
        box.append(self.swatch)
        box.append(self.hex_lbl)
        self.set_child(box)
        self.connect("clicked", self._open)

    @staticmethod
    def _fmt_hex(rgb):
        return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

    def set_rgb(self, rgb):
        self.rgb = tuple(max(0, min(255, int(c))) for c in rgb)
        self.swatch.set_rgb(self.rgb)
        self.hex_lbl.set_text(self._fmt_hex(self.rgb))

    def _open(self, *_):
        parent = self.parent_fn() if self.parent_fn else self.get_root()
        ColorPickerDialog(parent, self.rgb, self._picked).present()

    def _picked(self, rgb):
        self.set_rgb(rgb)
        if self.on_change:
            self.on_change(rgb)


class BatteryChip(Gtk.Box):
    """Indicador limpo de bateria: ícone desenhado + porcentagem centralizados, sem borda."""

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.add_css_class("battery-indicator")
        self.set_halign(Gtk.Align.CENTER)
        self.set_valign(Gtk.Align.CENTER)
        self.pct, self.charging, self.mv = None, False, 0
        self.icon = Gtk.DrawingArea()
        self.icon.set_content_width(28)
        self.icon.set_content_height(14)
        self.icon.set_valign(Gtk.Align.CENTER)
        self.icon.set_draw_func(self._draw)
        self.lb = Gtk.Label(label="—")
        self.lb.add_css_class("battery-label")
        self.lb.add_css_class("numeric")
        self.lb.set_valign(Gtk.Align.CENTER)
        self.append(self.icon)
        self.append(self.lb)

    def set_value(self, pct, charging, mv):
        self.pct, self.charging, self.mv = pct, charging, mv
        self.lb.set_text(f"{pct}%")
        tip = tr("batt.tooltip", pct=pct, v=mv / 1000)
        if charging:
            tip += tr("batt.charging_suffix")
        self.set_tooltip_text(tip)
        self.icon.queue_draw()

    def set_unknown(self, text="—"):
        self.pct = None
        self.lb.set_text(text)
        self.set_tooltip_text("")
        self.icon.queue_draw()

    def _draw(self, area, cr, w, h):
        cr.set_line_width(1.5)
        cr.set_source_rgb(.78, .78, .83)
        cr.rectangle(1, 1.5, w - 5, h - 3)
        cr.stroke()
        cr.rectangle(w - 3.5, h / 2 - 2.5, 2.5, 5)
        cr.fill()
        if self.pct is None:
            return
        r, g, b = (.25, .85, .4) if self.pct > 40 else (1, .75, .2) if self.pct > 15 else (1, .2, .18)
        cr.set_source_rgb(r, g, b)
        fw = max(2, (w - 9) * min(100, self.pct) / 100)
        cr.rectangle(3, 3.5, fw, h - 7)
        cr.fill()
        if self.charging:                      # raio
            cr.set_source_rgb(1, 1, 1)
            cr.move_to(w / 2 - 2.5, h - 2.5)
            cr.line_to(w / 2 + 1.5, h / 2 - 0.5)
            cr.line_to(w / 2 - 1, h / 2 - 0.5)
            cr.line_to(w / 2 + 2.5, 2.5)
            cr.line_to(w / 2 - 1.5, h / 2 + 0.5)
            cr.line_to(w / 2 + 1, h / 2 + 0.5)
            cr.close_path()
            cr.fill()


class StageChip(Gtk.ToggleButton):
    """Um nível de DPI: valor, faixa de cor e marca de 'ativo'."""

    def __init__(self):
        super().__init__()
        self.add_css_class("stage")
        self.add_css_class("flat")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_halign(Gtk.Align.CENTER)
        self.dpi = Gtk.Label(label="")
        self.dpi.add_css_class("dpi")
        self.bar = Swatch(46, 5)
        self.cur = Gtk.Label(label=" ")
        self.cur.add_css_class("cur")
        box.append(self.dpi)
        box.append(self.bar)
        box.append(self.cur)
        self.set_child(box)

    def set_data(self, dpi, rgb, current):
        self.dpi.set_text(str(dpi))
        self.bar.set_rgb(rgb)
        self.cur.set_text(tr("sensor.dpi.in_use") if current else " ")


class MousePhoto(Gtk.Box):
    """Diagrama interativo HD do mouse (2Button/dev1_hd.png) com marcadores vetoriais para os 8 botões."""

    BADGE_R = 11.5
    HIT_R = 16.5

    def __init__(self, buttons, on_pick):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.add_css_class("mouse-card")
        self.buttons = list(buttons)
        self.on_pick = on_pick
        self.sel = self.buttons[0][1] if self.buttons else 0
        self.hover = None
        self._scale = 1.0
        hd_path = os.path.join(RES, "2Button/dev1_hd.png")
        img_path = hd_path if os.path.exists(hd_path) else os.path.join(RES, "2Button/dev1.png")
        self._surf = cairo.ImageSurface.create_from_png(img_path)
        self._surf_scale = 0.5 if self._surf.get_width() >= 800 else 1.0
        self._orig_w = round(self._surf.get_width() * self._surf_scale)
        self._orig_h = round(self._surf.get_height() * self._surf_scale)

        tag = Gtk.Label(label=tr("buttons.layout_tag"), xalign=0)
        tag.add_css_class("layout-tag")
        self.append(tag)

        self.area = Gtk.DrawingArea()
        self.area.set_content_width(self._orig_w)
        self.area.set_content_height(self._orig_h)
        self.area.set_halign(Gtk.Align.CENTER)
        self.area.set_valign(Gtk.Align.CENTER)
        self.area.set_draw_func(self._draw)
        self.area.set_has_tooltip(True)
        self.area.connect("query-tooltip", self._tooltip)

        motion = Gtk.EventControllerMotion()
        motion.connect("motion", self._on_motion)
        motion.connect("leave", self._on_leave)
        self.area.add_controller(motion)

        click = Gtk.GestureClick()
        click.connect("pressed", self._on_click)
        self.area.add_controller(click)

        self.append(self.area)

        # Barra inferior com o botão selecionado e a função atribuída
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        footer.add_css_class("mouse-footer")
        self.footer_num = Gtk.Label(label="1")
        self.footer_num.add_css_class("mouse-footer-num")
        self.footer_num.set_halign(Gtk.Align.CENTER)
        self.footer_num.set_valign(Gtk.Align.CENTER)
        self.footer_num.set_size_request(24, 24)
        self.footer_name = Gtk.Label(label="", xalign=0)
        self.footer_name.add_css_class("mouse-footer-name")
        self.footer_name.set_hexpand(True)
        self.footer_name.set_ellipsize(3)  # Pango.EllipsizeMode.END
        self.footer_action = Gtk.Label(label="")
        self.footer_action.add_css_class("mouse-footer-action")
        self.footer_action.set_valign(Gtk.Align.CENTER)
        footer.append(self.footer_num)
        footer.append(self.footer_name)
        footer.append(self.footer_action)
        self.append(footer)
        self._sync_footer(None)

    def set_scale(self, scale):
        scale = max(0.5, float(scale))
        if abs(scale - self._scale) < 0.01:
            return
        self._scale = scale
        self.area.set_content_width(round(self._orig_w * scale))
        self.area.set_content_height(round(self._orig_h * scale))
        self.area.queue_draw()

    def _hit(self, x, y):
        lx, ly = x / self._scale, y / self._scale
        best, best_d = None, self.HIT_R * self.HIT_R
        for n, idx, cx, cy, name in self.buttons:
            d = (lx - cx) ** 2 + (ly - cy) ** 2
            if d <= best_d:
                best, best_d = (n, idx, name), d
        return best

    def _on_motion(self, _ctrl, x, y):
        hit = self._hit(x, y)
        new_hover = hit[1] if hit else None
        if new_hover != self.hover:
            self.hover = new_hover
            self.area.set_cursor(Gdk.Cursor.new_from_name("pointer") if hit else None)
            self.area.queue_draw()

    def _on_leave(self, _ctrl):
        if self.hover is not None:
            self.hover = None
            self.area.set_cursor(None)
            self.area.queue_draw()

    def _on_click(self, _gesture, _n_press, x, y):
        hit = self._hit(x, y)
        if hit:
            self.on_pick(hit[1])

    def _tooltip(self, _widget, x, y, _kb, tip):
        hit = self._hit(x, y)
        if not hit:
            return False
        tip.set_text(f"{hit[0]} · {hit[2]}")
        return True

    def _sync_footer(self, action_text):
        match = next((p for p in self.buttons if p[1] == self.sel), None)
        if match:
            self.footer_num.set_text(str(match[0]))
            self.footer_name.set_text(match[4])
        if action_text is not None:
            self.footer_action.set_text(action_text)
            self.footer_action.set_visible(bool(action_text))
        elif not self.footer_action.get_text():
            self.footer_action.set_visible(False)

    def set_selected(self, idx, action_text=None):
        changed = idx != self.sel
        self.sel = idx
        self._sync_footer(action_text)
        if changed:
            self.area.queue_draw()

    def _draw(self, _area, cr, w, h):
        cr.save()
        cr.scale(self._scale, self._scale)

        # Iluminacao de estudio sutil sob o mouse
        cx0, cy0 = self._orig_w * 0.50, self._orig_h * 0.56
        glow = cairo.RadialGradient(cx0, cy0, 18, cx0, cy0, 210)
        glow.add_color_stop_rgba(0.0, 1.0, 0.08, 0.06, 0.14)
        glow.add_color_stop_rgba(0.55, 0.55, 0.05, 0.05, 0.05)
        glow.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.0)
        cr.set_source(glow)
        cr.rectangle(0, 0, self._orig_w, self._orig_h)
        cr.fill()

        top_hl = cairo.RadialGradient(self._orig_w * 0.45, self._orig_h * 0.32, 12,
                                      self._orig_w * 0.45, self._orig_h * 0.32, 180)
        top_hl.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 0.045)
        top_hl.add_color_stop_rgba(1.0, 1.0, 1.0, 1.0, 0.0)
        cr.set_source(top_hl)
        cr.rectangle(0, 0, self._orig_w, self._orig_h)
        cr.fill()

        # Imagem 2x HD renderizada com filtro de alta qualidade
        cr.save()
        cr.scale(self._surf_scale, self._surf_scale)
        cr.set_source_surface(self._surf, 0, 0)
        cr.get_source().set_filter(cairo.Filter.BEST)
        cr.paint()
        cr.restore()

        cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(11.5)

        for n, idx, cx, cy, _name in self.buttons:
            sel = idx == self.sel
            hov = idx == self.hover
            r = self.BADGE_R + (1.2 if hov and not sel else 0.0)

            # sombra em camadas
            cr.new_sub_path()
            cr.arc(cx, cy + 1.8, r + 2.0, 0, math.tau)
            cr.set_source_rgba(0, 0, 0, 0.52)
            cr.fill()

            if sel:
                cr.new_sub_path()
                cr.arc(cx, cy, r + 5.5, 0, math.tau)
                cr.set_source_rgba(1.0, 0.08, 0.05, 0.22)
                cr.fill()
                cr.new_sub_path()
                cr.arc(cx, cy, r + 2.6, 0, math.tau)
                cr.set_source_rgba(1.0, 0.25, 0.22, 0.48)
                cr.fill()

            cr.new_sub_path()
            cr.arc(cx, cy, r, 0, math.tau)
            if sel:
                cr.set_source_rgb(1, 1, 1)
            elif hov:
                cr.set_source_rgb(1.0, 0.26, 0.23)
            else:
                cr.set_source_rgb(0.92, 0.08, 0.06)
            cr.fill_preserve()
            cr.set_line_width(1.8)
            cr.set_source_rgb(0.95, 0.08, 0.06) if sel else cr.set_source_rgb(1, 1, 1)
            cr.stroke()

            txt = str(n)
            ext = cr.text_extents(txt)
            cr.set_source_rgb(0.92, 0.05, 0.04) if sel else cr.set_source_rgb(1, 1, 1)
            cr.move_to(cx - ext.width / 2 - ext.x_bearing, cy - ext.height / 2 - ext.y_bearing)
            cr.show_text(txt)
        cr.restore()


class SyncRing(Gtk.DrawingArea):
    """Anel de telemetria vetorial animado para a tela de conexão e leitura."""

    SIZE = 176

    def __init__(self):
        super().__init__()
        self.set_content_width(self.SIZE)
        self.set_content_height(self.SIZE)
        self.set_halign(Gtk.Align.CENTER)
        self.set_valign(Gtk.Align.CENTER)
        self.state = "searching"
        self._target = 0.0
        self._prog = 0.0
        self._phase = 0.0
        self._timer = 0
        self.set_draw_func(self._draw)

    def set_state(self, state):
        self.state = state
        if state != "reading":
            self._target = self._prog = 0.0
        self.set_running(state in ("searching", "reading", "waking"))
        self.queue_draw()

    def set_progress(self, fraction):
        self._target = max(0.0, min(1.0, float(fraction)))
        self.queue_draw()

    def set_running(self, on):
        if on and not self._timer:
            self._timer = GLib.timeout_add(16, self._tick)
        elif not on and self._timer:
            GLib.source_remove(self._timer)
            self._timer = 0

    def _tick(self):
        self._phase = (self._phase + 0.012) % 1000.0
        if self.state == "reading":
            self._prog += (self._target - self._prog) * 0.18
            if abs(self._target - self._prog) < 0.002:
                self._prog = self._target
        self.queue_draw()
        return True

    def _draw(self, _area, cr, w, h):
        cx, cy = w / 2.0, h / 2.0

        # 1. Marcadores radiais de precisão
        for i in range(48):
            ang = (i / 48.0) * math.tau - math.pi / 2
            major = (i % 4 == 0)
            r0 = 73 if major else 75
            r1 = 79
            cr.set_line_width(1.3 if major else 0.9)
            cr.set_source_rgba(0.45, 0.45, 0.52, 0.55 if major else 0.25)
            cr.move_to(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0)
            cr.line_to(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)
            cr.stroke()

        # 2. Trilho circular base
        R = 59.0
        cr.set_line_width(3.6)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.new_sub_path()
        cr.arc(cx, cy, R, 0, math.tau)
        cr.set_source_rgba(0.22, 0.22, 0.27, 0.9)
        cr.stroke()

        # 3. Aro interno sutil
        cr.set_line_width(1.0)
        cr.new_sub_path()
        cr.arc(cx, cy, 45.0, 0, math.tau)
        cr.set_source_rgba(0.32, 0.32, 0.38, 0.35)
        cr.stroke()

        if self.state == "reading":
            p = max(0.0, min(1.0, self._prog))
            a0 = -math.pi / 2
            a1 = a0 + p * math.tau
            if p > 0.005:
                cr.set_line_width(8.0)
                cr.new_sub_path()
                cr.arc(cx, cy, R, a0, a1)
                cr.set_source_rgba(1.0, 0.12, 0.1, 0.16)
                cr.stroke()
                cr.set_line_width(3.8)
                cr.new_sub_path()
                cr.arc(cx, cy, R, a0, a1)
                cr.set_source_rgb(1.0, 0.12, 0.1)
                cr.stroke()
                tx, ty = cx + math.cos(a1) * R, cy + math.sin(a1) * R
                cr.new_sub_path()
                cr.arc(tx, ty, 3.2, 0, math.tau)
                cr.set_source_rgb(1.0, 0.65, 0.63)
                cr.fill()
            pct = f"{int(round(p * 100))}%"
            cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(28)
            ext = cr.text_extents(pct)
            cr.set_source_rgb(0.95, 0.95, 0.97)
            cr.move_to(cx - ext.width / 2 - ext.x_bearing, cy - ext.height / 2 - ext.y_bearing)
            cr.show_text(pct)

        elif self.state == "searching":
            rip = (self._phase * 0.7) % 1.0
            cr.set_line_width(1.4)
            cr.new_sub_path()
            cr.arc(cx, cy, 12 + rip * 31, 0, math.tau)
            cr.set_source_rgba(1.0, 0.18, 0.15, (1.0 - rip) * 0.5)
            cr.stroke()
            a0 = self._phase * math.tau - math.pi / 2
            sweep = math.pi * 0.62
            cr.set_line_width(8.0)
            cr.new_sub_path()
            cr.arc(cx, cy, R, a0, a0 + sweep)
            cr.set_source_rgba(1.0, 0.12, 0.1, 0.15)
            cr.stroke()
            cr.set_line_width(3.8)
            cr.new_sub_path()
            cr.arc(cx, cy, R, a0, a0 + sweep)
            cr.set_source_rgb(1.0, 0.12, 0.1)
            cr.stroke()
            cr.set_line_width(1.4)
            cr.set_source_rgba(0.75, 0.75, 0.82, 0.75)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cr.move_to(cx + dx * 7, cy + dy * 7)
                cr.line_to(cx + dx * 13, cy + dy * 13)
                cr.stroke()
            cr.new_sub_path()
            cr.arc(cx, cy, 3.0, 0, math.tau)
            cr.set_source_rgb(1.0, 0.18, 0.15)
            cr.fill()

        elif self.state == "waking":
            pulse = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(self._phase * 0.8 * math.tau))
            cr.set_line_width(3.8)
            cr.new_sub_path()
            cr.arc(cx, cy, R, -math.pi * 0.75, math.pi * 0.25)
            cr.set_source_rgba(1.0, 0.62, 0.2, 0.3 + 0.6 * pulse)
            cr.stroke()
            cr.set_line_width(2.4)
            cr.new_sub_path()
            cr.arc(cx, cy + 1, 13, -math.pi * 0.28, math.pi * 1.28)
            cr.set_source_rgba(0.92, 0.72, 0.35, 0.9)
            cr.stroke()
            cr.move_to(cx, cy - 15)
            cr.line_to(cx, cy - 2)
            cr.stroke()

        else:
            cr.set_line_width(3.2)
            cr.set_dash([8, 8])
            cr.new_sub_path()
            cr.arc(cx, cy, R, 0, math.tau)
            cr.set_source_rgba(0.45, 0.45, 0.52, 0.55)
            cr.stroke()
            cr.set_dash([])
            cr.set_line_width(2.2)
            cr.set_source_rgba(0.65, 0.65, 0.72, 0.75)
            cr.move_to(cx - 8, cy - 8)
            cr.line_to(cx + 8, cy + 8)
            cr.move_to(cx + 8, cy - 8)
            cr.line_to(cx - 8, cy + 8)
            cr.stroke()

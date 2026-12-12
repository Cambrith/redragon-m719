"""Tema e componentes visuais (libadwaita + GTK4)."""
import colorsys
import math
import os
import time

import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")
gi.require_version("Pango", "1.0")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango  # noqa: E402

from . import i18n
from .i18n import tr
from .protocol import MODEL_DISPLAY, MODEL_NAME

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
.mouse-model-tag {{ font-size: 10.5px; font-weight: 600; color: #7e7e8c; }}
.mouse-footer {{ border-top: 1px solid alpha(#ffffff, .07); padding-top: 12px; margin-top: 6px; }}
.mouse-footer-num {{ border-radius: 999px; min-width: 26px; min-height: 26px; font-weight: 800;
    font-size: 12px; background: {RED}; color: #fff; }}
.mouse-footer-name {{ font-weight: 700; font-size: 13.5px; color: #f2f2f4; }}
.mouse-editor-slot {{ margin-top: 8px; }}

.keynum {{ border-radius: 999px; min-width: 28px; min-height: 28px; font-weight: 800;
    background: {RED}; color: #fff; }}
row.selected-key {{ background: alpha({RED}, .16); }}
row.selected-key .keynum {{ background: #fff; color: {RED}; }}

.stage {{ padding: 9px 4px; min-width: 0; border-radius: 12px; }}
window.layout-wide .stage {{ padding: 11px 6px; min-width: 0; }}
.stage:checked {{ background: alpha({RED}, .2); box-shadow: inset 0 0 0 2px {RED}; }}
.stage .dpi {{ font-weight: 800; font-size: 14.5px; }}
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
.scale-entry {{ min-height: 30px; padding: 2px 8px; font-weight: 700;
    font-variant-numeric: tabular-nums; background: #141419;
    border: 1px solid alpha(#ffffff, .12); border-radius: 8px; }}
.scale-entry:focus-within {{ border-color: alpha({RED}, .75); }}
.color-spin {{ min-height: 34px; }}
.color-swatch-preset {{ padding: 2px; border-radius: 8px; min-width: 0; min-height: 0;
    border: 1.5px solid transparent; background: transparent; }}
.color-swatch-preset:hover {{ border-color: alpha(#ffffff, .45); }}
.color-swatch-preset.active {{ border-color: #ffffff; background: alpha(#ffffff, .14); }}
.color-preview-bar {{ background: alpha(#ffffff, .04); border: 1px solid alpha(#ffffff, .08);
    border-radius: 12px; padding: 12px; }}
.color-preview-hex {{ font-family: monospace; font-size: 14px; font-weight: 800; color: #f2f2f6; }}
.color-preview-rgba {{ font-family: monospace; font-size: 11.5px; color: #9a9aa6; }}
.color-copy-row {{ border-top: 1px solid alpha(#ffffff, .07); padding-top: 10px; margin-top: 2px; }}
.color-mode-seg button {{ padding: 3px 10px; min-height: 26px; min-width: 44px;
    font-size: 11px; font-weight: 700; }}
.color-mode-seg button:checked {{ background: alpha({RED}, .20); color: #ff6a64;
    border-color: alpha({RED}, .45); }}
.copy-btn {{ background: alpha(#ffffff, .06); border: 1px solid alpha(#ffffff, .10);
    border-radius: 9px; padding: 6px 12px; min-height: 32px;
    font-size: 12px; font-weight: 700; color: #d4d4de;
    transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease, box-shadow 180ms ease; }}
.copy-btn:hover {{ background: alpha(#ffffff, .12); border-color: alpha(#ffffff, .20); color: #ffffff; }}
.copy-btn.copy-ok {{ background: alpha(#3fd47c, .18); border-color: alpha(#3fd47c, .55);
    color: #70ee9f; box-shadow: 0 0 0 1px alpha(#3fd47c, .20); }}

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

.batt-adv-pct {{ font-size: 15.5px; font-weight: 800; color: #f2f2f6;
    font-variant-numeric: tabular-nums; letter-spacing: -0.2px; }}
.batt-adv-pct.batt-low {{ color: #e5a54b; }}
.batt-adv-pct.batt-crit {{ color: #ef5350; }}
.batt-adv-volt {{ font-size: 11.5px; font-weight: 600; color: #9a9aa4; font-variant-numeric: tabular-nums; }}

/* Minimalist connection indicator & floating bottom-right notice */
.conn-chip {{ border-radius: 8px; padding: 4px 6px; min-width: 34px; min-height: 30px;
    background: transparent; border: none; }}
.conn-chip:hover {{ background: alpha(#ffffff, .08); }}
.privacy-btn {{ border-radius: 8px; padding: 3px 6px; min-width: 28px; min-height: 26px;
    background: transparent; border: none; }}
.privacy-btn:hover {{ background: alpha(#ffffff, .08); }}
.floating-notice {{ background: #22222a; border: 1px solid alpha(#ffffff, .12);
    border-radius: 14px; padding: 13px 15px;
    box-shadow: 0 10px 28px alpha(#000000, .55); }}
.floating-notice.notice-bt {{ border-color: alpha(#3b82f6, .48); }}
.floating-notice.notice-warn {{ border-color: alpha(#f59e0b, .50); }}
.floating-notice.notice-ok {{ border-color: alpha(#3fd47c, .50); }}
.floating-notice-title {{ font-weight: 700; font-size: 13px; color: #f4f4f8; }}
.floating-notice-body {{ font-size: 12px; color: #a8a8b6; }}
"""


_CJK_SC_STACK = (
    '"Noto Sans CJK SC", "Source Han Sans SC", "Source Han Sans CN", '
    '"PingFang SC", "Microsoft YaHei UI", "Microsoft YaHei", '
    '"WenQuanYi Micro Hei", sans-serif'
)
_LANG_CSS_PROVIDER = None


def _system_font_family() -> str:
    try:
        settings = Gtk.Settings.get_default()
        if settings is not None:
            desc_str = settings.get_property("gtk-font-name") or ""
            fam = Pango.FontDescription.from_string(desc_str).get_family()
            if fam:
                return fam.split(",")[0].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


def apply_language_font(lang: str):
    """Define pilha de fontes consistente por idioma (evita mistura MS Gothic / YaHei em CJK)."""
    global _LANG_CSS_PROVIDER
    disp = Gdk.Display.get_default()
    if disp is None:
        return
    if _LANG_CSS_PROVIDER is None:
        _LANG_CSS_PROVIDER = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(
            disp, _LANG_CSS_PROVIDER, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1
        )
    if lang == "zh":
        family = _CJK_SC_STACK
    else:
        sys_fam = _system_font_family()
        family = f'"{sys_fam}", {_CJK_SC_STACK}' if sys_fam else _CJK_SC_STACK

    css = (
        f"window, popover, dialog, label, entry, button, row {{ font-family: {family}; }}\n"
        ".color-btn-hex, .color-hex-entry, .color-preview-hex, "
        ".color-preview-rgba, .step-idx { font-family: monospace; }\n"
    )
    _LANG_CSS_PROVIDER.load_from_string(css)


def install_theme():
    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    p = Gtk.CssProvider()
    p.load_from_string(CSS)
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), p, Gtk.STYLE_PROVIDER_PRIORITY_USER)
    apply_language_font(i18n.get_lang())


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


def _install_combo_factories(row):
    """Evita truncamento em 20 caracteres (ex.: 'English (United States)' em CJK)."""
    inline_factory = Gtk.SignalListItemFactory()

    def _on_inline_setup(_f, list_item):
        lbl = Gtk.Label(xalign=0.0, valign=Gtk.Align.CENTER)
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        lbl.set_max_width_chars(32)
        list_item.set_child(lbl)

    def _on_inline_bind(_f, list_item):
        item = list_item.get_item()
        lbl = list_item.get_child()
        if lbl is not None:
            lbl.set_label(item.get_string() if item is not None else "")

    inline_factory.connect("setup", _on_inline_setup)
    inline_factory.connect("bind", _on_inline_bind)
    row.set_factory(inline_factory)

    list_factory = Gtk.SignalListItemFactory()

    def _on_list_setup(_f, list_item):
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        lbl = Gtk.Label(xalign=0.0, valign=Gtk.Align.CENTER, hexpand=True)
        lbl.set_ellipsize(Pango.EllipsizeMode.NONE)
        chk = Gtk.Image.new_from_icon_name("object-select-symbolic")
        chk.set_valign(Gtk.Align.CENTER)
        box.append(lbl)
        box.append(chk)
        box._lbl = lbl
        box._chk = chk
        box._sig = None
        list_item.set_child(box)

    def _on_list_bind(_f, list_item):
        box = list_item.get_child()
        item = list_item.get_item()
        if box is None:
            return
        box._lbl.set_label(item.get_string() if item is not None else "")

        def _sync(*_):
            box._chk.set_opacity(1.0 if list_item.get_item() == row.get_selected_item() else 0.0)

        _sync()
        if box._sig:
            row.disconnect(box._sig)
        box._sig = row.connect("notify::selected-item", _sync)

    def _on_list_unbind(_f, list_item):
        box = list_item.get_child()
        if box is not None and getattr(box, "_sig", None):
            row.disconnect(box._sig)
            box._sig = None

    list_factory.connect("setup", _on_list_setup)
    list_factory.connect("bind", _on_list_bind)
    list_factory.connect("unbind", _on_list_unbind)
    row.set_list_factory(list_factory)


def combo_row(title, items, on_change=None, subtitle=None):
    r = Adw.ComboRow(title=title)
    if subtitle:
        r.set_subtitle(subtitle)
    _install_combo_factories(r)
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


def scale_row(title, lo, hi, step=1, on_change=None, subtitle=None, width=260, editable=False, entry_tooltip=None):
    """Linha com barra deslizante e o valor ao lado (rótulo ou campo digitável)."""
    r = Adw.ActionRow(title=title)
    if subtitle:
        r.set_subtitle(subtitle)
    sc = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, lo, hi, step)
    sc.set_draw_value(False)
    sc.set_size_request(width, -1)
    sc.set_valign(Gtk.Align.CENTER)
    r.add_suffix(sc)

    def _snap(raw):
        clamped = max(lo, min(hi, raw))
        if step > 1:
            n = int(math.floor((clamped - lo) / step + 0.5))
            return max(lo, min(hi, lo + n * step))
        return int(round(clamped))

    r.scale = sc
    r._blk = False
    r._lo, r._hi, r._step, r._last_val, r._dirty_text = lo, hi, step, lo, False

    if editable:
        entry = Gtk.Entry()
        entry.set_text(str(lo))
        entry.set_width_chars(5)
        entry.set_max_width_chars(6)
        entry.set_alignment(1.0)
        entry.set_valign(Gtk.Align.CENTER)
        entry.set_input_purpose(Gtk.InputPurpose.DIGITS)
        entry.add_css_class("numeric")
        entry.add_css_class("scale-entry")
        if entry_tooltip:
            entry.set_tooltip_text(entry_tooltip)
        r.add_suffix(entry)
        r.value_entry = entry
        r.value_label = None

        def _on_changed(_e):
            if not r._blk:
                r._dirty_text = True

        def _apply_step(delta):
            cleaned = entry.get_text().strip().replace(".", "").replace(",", "")
            try:
                base = _snap(int(cleaned))
            except ValueError:
                base = r._last_val
            v = _snap(base + delta)
            r._blk = True
            r._dirty_text = False
            r._last_val = v
            entry.set_text(str(v))
            sc.set_value(v)
            r._blk = False
            if on_change:
                on_change(v)

        def _commit_text(force=False):
            if r._blk or (not force and not r._dirty_text):
                return
            cleaned = entry.get_text().strip().replace(".", "").replace(",", "")
            try:
                v = _snap(int(cleaned))
            except ValueError:
                v = r._last_val
            r._blk = True
            r._dirty_text = False
            r._last_val = v
            entry.set_text(str(v))
            sc.set_value(v)
            r._blk = False
            if on_change:
                on_change(v)

        def _on_key(_ctrl, keyval, _keycode, state):
            mult = 5 if (state & Gdk.ModifierType.SHIFT_MASK) else 1
            if keyval in (Gdk.KEY_Up, Gdk.KEY_KP_Up):
                _apply_step(step * mult)
                return True
            if keyval in (Gdk.KEY_Down, Gdk.KEY_KP_Down):
                _apply_step(-step * mult)
                return True
            if keyval == Gdk.KEY_Escape:
                r._blk = True
                r._dirty_text = False
                entry.set_text(str(r._last_val))
                r._blk = False
                return True
            return False

        def _on_scroll(_ctrl, _dx, dy):
            if dy:
                _apply_step(-step if dy > 0 else step)
                return True
            return False

        entry.connect("changed", _on_changed)
        entry.connect("activate", lambda *_: _commit_text(force=True))

        focus_ctrl = Gtk.EventControllerFocus()
        focus_ctrl.connect("leave", lambda *_: _commit_text(force=False))
        entry.add_controller(focus_ctrl)

        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", _on_key)
        entry.add_controller(key_ctrl)

        scroll_ctrl = Gtk.EventControllerScroll(flags=Gtk.EventControllerScrollFlags.VERTICAL)
        scroll_ctrl.connect("scroll", _on_scroll)
        entry.add_controller(scroll_ctrl)

        r._commit_text = _commit_text
    else:
        val = Gtk.Label(label=str(lo))
        val.set_width_chars(5)
        val.set_xalign(1)
        val.add_css_class("numeric")
        r.add_suffix(val)
        r.value_label = val
        r.value_entry = None

    def cb(s):
        v = _snap(s.get_value())
        r._last_val = v
        r._dirty_text = False
        was_blk = r._blk
        r._blk = True
        if r.value_label is not None:
            r.value_label.set_text(str(v))
        elif r.value_entry is not None:
            r.value_entry.set_text(str(v))
        r._blk = was_blk
        if not r._blk and on_change:
            on_change(v)

    sc.connect("value-changed", cb)
    return r


def set_scale(row, value):
    row._blk = True
    row._dirty_text = False
    v = int(value)
    row._last_val = v
    row.scale.set_value(v)
    if getattr(row, "value_label", None) is not None:
        row.value_label.set_text(str(v))
    if getattr(row, "value_entry", None) is not None:
        row.value_entry.set_text(str(v))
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
    """Quadrado de cor com suporte opcional a canal alfa."""

    def __init__(self, w=36, h=36, rgb=(255, 0, 0), alpha=1.0):
        super().__init__()
        self.rgb = tuple(rgb)
        self.alpha = float(alpha)
        self.set_content_width(w)
        self.set_content_height(h)
        self.add_css_class("swatch")
        self.set_valign(Gtk.Align.CENTER)
        self.set_draw_func(self._draw)

    def set_rgb(self, rgb, alpha=None):
        self.rgb = tuple(rgb)
        if alpha is not None:
            self.alpha = max(0.0, min(1.0, float(alpha)))
        self.queue_draw()

    def _draw(self, area, cr, w, h):
        if self.alpha < 0.999:
            sq = 6
            for row in range(0, h, sq):
                for col in range(0, w, sq):
                    v = 0.28 if ((row // sq + col // sq) & 1) == 0 else 0.18
                    cr.set_source_rgb(v, v, v + 0.03)
                    cr.rectangle(col, row, sq, sq)
                    cr.fill()
        r, g, b = self.rgb
        cr.set_source_rgba(r / 255, g / 255, b / 255, self.alpha)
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
    """Seletor de cores RGBA/HSV de nível estúdio com gradiente 2D, matiz, alfa, HEX/RGBA e paleta."""

    SV_W, SV_H = 394, 184
    HUE_W, HUE_H = 394, 18
    ALPHA_W, ALPHA_H = 394, 18

    def __init__(self, parent, initial_rgb, on_apply):
        super().__init__(transient_for=parent, modal=True, resizable=False, default_width=430)
        self.on_apply = on_apply
        self._syncing = False
        self._rgba_mode = False
        self._copy_timers = {}
        self._copy_anims = {}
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

        # ---- 3. Barra de Alfa / Intensidade (opcional, visível no modo RGBA)
        self.alpha_area = Gtk.DrawingArea()
        self.alpha_area.set_content_width(self.ALPHA_W)
        self.alpha_area.set_content_height(self.ALPHA_H)
        self.alpha_area.set_draw_func(self._draw_alpha)
        self.alpha_area.set_cursor(Gdk.Cursor.new_from_name("pointer"))
        self.alpha_area.set_tooltip_text(tr("color.alpha_tip"))
        self._attach_drag(self.alpha_area, self._alpha_pick)
        self.alpha_bar_rev = Gtk.Revealer()
        self.alpha_bar_rev.set_transition_type(Gtk.RevealerTransitionType.SLIDE_DOWN)
        self.alpha_bar_rev.set_transition_duration(180)
        self.alpha_bar_rev.set_reveal_child(False)
        self.alpha_bar_rev.set_child(self.alpha_area)
        body.append(self.alpha_bar_rev)

        # ---- 4. Card unificado de Prévia + Leituras + Alternador RGB/RGBA + Copiar animado
        pcard = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        pcard.add_css_class("color-preview-bar")

        top_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.preview = Swatch(44, 44, self.rgb, self._effective_alpha())
        top_row.append(self.preview)

        readout_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        readout_col.set_valign(Gtk.Align.CENTER)
        readout_col.set_hexpand(True)
        self.pv_hex = Gtk.Label(label="", xalign=0)
        self.pv_hex.add_css_class("color-preview-hex")
        self.pv_rgba = Gtk.Label(label="", xalign=0)
        self.pv_rgba.add_css_class("color-preview-rgba")
        readout_col.append(self.pv_hex)
        readout_col.append(self.pv_rgba)
        top_row.append(readout_col)

        mode_seg = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        mode_seg.add_css_class("linked")
        mode_seg.add_css_class("color-mode-seg")
        mode_seg.set_valign(Gtk.Align.CENTER)
        self.btn_mode_rgb = Gtk.ToggleButton(label=tr("color.mode.rgb"))
        self.btn_mode_rgba = Gtk.ToggleButton(label=tr("color.mode.rgba"))
        self.btn_mode_rgba.set_group(self.btn_mode_rgb)
        self.btn_mode_rgb.set_active(True)
        self.btn_mode_rgba.connect("toggled", lambda b: self._set_rgba_mode(b.get_active()))
        mode_seg.append(self.btn_mode_rgb)
        mode_seg.append(self.btn_mode_rgba)
        top_row.append(mode_seg)
        pcard.append(top_row)

        copy_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        copy_row.add_css_class("color-copy-row")
        copy_row.set_homogeneous(True)
        self.copy_btns = {}
        for kind, lbl_key in (("hex", "color.copy_hex"), ("rgb", "color.copy_rgb")):
            cb = Gtk.Button()
            cb.add_css_class("copy-btn")
            st = Gtk.Stack()
            st.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
            st.set_transition_duration(160)
            st.set_hhomogeneous(True)

            idle_box = Gtk.Box(spacing=6)
            idle_box.set_halign(Gtk.Align.CENTER)
            idle_ico = Gtk.Image.new_from_icon_name("edit-copy-symbolic")
            idle_ico.set_pixel_size(13)
            idle_lbl = Gtk.Label(label=tr(lbl_key))
            idle_box.append(idle_ico)
            idle_box.append(idle_lbl)
            st.add_named(idle_box, "idle")

            ok_box = Gtk.Box(spacing=6)
            ok_box.set_halign(Gtk.Align.CENTER)
            ok_ico = Gtk.Image.new_from_icon_name("object-select-symbolic")
            ok_ico.set_pixel_size(13)
            ok_lbl = Gtk.Label(label=tr("color.copied"))
            ok_box.append(ok_ico)
            ok_box.append(ok_lbl)
            st.add_named(ok_box, "ok")

            st.set_visible_child_name("idle")
            cb.set_child(st)
            cb.connect("clicked", lambda *_b, k=kind: self._copy_value(k))
            copy_row.append(cb)
            self.copy_btns[kind] = (cb, st, idle_lbl)
        pcard.append(copy_row)
        body.append(pcard)

        # ---- 5. Grade espaçosa de 2 linhas (HEX + A% opcional na linha 1; R / G / B na linha 2)
        row1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        hex_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        hex_col.set_hexpand(True)
        lbl_hex = Gtk.Label(label=tr("color.hex"), xalign=0)
        lbl_hex.add_css_class("color-field-label")
        self.hex_entry = Gtk.Entry()
        self.hex_entry.set_max_length(9)
        self.hex_entry.set_width_chars(10)
        self.hex_entry.add_css_class("color-hex-entry")
        self.hex_entry.connect("changed", self._on_hex_changed)
        self.hex_entry.connect("activate", self._apply)
        hex_col.append(lbl_hex)
        hex_col.append(self.hex_entry)
        row1.append(hex_col)

        a_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        a_lbl = Gtk.Label(label=tr("color.alpha"), xalign=0)
        a_lbl.add_css_class("color-field-label")
        self.alpha_spin = Gtk.SpinButton.new_with_range(0, 100, 5)
        self.alpha_spin.set_numeric(True)
        self.alpha_spin.set_width_chars(4)
        self.alpha_spin.add_css_class("color-spin")
        self.alpha_spin.connect("value-changed", self._on_alpha_spin_changed)
        a_col.append(a_lbl)
        a_col.append(self.alpha_spin)
        self.alpha_spin_rev = Gtk.Revealer()
        self.alpha_spin_rev.set_transition_type(Gtk.RevealerTransitionType.SLIDE_LEFT)
        self.alpha_spin_rev.set_transition_duration(160)
        self.alpha_spin_rev.set_reveal_child(False)
        self.alpha_spin_rev.set_child(a_col)
        row1.append(self.alpha_spin_rev)
        body.append(row1)

        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row2.set_homogeneous(True)
        self.rgb_spins = {}
        for comp in ("R", "G", "B"):
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            lbl = Gtk.Label(label=comp, xalign=0)
            lbl.add_css_class("color-field-label")
            sp = Gtk.SpinButton.new_with_range(0, 255, 1)
            sp.set_numeric(True)
            sp.set_width_chars(4)
            sp.add_css_class("color-spin")
            sp.connect("value-changed", self._on_spin_changed)
            col.append(lbl)
            col.append(sp)
            row2.append(col)
            self.rgb_spins[comp] = sp
        body.append(row2)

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
            b.set_child(Swatch(34, 22, rgb_p))
            b.connect("clicked", lambda _b, c=rgb_p: self._pick_preset(c))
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
        for tid in list(self._copy_timers.values()):
            GLib.source_remove(tid)
        self._copy_timers.clear()
        for anim in list(self._copy_anims.values()):
            anim.skip()
        self._copy_anims.clear()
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

    def _pick_preset(self, rgb):
        if self.alpha <= 0.001:
            self.alpha = 1.0
        self._set_rgb(rgb)

    def _set_rgb(self, rgb):
        r, g, b = [max(0, min(255, int(c))) for c in rgb]
        self.rgb = (r, g, b)
        h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        if s > 0.001:
            self.h = h
        self.s, self.v = s, v
        self._refresh_controls()

    def _effective_alpha(self) -> float:
        return self.alpha if self._rgba_mode else 1.0

    def _set_rgba_mode(self, on: bool):
        on = bool(on)
        if on == self._rgba_mode:
            return
        self._rgba_mode = on
        self.alpha_bar_rev.set_reveal_child(on)
        self.alpha_spin_rev.set_reveal_child(on)
        _, _, rgb_lbl = self.copy_btns["rgb"]
        rgb_lbl.set_text(tr("color.copy_rgba" if on else "color.copy_rgb"))
        self._refresh_controls()

    def _hex_text(self):
        base = f"#{self.rgb[0]:02X}{self.rgb[1]:02X}{self.rgb[2]:02X}"
        if self._rgba_mode and self.alpha < 0.999:
            return base + f"{round(self.alpha * 255):02X}"
        return base

    def _rgb_text(self):
        if self._rgba_mode:
            return f"rgba({self.rgb[0]}, {self.rgb[1]}, {self.rgb[2]}, {self.alpha:.2f})"
        return f"rgb({self.rgb[0]}, {self.rgb[1]}, {self.rgb[2]})"

    def _copy_value(self, kind):
        txt = self._hex_text() if kind == "hex" else self._rgb_text()
        disp = Gdk.Display.get_default()
        if disp is not None:
            disp.get_clipboard().set(txt)
        cb, st, _ = self.copy_btns[kind]
        st.set_visible_child_name("ok")
        cb.add_css_class("copy-ok")
        prev_anim = self._copy_anims.pop(kind, None)
        if prev_anim is not None:
            prev_anim.skip()
        target = Adw.PropertyAnimationTarget.new(cb, "opacity")
        anim = Adw.TimedAnimation.new(cb, 0.72, 1.0, 160, target)
        anim.set_easing(Adw.Easing.EASE_OUT_CUBIC)
        anim.connect("done", lambda *_, k=kind, a=anim: self._copy_anims.pop(k, None) if self._copy_anims.get(k) is a else None)
        self._copy_anims[kind] = anim
        anim.play()
        if kind in self._copy_timers:
            GLib.source_remove(self._copy_timers[kind])
        self._copy_timers[kind] = GLib.timeout_add(1350, lambda k=kind: self._reset_copy(k))

    def _reset_copy(self, kind):
        self._copy_timers.pop(kind, None)
        if kind in self.copy_btns:
            cb, st, _ = self.copy_btns[kind]
            st.set_visible_child_name("idle")
            cb.remove_css_class("copy-ok")
        return False

    def _refresh_controls(self, skip_hex=False):
        self._syncing = True
        try:
            eff_alpha = self._effective_alpha()
            self.preview.set_rgb(self.rgb, eff_alpha)
            htxt = self._hex_text()
            self.pv_hex.set_text(htxt)
            self.pv_rgba.set_text(self._rgb_text())
            if not skip_hex:
                self.hex_entry.set_text(htxt)
            for comp, val in zip(("R", "G", "B"), self.rgb):
                self.rgb_spins[comp].set_value(val)
            self.alpha_spin.set_value(round(self.alpha * 100))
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
        if len(txt) in (6, 8):
            try:
                rgb = (int(txt[0:2], 16), int(txt[2:4], 16), int(txt[4:6], 16))
                if len(txt) == 8:
                    self.alpha = int(txt[6:8], 16) / 255.0
            except ValueError:
                return
            if len(txt) == 8 and not self._rgba_mode:
                self.btn_mode_rgba.set_active(True)
            r, g, b = rgb
            self.rgb = rgb
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if s > 0.001:
                self.h = h
            self.s, self.v = s, v
            self._refresh_controls(skip_hex=True)

    def _apply(self, *_):
        cb = self.on_apply
        eff_alpha = self._effective_alpha()
        out_rgb = tuple(max(0, min(255, round(c * eff_alpha))) for c in self.rgb)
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
        self.icon.set_content_width(34)
        self.icon.set_content_height(18)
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
        if 2800 <= mv <= 4500:
            tip = tr("batt.tooltip", pct=pct, v=i18n.format_voltage(mv))
        else:
            tip = tr("batt.tooltip_novolt", pct=pct)
        if charging:
            tip += tr("batt.full_suffix" if pct >= 100 else "batt.charging_suffix")
        self.set_tooltip_text(tip)
        self.icon.queue_draw()

    def set_unknown(self, text="—"):
        self.pct = None
        self.charging = False
        self.lb.set_text(text)
        self.set_tooltip_text("")
        self.icon.queue_draw()

    def _draw(self, area, cr, w, h):
        # Estilo 03 — Médio Proporcional (34x18 px): corpo arredondado + polo positivo à direita
        bx, by = 1.2, 1.8
        bw = w - 5.6
        bh = h - 3.6
        br = 2.9

        cr.set_line_width(1.45)
        cr.set_source_rgba(0.78, 0.79, 0.84, 0.94)
        _rounded_rect(cr, bx, by, bw, bh, br)
        cr.stroke()

        # Polo positivo arredondado
        cap_x = bx + bw + 1.2
        cap_h = max(4.2, bh * 0.40)
        cap_y = (h - cap_h) * 0.5
        _rounded_rect(cr, cap_x, cap_y, 2.2, cap_h, 0.9)
        cr.fill()

        if self.pct is None:
            return

        # Preenchimento interno pela cor padrão do nível de carga
        inset = 2.4
        ix = bx + inset
        iy = by + inset
        max_fw = max(0.0, bw - inset * 2.0)
        ih = max(2.0, bh - inset * 2.0)
        pct_clamped = max(0.0, min(100.0, float(self.pct)))
        if pct_clamped > 0:
            fw = max(2.4, max_fw * pct_clamped / 100.0)
            if pct_clamped > 40:
                cr.set_source_rgb(0.25, 0.83, 0.48)
            elif pct_clamped > 15:
                cr.set_source_rgb(1.0, 0.76, 0.28)
            else:
                cr.set_source_rgb(1.0, 0.23, 0.21)
            _rounded_rect(cr, ix, iy, fw, ih, min(1.6, fw * 0.45))
            cr.fill()

        if self.charging:
            # Raio interno (9.5 x 6.2 px) centralizado dentro do corpo da bateria
            cx = bx + bw * 0.50
            cy = h * 0.50
            bolt = (
                (cx + 6.2 * 0.14, cy - 9.5 * 0.50),
                (cx - 6.2 * 0.48, cy + 9.5 * 0.04),
                (cx - 6.2 * 0.03, cy + 9.5 * 0.04),
                (cx - 6.2 * 0.14, cy + 9.5 * 0.50),
                (cx + 6.2 * 0.48, cy - 9.5 * 0.04),
                (cx + 6.2 * 0.03, cy - 9.5 * 0.04),
            )
            cr.save()
            cr.set_line_join(cairo.LINE_JOIN_ROUND)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(*bolt[0])
            for pt in bolt[1:]:
                cr.line_to(*pt)
            cr.close_path()
            cr.set_line_width(1.35)
            cr.set_source_rgba(0.08, 0.08, 0.11, 0.72)
            cr.stroke_preserve()
            cr.set_source_rgb(1.0, 1.0, 1.0)
            cr.fill()
            cr.restore()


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
        self.bar = Swatch(36, 5)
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

        top_tags = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        tag = Gtk.Label(label=tr("buttons.layout_tag"), xalign=0)
        tag.add_css_class("layout-tag")
        tag.set_hexpand(True)
        model_lbl = Gtk.Label(label=MODEL_DISPLAY, xalign=1)
        model_lbl.add_css_class("mouse-model-tag")
        model_lbl.set_ellipsize(Pango.EllipsizeMode.END)
        top_tags.append(tag)
        top_tags.append(model_lbl)
        self.append(top_tags)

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

        # Cabeçalho do botão ativo (sem repetir o nome/função fora do card)
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        footer.add_css_class("mouse-footer")
        self.footer_num = Gtk.Label(label="1")
        self.footer_num.add_css_class("mouse-footer-num")
        self.footer_num.set_halign(Gtk.Align.CENTER)
        self.footer_num.set_valign(Gtk.Align.CENTER)
        self.footer_num.set_size_request(26, 26)
        self.footer_name = Gtk.Label(label="", xalign=0)
        self.footer_name.add_css_class("mouse-footer-name")
        self.footer_name.set_hexpand(True)
        self.footer_name.set_ellipsize(3)  # Pango.EllipsizeMode.END
        footer.append(self.footer_num)
        footer.append(self.footer_name)
        self.append(footer)
        self._editor_slot = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self._editor_slot.add_css_class("mouse-editor-slot")
        self._editor_slot.set_visible(False)
        self.append(self._editor_slot)
        self._sync_footer()

    def add_editor(self, widget):
        self._editor_slot.append(widget)
        self._editor_slot.set_visible(True)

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

    def _sync_footer(self):
        match = next((p for p in self.buttons if p[1] == self.sel), None)
        if match:
            self.footer_num.set_text(str(match[0]))
            self.footer_name.set_text(match[4])

    def set_selected(self, idx):
        changed = idx != self.sel
        self.sel = idx
        self._sync_footer()
        if changed:
            self.area.queue_draw()

    def _draw(self, _area, cr, w, h):
        cr.save()
        cr.scale(self._scale, self._scale)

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
        self._last_tick = 0.0
        self._finish_start = 0.0
        self._finish_dur = 0.0
        self._finish_from = 0.0
        self._complete_start = 0.0
        self._complete_t = 0.0
        self._on_finish = None
        self.set_draw_func(self._draw)

    def is_finishing(self) -> bool:
        return self._on_finish is not None

    def set_state(self, state):
        if state != "reading":
            self._cancel_finish()
        self.state = state
        if state != "reading":
            self._target = self._prog = self._complete_t = 0.0
        self.set_running(state in ("searching", "reading", "waking", "asleep"))
        self.queue_draw()

    def _cancel_finish(self):
        self._on_finish = None
        self._finish_start = 0.0
        self._complete_start = 0.0
        self._complete_t = 0.0

    def finish_reading(self, on_done):
        """Completa o anel até 100% com ease-out suave, pulsa brevemente e chama on_done."""
        self._cancel_finish()
        self.state = "reading"
        self._target = 1.0
        now = time.monotonic()
        self._on_finish = on_done
        self._finish_from = max(0.0, min(1.0, self._prog))
        if self._finish_from >= 0.9995:
            self._prog = 1.0
            self._finish_start = 0.0
            self._complete_start = now
            self._complete_t = 0.0
        else:
            self._finish_start = now
            self._finish_dur = max(0.10, min(0.22, (1.0 - self._finish_from) * 1.8))
            self._complete_start = 0.0
            self._complete_t = 0.0
        self.set_running(True)
        self.queue_draw()

    def set_progress(self, fraction):
        self._target = max(0.0, min(1.0, float(fraction)))
        self.queue_draw()

    def set_running(self, on):
        if not on:
            self._cancel_finish()
        if on:
            self._last_tick = time.monotonic()
            if not self._timer:
                self._timer = GLib.timeout_add(16, self._tick)
        elif self._timer:
            GLib.source_remove(self._timer)
            self._timer = 0

    def _tick(self):
        now = time.monotonic()
        dt = 0.016 if self._last_tick <= 0.0 else min(0.05, max(0.004, now - self._last_tick))
        self._last_tick = now
        self._phase = (self._phase + dt * 0.75) % 1000.0
        if self.state == "reading":
            if self._on_finish is not None:
                if self._finish_start > 0.0:
                    u = min(1.0, (now - self._finish_start) / self._finish_dur)
                    eased = 1.0 - (1.0 - u) ** 3
                    self._prog = self._finish_from + (1.0 - self._finish_from) * eased
                    if u >= 1.0:
                        self._prog = 1.0
                        self._finish_start = 0.0
                        self._complete_start = now
                        self._complete_t = 0.0
                elif self._complete_start > 0.0:
                    self._complete_t = min(1.0, (now - self._complete_start) / 0.18)
                    if self._complete_t >= 1.0:
                        cb = self._on_finish
                        self._cancel_finish()
                        self.queue_draw()
                        if cb is not None:
                            cb()
                        return False
            else:
                # Rastreamento suave independente de FPS durante a leitura real
                k = 1.0 - math.exp(-dt * 14.0)
                diff = self._target - self._prog
                if abs(diff) < 0.0015:
                    self._prog = self._target
                else:
                    self._prog += diff * k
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

        glow = math.sin(self._complete_t * math.pi) if self.state == "reading" and self._complete_t > 0.0 else 0.0

        # 3. Aro interno sutil
        cr.set_line_width(1.0)
        cr.new_sub_path()
        cr.arc(cx, cy, 47.5, 0, math.tau)
        cr.set_source_rgba(
            0.32 + 0.35 * glow,
            0.32 + 0.14 * glow,
            0.38 + 0.14 * glow,
            0.35 + 0.25 * glow,
        )
        cr.stroke()

        if self.state == "reading":
            p = max(0.0, min(1.0, self._prog))
            a0 = -math.pi / 2
            a1 = a0 + p * math.tau
            if p > 0.005:
                cr.set_line_width(8.0 + 3.0 * glow)
                cr.new_sub_path()
                cr.arc(cx, cy, R, a0, a1)
                cr.set_source_rgba(1.0, 0.12, 0.1, 0.16 + 0.14 * glow)
                cr.stroke()
                cr.set_line_width(3.8)
                cr.new_sub_path()
                cr.arc(cx, cy, R, a0, a1)
                cr.set_source_rgb(1.0, 0.12 + 0.12 * glow, 0.1 + 0.10 * glow)
                cr.stroke()
                tip_alpha = max(0.0, min(1.0, (1.0 - p) / 0.06)) if p > 0.94 else 1.0
                if tip_alpha > 0.01:
                    tx, ty = cx + math.cos(a1) * R, cy + math.sin(a1) * R
                    cr.new_sub_path()
                    cr.arc(tx, ty, 3.2, 0, math.tau)
                    cr.set_source_rgba(1.0, 0.65, 0.63, tip_alpha)
                    cr.fill()
            pct_val = 100 if p >= 0.9995 else min(99, int(math.floor(p * 100.0 + 1e-6)))
            pct = f"{pct_val}%"
            cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(25)
            ext = cr.text_extents(pct)
            cr.set_source_rgb(0.96, 0.96, 0.98)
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

        elif self.state in ("waking", "asleep"):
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


class MacroGlyph(Gtk.DrawingArea):
    """Emblema vetorial minimalista de macro/teclas (independente de tema de ícones)."""

    def __init__(self, size=56):
        super().__init__()
        self._size = int(size)
        self.set_content_width(self._size)
        self.set_content_height(self._size)
        self.set_halign(Gtk.Align.CENTER)
        self.set_valign(Gtk.Align.CENTER)
        self.set_draw_func(self._draw)

    def _draw(self, _area, cr, w, h):
        s = min(w, h)
        ox = (w - s) / 2.0
        oy = (h - s) / 2.0
        cr.save()
        cr.translate(ox, oy)

        # Fundo circular/arredondado escuro com borda sutil
        pad = 2.0
        box_s = s - 2 * pad
        r = box_s * 0.26
        _rounded_rect(cr, pad, pad, box_s, box_s, r)
        cr.set_source_rgba(0.16, 0.16, 0.21, 0.95)
        cr.fill_preserve()
        cr.set_line_width(1.2)
        cr.set_source_rgba(1.0, 1.0, 1.0, 0.10)
        cr.stroke()

        # Brilho sutil vermelho no topo esquerdo
        glow = cairo.RadialGradient(s * 0.34, s * 0.34, 1.0, s * 0.5, s * 0.5, s * 0.52)
        glow.add_color_stop_rgba(0.0, 1.0, 0.08, 0.06, 0.16)
        glow.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.0)
        _rounded_rect(cr, pad, pad, box_s, box_s, r)
        cr.set_source(glow)
        cr.fill()

        # Três teclas vetoriais estilizadas (linha superior de 2 teclas + barra inferior)
        kw = s * 0.24
        kh = s * 0.22
        gap = s * 0.07
        top_y = s * 0.25
        left_x = s * 0.5 - kw - gap * 0.5
        right_x = s * 0.5 + gap * 0.5
        kr = max(2.0, s * 0.06)

        # Tecla 1 (vermelho acento Redragon)
        _rounded_rect(cr, left_x, top_y, kw, kh, kr)
        cr.set_source_rgba(1.0, 0.10, 0.08, 0.22)
        cr.fill_preserve()
        cr.set_line_width(max(1.2, s * 0.03))
        cr.set_source_rgba(1.0, 0.24, 0.22, 0.92)
        cr.stroke()

        # Tecla 2
        _rounded_rect(cr, right_x, top_y, kw, kh, kr)
        cr.set_source_rgba(0.24, 0.24, 0.30, 0.90)
        cr.fill_preserve()
        cr.set_source_rgba(0.84, 0.84, 0.90, 0.55)
        cr.stroke()

        # Tecla inferior (barra larga)
        bw = kw * 2 + gap
        bh = s * 0.20
        bot_y = top_y + kh + gap
        _rounded_rect(cr, left_x, bot_y, bw, bh, kr)
        cr.set_source_rgba(0.22, 0.22, 0.28, 0.90)
        cr.fill_preserve()
        cr.set_source_rgba(0.84, 0.84, 0.90, 0.45)
        cr.stroke()

        # Detalhe interno da barra + ponto indicador
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_width(max(1.3, s * 0.032))
        cr.set_source_rgba(0.92, 0.92, 0.96, 0.55)
        cr.move_to(left_x + bw * 0.26, bot_y + bh * 0.5)
        cr.line_to(left_x + bw * 0.74, bot_y + bh * 0.5)
        cr.stroke()

        cr.restore()


class MacroEmptyGlyph(Gtk.DrawingArea):
    """Emblema vetorial minimalista para a lista lateral vazia de macros (distinto do MacroGlyph)."""

    def __init__(self, size=44):
        super().__init__()
        self._size = int(size)
        self.set_content_width(self._size)
        self.set_content_height(self._size)
        self.set_halign(Gtk.Align.CENTER)
        self.set_valign(Gtk.Align.CENTER)
        self.set_draw_func(self._draw)

    def _draw(self, _area, cr, w, h):
        s = min(w, h)
        ox = (w - s) / 2.0
        oy = (h - s) / 2.0
        cr.save()
        cr.translate(ox, oy)

        pad = 2.0
        box_s = s - 2 * pad
        r = box_s * 0.24
        _rounded_rect(cr, pad, pad, box_s, box_s, r)
        cr.set_source_rgba(0.16, 0.16, 0.21, 0.88)
        cr.fill_preserve()
        cr.set_line_width(1.1)
        cr.set_source_rgba(1.0, 1.0, 1.0, 0.09)
        cr.stroke()

        # Três linhas discretas representando slots de lista vazios
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        lx0 = s * 0.27
        for idx, (yf, lw) in enumerate(((0.34, 0.44), (0.50, 0.36), (0.66, 0.26))):
            yc = s * yf
            cr.new_sub_path()
            cr.arc(s * 0.20, yc, max(1.1, s * 0.032), 0, math.tau)
            cr.set_source_rgba(0.75, 0.75, 0.84, 0.35 if idx > 0 else 0.55)
            cr.fill()
            cr.set_line_width(max(1.4, s * 0.048))
            cr.set_source_rgba(0.75, 0.75, 0.84, 0.28 if idx > 0 else 0.42)
            cr.move_to(lx0, yc)
            cr.line_to(lx0 + s * lw, yc)
            cr.stroke()

        # Distintivo circular '+' em destaque Redragon no canto inferior direito
        bx, by, br = s * 0.74, s * 0.74, s * 0.18
        cr.new_sub_path()
        cr.arc(bx, by, br + 1.5, 0, math.tau)
        cr.set_source_rgba(0.08, 0.08, 0.10, 0.85)
        cr.fill()
        cr.new_sub_path()
        cr.arc(bx, by, br, 0, math.tau)
        cr.set_source_rgba(1.0, 0.12, 0.09, 0.92)
        cr.fill()

        cr.set_line_width(max(1.4, s * 0.045))
        cr.set_source_rgb(1.0, 1.0, 1.0)
        arm = br * 0.48
        cr.move_to(bx - arm, by)
        cr.line_to(bx + arm, by)
        cr.move_to(bx, by - arm)
        cr.line_to(bx, by + arm)
        cr.stroke()

        cr.restore()


class BluetoothGlyph(Gtk.DrawingArea):
    """Emblema vetorial para o estado conectado via Bluetooth 5.1."""

    def __init__(self, size=64):
        super().__init__()
        self._size = int(size)
        self.set_content_width(self._size)
        self.set_content_height(self._size)
        self.set_halign(Gtk.Align.CENTER)
        self.set_valign(Gtk.Align.CENTER)
        self.set_draw_func(self._draw)

    def _draw(self, _area, cr, w, h):
        s = min(w, h)
        ox = (w - s) / 2.0
        oy = (h - s) / 2.0
        cr.save()
        cr.translate(ox, oy)

        pad = 2.0
        box_s = s - 2 * pad
        r = box_s * 0.26
        _rounded_rect(cr, pad, pad, box_s, box_s, r)
        cr.set_source_rgba(0.15, 0.16, 0.22, 0.95)
        cr.fill_preserve()
        cr.set_line_width(1.2)
        cr.set_source_rgba(0.38, 0.58, 1.0, 0.28)
        cr.stroke()

        glow = cairo.RadialGradient(s * 0.5, s * 0.45, 2.0, s * 0.5, s * 0.5, s * 0.52)
        glow.add_color_stop_rgba(0.0, 0.23, 0.51, 0.96, 0.26)
        glow.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.0)
        _rounded_rect(cr, pad, pad, box_s, box_s, r)
        cr.set_source(glow)
        cr.fill()

        # Runa vetorial Bluetooth centralizada
        cx, cy = s * 0.50, s * 0.50
        dx = s * 0.16
        dy = s * 0.27
        my = s * 0.135
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_line_width(max(2.0, s * 0.055))
        cr.set_source_rgb(0.45, 0.69, 1.0)
        cr.move_to(cx - dx * 0.85, cy - my)
        cr.line_to(cx + dx, cy + my)
        cr.line_to(cx, cy + dy)
        cr.line_to(cx, cy - dy)
        cr.line_to(cx + dx, cy - my)
        cr.line_to(cx - dx * 0.85, cy + my)
        cr.stroke()

        cr.restore()


def make_bluetooth_notice(on_open_settings=None):
    """Cartão central explicando modo somente leitura via Bluetooth 5.1."""
    outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    outer.set_valign(Gtk.Align.CENTER)
    outer.set_halign(Gtk.Align.CENTER)
    outer.set_vexpand(True)
    outer.set_hexpand(True)

    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
    card.add_css_class("studio-card")
    card.set_valign(Gtk.Align.CENTER)
    card.set_halign(Gtk.Align.CENTER)
    for side in ("top", "bottom", "start", "end"):
        getattr(card, f"set_margin_{side}")(24)

    glyph = BluetoothGlyph(64)
    title = Gtk.Label(label=tr("bt.notice.title"))
    title.add_css_class("title-2")
    body = Gtk.Label(label=tr("bt.notice.body"))
    body.add_css_class("dim")
    body.set_wrap(True)
    body.set_max_width_chars(52)
    body.set_justify(Gtk.Justification.CENTER)

    card.append(glyph)
    card.append(title)
    card.append(body)

    if on_open_settings is not None:
        btn = Gtk.Button(label=tr("bt.notice.open_settings"))
        btn.add_css_class("suggested-action")
        btn.add_css_class("pill")
        btn.set_halign(Gtk.Align.CENTER)
        btn.connect("clicked", lambda *_: on_open_settings())
        card.append(btn)

    outer.append(card)
    return outer


class FloatingNotice(Gtk.Revealer):
    """Notificação flutuante discreta no canto inferior direito com autodesaparecimento."""

    def __init__(self):
        super().__init__()
        self.set_transition_type(Gtk.RevealerTransitionType.SLIDE_UP)
        self.set_transition_duration(220)
        self.set_reveal_child(False)
        self.set_can_target(False)
        self.set_halign(Gtk.Align.END)
        self.set_valign(Gtk.Align.END)
        self.set_margin_end(20)
        self.set_margin_bottom(20)

        self._timer = 0
        self._remaining_ms = 0
        self._started_us = 0
        self._hovered = False
        self._on_action = None

        self.card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.card.add_css_class("floating-notice")
        self.card.set_size_request(310, -1)

        head = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.ico_box = Gtk.Box()
        self.ico_box.set_valign(Gtk.Align.CENTER)
        self.title_lbl = Gtk.Label(label="", xalign=0)
        self.title_lbl.add_css_class("floating-notice-title")
        self.title_lbl.set_hexpand(True)
        self.title_lbl.set_ellipsize(Pango.EllipsizeMode.END)

        close_btn = Gtk.Button.new_from_icon_name("window-close-symbolic")
        close_btn.add_css_class("flat")
        close_btn.add_css_class("circular")
        close_btn.set_valign(Gtk.Align.CENTER)
        close_btn.set_tooltip_text(tr("notice.close"))
        close_btn.connect("clicked", lambda *_: self.dismiss())
        self.close_btn = close_btn

        head.append(self.ico_box)
        head.append(self.title_lbl)
        head.append(close_btn)
        self.card.append(head)

        self.body_lbl = Gtk.Label(label="", xalign=0)
        self.body_lbl.add_css_class("floating-notice-body")
        self.body_lbl.set_wrap(True)
        self.body_lbl.set_max_width_chars(42)
        self.card.append(self.body_lbl)

        self.act_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.act_row.set_halign(Gtk.Align.END)
        self.act_btn = Gtk.Button(label="")
        self.act_btn.add_css_class("flat")
        self.act_btn.connect("clicked", self._trigger_action)
        self.act_row.append(self.act_btn)
        self.act_row.set_visible(False)
        self.card.append(self.act_row)

        motion = Gtk.EventControllerMotion()
        motion.connect("enter", self._on_enter)
        motion.connect("leave", self._on_leave)
        self.card.add_controller(motion)

        self.set_child(self.card)

    def _cancel_timer(self):
        if self._timer:
            GLib.source_remove(self._timer)
            self._timer = 0

    def _arm_timer(self, delay_ms):
        self._cancel_timer()
        if delay_ms <= 0:
            return
        self._remaining_ms = int(delay_ms)
        self._started_us = GLib.get_monotonic_time()
        if not self._hovered:
            self._timer = GLib.timeout_add(self._remaining_ms, self._on_timeout)

    def _on_enter(self, *_):
        self._hovered = True
        if self._timer:
            elapsed_ms = max(0, int((GLib.get_monotonic_time() - self._started_us) / 1000))
            self._remaining_ms = max(1200, self._remaining_ms - elapsed_ms)
            self._cancel_timer()

    def _on_leave(self, *_):
        self._hovered = False
        if self.get_reveal_child() and self._remaining_ms > 0:
            self._arm_timer(self._remaining_ms)

    def _on_timeout(self):
        self._timer = 0
        self._remaining_ms = 0
        self.dismiss()
        return False

    def _trigger_action(self, *_):
        cb = self._on_action
        self.dismiss()
        if cb is not None:
            cb()

    def show_notice(self, title, body, kind="bt", duration_ms=6500, action_label=None, on_action=None):
        while (c := self.ico_box.get_first_child()) is not None:
            self.ico_box.remove(c)
        if kind == "bt":
            self.ico_box.append(BluetoothGlyph(24))
        elif kind == "ok":
            self.ico_box.append(NoticeGlyph("ok", 24))
        else:
            self.ico_box.append(NoticeGlyph("warn", 24))

        for cls in ("notice-bt", "notice-warn", "notice-ok"):
            self.card.remove_css_class(cls)
        self.card.add_css_class(f"notice-{kind}" if kind in ("bt", "warn", "ok") else "notice-bt")

        self.close_btn.set_tooltip_text(tr("notice.close"))
        self.title_lbl.set_text(title)
        self.body_lbl.set_text(body)
        self._on_action = on_action
        if action_label and on_action is not None:
            self.act_btn.set_label(action_label)
            self.act_row.set_visible(True)
        else:
            self.act_row.set_visible(False)

        self.set_can_target(True)
        self.set_reveal_child(True)
        self._arm_timer(duration_ms)

    def dismiss(self):
        self._cancel_timer()
        self._remaining_ms = 0
        self.set_can_target(False)
        self.set_reveal_child(False)

    def cleanup(self):
        self._cancel_timer()


class NoticeGlyph(Gtk.DrawingArea):
    """Emblema vetorial independente de tema para avisos flutuantes (warn / ok)."""

    def __init__(self, kind="warn", size=24):
        super().__init__()
        self._kind = kind
        self._size = int(size)
        self.set_content_width(self._size)
        self.set_content_height(self._size)
        self.set_valign(Gtk.Align.CENTER)
        self.set_draw_func(self._draw)

    def _draw(self, _area, cr, w, h):
        s = min(w, h)
        ox = (w - s) / 2.0
        oy = (h - s) / 2.0
        cr.save()
        cr.translate(ox, oy)

        pad = 1.2
        box_s = s - 2 * pad
        r = box_s * 0.28
        _rounded_rect(cr, pad, pad, box_s, box_s, r)
        cr.set_source_rgba(0.15, 0.16, 0.21, 0.96)
        cr.fill_preserve()
        cr.set_line_width(1.1)
        if self._kind == "ok":
            cr.set_source_rgba(0.25, 0.83, 0.49, 0.45)
        else:
            cr.set_source_rgba(0.96, 0.62, 0.04, 0.45)
        cr.stroke()

        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_line_width(max(1.8, s * 0.085))
        if self._kind == "ok":
            cr.set_source_rgb(0.40, 0.90, 0.61)
            cr.move_to(s * 0.28, s * 0.52)
            cr.line_to(s * 0.44, s * 0.67)
            cr.line_to(s * 0.72, s * 0.35)
            cr.stroke()
        else:
            cr.set_source_rgb(1.0, 0.82, 0.42)
            cr.move_to(s * 0.50, s * 0.27)
            cr.line_to(s * 0.50, s * 0.55)
            cr.stroke()
            cr.new_sub_path()
            cr.arc(s * 0.50, s * 0.71, max(1.2, s * 0.055), 0, math.tau)
            cr.fill()

        cr.restore()


class ConnChip(Gtk.Button):
    """Indicador minimalista vetorial do modo de conexão no cabeçalho (ao lado da bateria)."""

    def __init__(self, on_click=None):
        super().__init__()
        self.add_css_class("flat")
        self.add_css_class("conn-chip")
        self.set_valign(Gtk.Align.CENTER)
        self.set_cursor_from_name("pointer")
        self.set_visible(False)
        self._mode = None
        self._has_staged = False
        self._dongle_standby = False
        self._on_click = on_click

        self.area = Gtk.DrawingArea()
        self.area.set_content_width(26)
        self.area.set_content_height(22)
        self.area.set_valign(Gtk.Align.CENTER)
        self.area.set_draw_func(self._draw)
        self.set_child(self.area)
        self.connect("clicked", lambda *_: self._on_click() if self._on_click else None)

    def update_state(self, state, conn_mode, has_flash, has_staged, dongle_present=False):
        self._has_staged = bool(has_staged)
        self._dongle_standby = bool(
            dongle_present and (
                (state in ("ready", "reading") and conn_mode == "usb")
                or state == "bluetooth"
            )
        )
        self.area.set_content_width(48 if self._dongle_standby else 26)
        if state == "bluetooth":
            self._mode = "bluetooth"
            if self._dongle_standby:
                if has_staged:
                    tip = f"{tr('chip.tip.bt_with_dongle')}  ·  {tr('pill.bt_queue')}\n{tr('chip.tip.click_queue')}"
                else:
                    tip = f"{tr('chip.tip.bt_with_dongle')}\n{tr('chip.tip.click_details')}"
            elif has_staged:
                tip = f"{tr('set.device.bluetooth_queue')}  ·  {tr('pill.bt_queue')}\n{tr('chip.tip.click_queue')}"
            elif has_flash:
                tip = f"{tr('set.device.bluetooth_queue')}\n{tr('chip.tip.click_details')}"
            else:
                tip = f"{tr('set.device.bluetooth')}\n{tr('chip.tip.click_details')}"
            self.set_tooltip_text(tip)
            self.set_visible(True)
        elif state == "asleep":
            self._mode = "asleep"
            self.set_tooltip_text(f"{tr('notice.asleep.title')}\n{tr('chip.tip.click_details')}")
            self.set_visible(True)
        elif state in ("ready", "reading") and conn_mode in ("usb", "dongle"):
            self._mode = conn_mode
            base = (
                tr("chip.tip.usb_with_dongle")
                if self._dongle_standby
                else tr("set.device.usb" if conn_mode == "usb" else "set.device.dongle")
            )
            sub = tr("chip.tip.reading") if state == "reading" else tr("chip.tip.click_device")
            self.set_tooltip_text(f"{base}\n{sub}")
            self.set_visible(True)
        else:
            self._mode = None
            self.set_tooltip_text(None)
            self.set_visible(False)
        self.area.queue_draw()

    def _draw_bluetooth(self, cr, bx, cy):
        # Runa vetorial Bluetooth nítida e proporcional à bateria
        dx = 4.4
        dy = 7.4
        my = 3.7
        cr.set_line_width(1.9)
        cr.set_source_rgb(0.45, 0.69, 1.0)
        cr.move_to(bx - dx * 0.85, cy - my)
        cr.line_to(bx + dx, cy + my)
        cr.line_to(bx, cy + dy)
        cr.line_to(bx, cy - dy)
        cr.line_to(bx + dx, cy - my)
        cr.line_to(bx - dx * 0.85, cy + my)
        cr.stroke()

    def _draw_dongle(self, cr, cx, cy, alpha=0.96, scale=1.0):
        # Sinal sem fio simétrico 2,4 GHz ((●))
        cr.set_source_rgba(0.77, 0.78, 0.82, alpha)
        cr.new_sub_path()
        cr.arc(cx, cy, 1.8 * scale, 0, math.tau)
        cr.fill()
        cr.set_line_width(1.65 * scale)
        for rad in (5.0 * scale, 8.4 * scale):
            cr.new_sub_path()
            cr.arc(cx, cy, rad, -0.35 * math.pi, 0.35 * math.pi)
            cr.stroke()
            cr.new_sub_path()
            cr.arc(cx, cy, rad, 0.65 * math.pi, 1.35 * math.pi)
            cr.stroke()

    def _draw_usb(self, cr, cx, cy, alpha=0.96):
        # Plugue USB vertical minimalista (~17 px de altura)
        cr.set_source_rgba(0.80, 0.82, 0.86, alpha)
        cr.set_line_width(1.6)
        # Ponta metálica superior + 2 pinos discretos
        cr.rectangle(cx - 3.2, cy - 8.4, 6.4, 4.2)
        cr.stroke()
        cr.new_sub_path()
        cr.arc(cx - 1.3, cy - 6.3, 0.75, 0, math.tau)
        cr.fill()
        cr.new_sub_path()
        cr.arc(cx + 1.3, cy - 6.3, 0.75, 0, math.tau)
        cr.fill()
        # Corpo arredondado do conector
        _rounded_rect(cr, cx - 4.8, cy - 4.2, 9.6, 7.6, 2.0)
        cr.stroke()
        # Colarinho inferior e haste do cabo
        _rounded_rect(cr, cx - 2.3, cy + 3.4, 4.6, 2.1, 0.8)
        cr.fill()
        cr.move_to(cx, cy + 5.5)
        cr.line_to(cx, cy + 8.6)
        cr.stroke()

    def _draw(self, _area, cr, w, h):
        cx, cy = w * 0.5, h * 0.5
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)

        if self._mode == "bluetooth":
            if self._dongle_standby:
                self._draw_bluetooth(cr, 10.5, cy)
                if self._has_staged:
                    dot_x, dot_y = 17.2, 4.4
                    cr.new_sub_path()
                    cr.arc(dot_x, dot_y, 3.1, 0, math.tau)
                    cr.set_source_rgba(0.05, 0.05, 0.07, 0.95)
                    cr.fill()
                    cr.new_sub_path()
                    cr.arc(dot_x, dot_y, 2.2, 0, math.tau)
                    cr.set_source_rgb(1.0, 0.76, 0.28)
                    cr.fill()
                cr.new_sub_path()
                cr.arc(21.5, cy, 1.05, 0, math.tau)
                cr.set_source_rgba(0.68, 0.70, 0.76, 0.45)
                cr.fill()
                self._draw_dongle(cr, 34.8, cy, alpha=0.62, scale=0.92)
            else:
                bx = cx - (1.4 if self._has_staged else 0.0)
                self._draw_bluetooth(cr, bx, cy)
                if self._has_staged:
                    dot_x, dot_y = w - 3.8, 3.8
                    cr.new_sub_path()
                    cr.arc(dot_x, dot_y, 3.6, 0, math.tau)
                    cr.set_source_rgba(0.05, 0.05, 0.07, 0.95)
                    cr.fill()
                    cr.new_sub_path()
                    cr.arc(dot_x, dot_y, 2.6, 0, math.tau)
                    cr.set_source_rgb(1.0, 0.76, 0.28)
                    cr.fill()

        elif self._mode == "dongle":
            self._draw_dongle(cr, cx, cy, alpha=0.96, scale=1.0)

        elif self._mode == "usb":
            if self._dongle_standby:
                self._draw_usb(cr, 10.5, cy, alpha=0.96)
                cr.new_sub_path()
                cr.arc(21.0, cy, 1.05, 0, math.tau)
                cr.set_source_rgba(0.68, 0.70, 0.76, 0.45)
                cr.fill()
                self._draw_dongle(cr, 34.5, cy, alpha=0.62, scale=0.92)
            else:
                self._draw_usb(cr, cx, cy, alpha=0.96)

        elif self._mode == "asleep":
            # Lua crescente preenchida (~13 px de diâmetro)
            cr.new_path()
            cr.arc(cx - 0.6, cy + 0.4, 6.3, 0.15 * math.pi, 1.45 * math.pi)
            cr.arc_negative(cx + 2.3, cy - 1.8, 4.9, 1.32 * math.pi, 0.08 * math.pi)
            cr.close_path()
            cr.set_source_rgba(0.72, 0.73, 0.78, 0.96)
            cr.fill()


class PrivacyToggleButton(Gtk.ToggleButton):
    """Botão vetorial minimalista (olho aberto/oculto) para mascarar identificadores na tela."""

    def __init__(self, hidden=False, on_toggle=None):
        super().__init__()
        self.add_css_class("flat")
        self.add_css_class("privacy-btn")
        self.set_valign(Gtk.Align.CENTER)
        self.set_cursor_from_name("pointer")
        self._on_toggle = on_toggle
        self._suppress = True

        self.area = Gtk.DrawingArea()
        self.area.set_content_width(20)
        self.area.set_content_height(18)
        self.area.set_valign(Gtk.Align.CENTER)
        self.area.set_draw_func(self._draw)
        self.set_child(self.area)

        self.set_active(bool(hidden))
        self._sync_tip()
        self._suppress = False
        self.connect("toggled", self._toggled)

    def _sync_tip(self):
        self.set_tooltip_text(tr("set.device.privacy_show" if self.get_active() else "set.device.privacy_hide"))

    def _toggled(self, *_):
        self._sync_tip()
        self.area.queue_draw()
        if not self._suppress and self._on_toggle is not None:
            self._on_toggle(self.get_active())

    def _draw(self, _area, cr, w, h):
        cx, cy = w * 0.5, h * 0.5
        hidden = self.get_active()
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_line_width(1.55)
        if hidden:
            cr.set_source_rgba(0.62, 0.63, 0.70, 0.92)
        else:
            cr.set_source_rgba(0.84, 0.85, 0.90, 0.96)

        # Contorno do olho (duas curvas simétricas)
        cr.move_to(cx - 7.6, cy)
        cr.curve_to(cx - 3.6, cy - 5.2, cx + 3.6, cy - 5.2, cx + 7.6, cy)
        cr.curve_to(cx + 3.6, cy + 5.2, cx - 3.6, cy + 5.2, cx - 7.6, cy)
        cr.close_path()
        cr.stroke()

        # Pupila central
        cr.new_sub_path()
        cr.arc(cx, cy, 2.25, 0, math.tau)
        if hidden:
            cr.stroke()
        else:
            cr.fill()

        # Traço diagonal quando oculto
        if hidden:
            cr.set_line_width(2.7)
            cr.set_source_rgba(0.08, 0.08, 0.11, 0.95)
            cr.move_to(cx - 6.4, cy + 5.8)
            cr.line_to(cx + 6.4, cy - 5.8)
            cr.stroke()

            cr.set_line_width(1.65)
            cr.set_source_rgba(0.95, 0.74, 0.34, 0.98)
            cr.move_to(cx - 6.4, cy + 5.8)
            cr.line_to(cx + 6.4, cy - 5.8)
            cr.stroke()

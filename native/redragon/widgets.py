"""Tema e componentes visuais (libadwaita + GTK4)."""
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

.battery-indicator {{ padding: 0 8px; }}
.wait-dim {{ opacity: .5; }}
.wait-model {{ letter-spacing: 2px; font-size: 12px; font-weight: 700; color: #9a9aa4; }}
.hint {{ color: #9a9aa4; font-size: 12px; }}
.hint-pill {{ background: alpha(#ffffff, .045); border: 1px solid alpha(#ffffff, .09);
    border-radius: 999px; padding: 6px 14px; margin-top: 4px; }}
.hint-pill image {{ color: #ff6a64; }}
.hint-pill label {{ color: #c8c8d2; font-size: 12px; font-weight: 500; }}
.keynum {{ border-radius: 999px; min-width: 28px; min-height: 28px; font-weight: 800;
    background: {RED}; color: #fff; }}
row.selected-key {{ background: alpha({RED}, .16); }}
row.selected-key .keynum {{ background: #fff; color: {RED}; }}

.stage {{ padding: 10px 6px; min-width: 78px; border-radius: 12px; }}
.stage:checked {{ background: alpha({RED}, .2); box-shadow: inset 0 0 0 2px {RED}; }}
.stage .dpi {{ font-weight: 800; font-size: 15px; }}
.stage .cur {{ font-size: 11px; color: #ff8a84; }}
.bigvalue {{ font-size: 22px; font-weight: 800; }}
.dim {{ color: #9a9aa4; }}
.battery-label {{ font-weight: 800; font-size: 14px; }}
.swatch {{ border-radius: 8px; border: 1px solid #3a3a42; }}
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
    r.set_model(Gtk.StringList.new(list(items)))
    r._blk = False
    if on_change:
        r.connect("notify::selected", _blocked(lambda w: on_change(w.get_selected())))
    return r


def set_combo(row, index, items=None):
    row._blk = True
    if items is not None:
        row.set_model(Gtk.StringList.new(list(items)))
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
    """Foto oficial do mouse (2Button/dev1.png) com marcadores vetoriais precisos para os 8 botões."""

    BADGE_R = 11.0
    HIT_R = 16.0

    def __init__(self, buttons, on_pick):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.buttons = list(buttons)
        self.on_pick = on_pick
        self.sel = self.buttons[0][1] if self.buttons else 0
        self.hover = None
        self._surf = cairo.ImageSurface.create_from_png(os.path.join(RES, "2Button/dev1.png"))
        w, h = self._surf.get_width(), self._surf.get_height()

        self.area = Gtk.DrawingArea()
        self.area.set_content_width(w)
        self.area.set_content_height(h)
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

        hint_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        hint_box.add_css_class("hint-pill")
        hint_box.set_halign(Gtk.Align.CENTER)
        hint_icon = Gtk.Image.new_from_icon_name("input-mouse-symbolic")
        hint_icon.set_pixel_size(14)
        hint_lbl = Gtk.Label(label=tr("buttons.hint"))
        hint_box.append(hint_icon)
        hint_box.append(hint_lbl)
        self.append(hint_box)

    def _hit(self, x, y):
        best, best_d = None, self.HIT_R * self.HIT_R
        for n, idx, cx, cy, name in self.buttons:
            d = (x - cx) ** 2 + (y - cy) ** 2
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

    def set_selected(self, idx):
        if idx != self.sel:
            self.sel = idx
            self.area.queue_draw()

    def _draw(self, _area, cr, w, h):
        cr.set_source_surface(self._surf, 0, 0)
        cr.paint()

        cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(11.5)

        for n, idx, cx, cy, _name in self.buttons:
            sel = idx == self.sel
            hov = idx == self.hover
            r = self.BADGE_R + (1.0 if hov and not sel else 0.0)

            # sombra suave
            cr.new_sub_path()
            cr.arc(cx, cy + 1.5, r + 1.5, 0, math.tau)
            cr.set_source_rgba(0, 0, 0, 0.48)
            cr.fill()

            if sel:
                cr.new_sub_path()
                cr.arc(cx, cy, r + 3.5, 0, math.tau)
                cr.set_source_rgba(1.0, 0.08, 0.05, 0.35)
                cr.fill()

            cr.new_sub_path()
            cr.arc(cx, cy, r, 0, math.tau)
            if sel:
                cr.set_source_rgb(1, 1, 1)
            elif hov:
                cr.set_source_rgb(1.0, 0.23, 0.21)
            else:
                cr.set_source_rgb(0.92, 0.09, 0.07)
            cr.fill_preserve()
            cr.set_line_width(1.8)
            cr.set_source_rgb(0.95, 0.09, 0.07) if sel else cr.set_source_rgb(1, 1, 1)
            cr.stroke()

            txt = str(n)
            ext = cr.text_extents(txt)
            cr.set_source_rgb(0.92, 0.06, 0.04) if sel else cr.set_source_rgb(1, 1, 1)
            cr.move_to(cx - ext.width / 2 - ext.x_bearing, cy - ext.height / 2 - ext.y_bearing)
            cr.show_text(txt)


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

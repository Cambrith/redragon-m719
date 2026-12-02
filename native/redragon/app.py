"""Janela principal do configurador do Redragon Invader Pro M719RGB-PRO V2 (GTK4 + libadwaita)."""
import json
import os
import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")
from gi.repository import Adw, Gio, GLib, Gtk  # noqa: E402

from . import keys, widgets as W
from .backend import BACKUP_DIR, Backend
from .pages import ButtonPage, LightPage, MacroPage, SensorPage, SettingPage

TITLE = "Redragon Invader Pro M719RGB-PRO V2"
TABS = [("Botões", "tab0"), ("Sensor", "tab1"), ("Macros", "tab2"), ("Luz", "tab3"), ("Ajustes", "tab4")]
SETTINGS_FILE = os.path.expanduser("~/.config/redragon-m719/settings.json")


def load_settings():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def save_settings(d):
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as fh:
            json.dump(d, fh)
    except OSError:
        pass


class Ctx:
    """Servicos que as telas usam da janela."""

    def __init__(self, win):
        self.win = win

    @property
    def backend(self):
        return self.win.backend

    def toast(self, text):
        self.win.toasts.add_toast(Adw.Toast.new(text))

    def refresh_all(self):
        self.win.refresh_pages(full=True)

    def set_key_capture(self, fn):
        self.win.key_capture = fn

    def save_file(self, title, name, cb):
        d = Gtk.FileDialog(title=title, initial_name=name)
        d.save(self.win, None, lambda dlg, res: self._done(dlg, res, cb, True))

    def open_file(self, title, cb):
        d = Gtk.FileDialog(title=title)
        d.open(self.win, None, lambda dlg, res: self._done(dlg, res, cb, False))

    def _done(self, dlg, res, cb, save):
        try:
            f = dlg.save_finish(res) if save else dlg.open_finish(res)
        except GLib.Error:
            return
        try:
            cb(f.get_path())
        except OSError as e:
            self.toast(f"Erro: {e}")

    def confirm_reset(self):
        path = os.path.join(BACKUP_DIR, "flash-original.bin")
        if not os.path.exists(path):
            self.toast("Não há cópia original salva.")
            return
        dlg = Adw.AlertDialog.new("Restaurar a configuração original?",
                                  "Isso grava no mouse a configuração salva na primeira conexão. "
                                  "Todas as suas alterações serão desfeitas.")
        dlg.add_response("cancel", "Cancelar")
        dlg.add_response("ok", "Restaurar")
        dlg.set_response_appearance("ok", Adw.ResponseAppearance.DESTRUCTIVE)
        dlg.set_default_response("cancel")
        dlg.set_close_response("cancel")

        def done(d, res):
            if d.choose_finish(res) == "ok" and self.backend.flash is not None:
                self.backend.flash.raw[:] = open(path, "rb").read()
                self.win.refresh_pages(full=True)
                self.backend.request_save(100)
        dlg.choose(self.win, None, done)

    def record_combo(self, callback):
        ComboDialog(self.win, callback).present()


class ComboDialog(Adw.Window):
    """Captura uma combinacao de ate 3 teclas."""

    def __init__(self, parent, callback):
        super().__init__(transient_for=parent, modal=True, resizable=False, default_width=440)
        self.callback = callback
        self.down, self.mods, self.order = {}, 0, []
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        for s in ("top", "bottom", "start", "end"):
            getattr(box, f"set_margin_{s}")(24)
        t = Gtk.Label(label="Pressione a combinação de teclas")
        t.add_css_class("title-3")
        sub = Gtk.Label(label="Até 3 teclas. Esc cancela.")
        sub.add_css_class("dim")
        self.lb = Gtk.Label(label="…")
        self.lb.add_css_class("bigvalue")
        self.lb.set_margin_top(8)
        self.lb.set_margin_bottom(8)
        cancel = Gtk.Button(label="Cancelar")
        cancel.connect("clicked", lambda *_: self.close())
        for w in (t, sub, self.lb, cancel):
            box.append(w)
        self.set_content(box)
        k = Gtk.EventControllerKey()
        k.connect("key-pressed", self._press)
        k.connect("key-released", self._release)
        self.add_controller(k)

    def _press(self, c, keyval, keycode, state):
        ev = keycode - 8
        if ev == 1 and not self.down:
            self.close()
            return True
        self.down[ev] = True
        if ev in keys.EVDEV_MOD:
            self.mods |= keys.EVDEV_MOD[ev]
        elif ev in keys.EVDEV_TO_HID and len(self.order) < (2 if self.mods else 3):
            if keys.EVDEV_TO_HID[ev] not in self.order:
                self.order.append(keys.EVDEV_TO_HID[ev])
        mods = " + ".join(n for m, n in keys.MOD_NAMES.items() if self.mods & m)
        parts = ([mods] if mods else []) + [keys.HID_NAMES.get(u, hex(u)) for u in self.order]
        self.lb.set_text(" + ".join(parts) or "…")
        return True

    def _release(self, c, keyval, keycode, state):
        self.down.pop(keycode - 8, None)
        if not self.down and (self.order or self.mods):
            events = []
            if self.mods:
                events.append((keys.EV_MODIFIER, self.mods, 0))
            events += [(keys.EV_KEY, u, 0) for u in self.order]
            self.close()
            self.callback(events[:3])
        return True


class TabBar(Gtk.Box):
    """Abas com os icones do app original."""

    def __init__(self, on_select):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.add_css_class("rd-tabs")
        self.on_select = on_select
        self.btns = []
        for i, (title, icon) in enumerate(TABS):
            b = Gtk.ToggleButton()
            b.add_css_class("flat")
            box = Gtk.Box(spacing=8)
            img = Gtk.Image.new_from_paintable(W.tex(f"icons/{icon}.png"))
            img.set_pixel_size(20)
            box.append(img)
            box.append(Gtk.Label(label=title))
            b.set_child(box)
            b._img, b._icon = img, icon
            if self.btns:
                b.set_group(self.btns[0])
            b.connect("toggled", self._toggled, i)
            self.append(b)
            self.btns.append(b)

    def start(self):
        self.btns[0].set_active(True)

    def _toggled(self, b, i):
        b._img.set_from_paintable(W.tex(f"icons/{b._icon}{'_red' if b.get_active() else ''}.png"))
        if b.get_active():
            self.on_select(i)


class MainWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=TITLE)
        self.set_default_size(1240, 820)
        self.set_size_request(900, 600)
        self.key_capture = None
        self.settings = load_settings()
        self.ctx = Ctx(self)
        self.backend = Backend(self._on_event)
        self.backend.autosave = True

        view = Adw.ToolbarView()
        self.toasts = Adw.ToastOverlay()
        self.toasts.set_child(view)
        self.set_content(self.toasts)

        # ---- cabecalho
        hb = Adw.HeaderBar()
        hb.set_decoration_layout(":minimize,maximize,close")
        logo = Gtk.Image.new_from_paintable(W.scaled_texture("icons/logo.png", 92, 64))
        logo.set_pixel_size(70)
        logo.set_margin_end(10)
        hb.pack_start(logo)
        self.tabs = TabBar(self._select_tab)
        hb.set_title_widget(self.tabs)
        self.batt = W.BatteryChip()
        self.batt.set_unknown("—")
        hb.pack_end(self.batt)
        view.add_top_bar(hb)

        self.banner = Adw.Banner.new("O mouse está dormindo. Mexa-o para voltar a sincronizar.")
        view.add_top_bar(self.banner)

        # ---- paginas
        self.pages = [ButtonPage(self.ctx), SensorPage(self.ctx), MacroPage(self.ctx), LightPage(self.ctx),
                      SettingPage(self.ctx)]
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        for i, p in enumerate(self.pages):
            self.stack.add_named(p, f"p{i}")
        self.root_stack = Gtk.Stack()
        self.root_stack.add_named(self.stack, "main")

        # ---- tela de conexao (anel de telemetria animado, sem repetir logo ou foto)
        wait = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        wait.set_valign(Gtk.Align.CENTER)
        wait.set_halign(Gtk.Align.CENTER)
        self.wait_ring = W.SyncRing()
        self.wait_ring.set_margin_bottom(8)
        self.wait_title = Gtk.Label(label="Procurando o mouse…")
        self.wait_title.add_css_class("title-1")
        self.wait_sub = Gtk.Label(label="")
        self.wait_sub.add_css_class("dim")
        self.wait_sub.set_wrap(True)
        self.wait_sub.set_max_width_chars(52)
        self.wait_sub.set_justify(Gtk.Justification.CENTER)
        for w in (self.wait_ring, self.wait_title, self.wait_sub):
            wait.append(w)
        self.root_stack.add_named(wait, "wait")
        self.root_stack.set_visible_child_name("wait")
        view.set_content(self.root_stack)

        k = Gtk.EventControllerKey()
        k.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        k.connect("key-pressed", lambda c, kv, kc, st: self._key(True, kc))
        k.connect("key-released", lambda c, kv, kc, st: self._key(False, kc))
        self.add_controller(k)
        self.connect("close-request", self._closing)
        self.tabs.start()
        self.maximize()
        self.backend.start()

    # ------------------------------------------------------------------ util
    def _key(self, down, keycode):
        if self.key_capture:
            self.key_capture(down, keycode - 8)
            return True
        return False

    def _select_tab(self, i):
        self.stack.set_visible_child_name(f"p{i}")
        if self.key_capture:
            self.pages[2].stop_rec()

    def save_prefs(self):
        save_settings(self.settings)

    def refresh_pages(self, full=False):
        for i, p in enumerate(self.pages):
            if i == 2 and not full:
                continue                    # nao apaga um macro que o usuario esta editando
            p.reload()

    def _closing(self, *_):
        self.wait_ring.set_running(False)
        self.backend.stop()
        return False

    # ------------------------------------------------------------- eventos
    def _on_event(self, ev, *a):
        if ev == "state":
            state, text = a
            self.banner.set_revealed(state == "asleep")
            if state in ("ready", "asleep"):
                self.wait_ring.set_running(False)
                self.root_stack.set_visible_child_name("main")
                if state == "asleep":
                    self.batt.set_unknown("dormindo")
            else:
                self.root_stack.set_visible_child_name("wait")
                self.wait_ring.set_state(state)
                titles = {"searching": "Procurando o mouse…", "reading": "Lendo as configurações",
                          "offline": "Mouse não encontrado", "waking": "Mouse em repouso"}
                self.wait_title.set_text(titles.get(state, state))
                self.wait_sub.set_text(text or "")
                if state != "reading":
                    self.batt.set_unknown("—")
        elif ev == "progress":
            self.wait_ring.set_progress(a[0])
        elif ev == "battery":
            self.batt.set_value(*a)
            self.pages[4].refresh_info()
        elif ev == "loaded":
            self.refresh_pages(full=True)
        elif ev == "synced":
            self.refresh_pages()
        elif ev == "info":
            self.pages[4].refresh_info()
        elif ev == "saved":
            ok, text = a
            if not ok:
                self.ctx.toast(f"Erro ao gravar: {text}")


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id="br.local.RedragonM719", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        Gtk.Window.set_default_icon_name("br.local.RedragonM719")
        W.install_theme()
        win = self.props.active_window or MainWindow(self)
        win.present()


def main():
    return App().run(sys.argv)

"""Janela principal do configurador do Redragon Invader Pro M719RGB-PRO V2 (GTK4 + libadwaita)."""
import json
import os
import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

from . import i18n, keys, platform_utils, widgets as W
from .backend import BACKUP_DIR, Backend
from .i18n import tr
from .pages import ButtonPage, LightPage, MacroPage, SensorPage, SettingPage

TITLE = "Invader Control"
TABS = [
    ("tab.buttons", "tab0"),
    ("tab.sensor", "tab1"),
    ("tab.macros", "tab2"),
    ("tab.light", "tab3"),
    ("tab.settings", "tab4"),
]
SETTINGS_FILE = os.path.join(platform_utils.config_dir(), "settings.json")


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

    def set_language(self, code):
        prev = i18n.get_lang()
        norm = i18n.set_lang(code)
        if norm == prev:
            return
        self.win.settings["language"] = norm
        self.win.save_prefs()
        self.win.rebuild_ui(animate=True)

    def set_key_capture(self, fn):
        self.win.key_capture = fn

    def select_tab(self, idx):
        if 0 <= idx < len(self.win.tabs.btns):
            self.win.tabs.btns[idx].set_active(True)

    @staticmethod
    def _apply_filters(dlg, filters):
        if not filters:
            return
        store = Gio.ListStore.new(Gtk.FileFilter)
        for name, patterns in filters:
            ff = Gtk.FileFilter()
            ff.set_name(name)
            for pat in patterns:
                ff.add_pattern(pat)
            store.append(ff)
        dlg.set_filters(store)
        if store.get_n_items() > 0:
            dlg.set_default_filter(store.get_item(0))

    def save_file(self, title, name, cb, filters=None):
        d = Gtk.FileDialog(title=title, initial_name=name)
        self._apply_filters(d, filters)
        d.save(self.win, None, lambda dlg, res: self._done(dlg, res, cb, True))

    def open_file(self, title, cb, filters=None):
        d = Gtk.FileDialog(title=title)
        self._apply_filters(d, filters)
        d.open(self.win, None, lambda dlg, res: self._done(dlg, res, cb, False))

    def _done(self, dlg, res, cb, save):
        try:
            f = dlg.save_finish(res) if save else dlg.open_finish(res)
        except GLib.Error:
            return
        try:
            cb(f.get_path())
        except OSError as e:
            self.toast(tr("err.generic", e=e))

    def confirm_reset(self):
        path = os.path.join(BACKUP_DIR, "flash-original.bin")
        if not os.path.exists(path):
            self.toast(tr("reset.no_backup"))
            return
        dlg = Adw.AlertDialog.new(tr("reset.title"), tr("reset.body"))
        dlg.add_response("cancel", tr("common.cancel"))
        dlg.add_response("ok", tr("common.restore"))
        dlg.set_response_appearance("ok", Adw.ResponseAppearance.DESTRUCTIVE)
        dlg.set_default_response("cancel")
        dlg.set_close_response("cancel")

        def done(d, res):
            if d.choose_finish(res) == "ok" and self.backend.flash is not None:
                self.backend.flash.raw[:] = open(path, "rb").read()
                self.win.refresh_pages(full=True)
                self.backend.request_save(100)
                if self.backend.conn_mode == "bluetooth":
                    self.toast(tr("bt.staged.queued"))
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
        t = Gtk.Label(label=tr("combo.title"))
        t.add_css_class("title-3")
        sub = Gtk.Label(label=tr("combo.sub"))
        sub.add_css_class("dim")
        self.lb = Gtk.Label(label="…")
        self.lb.add_css_class("bigvalue")
        self.lb.set_margin_top(8)
        self.lb.set_margin_bottom(8)
        cancel = Gtk.Button(label=tr("common.cancel"))
        cancel.connect("clicked", lambda *_: self.close())
        for w in (t, sub, self.lb, cancel):
            box.append(w)
        self.set_content(box)
        k = Gtk.EventControllerKey()
        k.connect("key-pressed", self._press)
        k.connect("key-released", self._release)
        self.add_controller(k)

    def _press(self, c, keyval, keycode, state):
        if keyval == Gdk.KEY_Escape and not self.down:
            self.close()
            return True
        mapped = keys.gtk_key_to_hid(keyval, keycode)
        if mapped is None:
            return True
        self.down[mapped] = True
        typ, val = mapped
        if typ == keys.EV_MODIFIER:
            self.mods |= val
        elif len(self.order) < (2 if self.mods else 3) and val not in self.order:
            self.order.append(val)
        mods = keys.format_mods(self.mods)
        parts = ([mods] if mods else []) + [keys.hid_name(u) for u in self.order]
        self.lb.set_text(" + ".join(parts) or "…")
        return True

    def _release(self, c, keyval, keycode, state):
        mapped = keys.gtk_key_to_hid(keyval, keycode)
        if mapped is not None:
            self.down.pop(mapped, None)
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
        for i, (tr_key, icon) in enumerate(TABS):
            b = Gtk.ToggleButton()
            b.add_css_class("flat")
            box = Gtk.Box(spacing=8)
            img = Gtk.Image.new_from_paintable(W.tex(f"icons/{icon}.png"))
            img.set_pixel_size(22)
            lbl = Gtk.Label(label=tr(tr_key))
            box.append(img)
            box.append(lbl)
            b.set_child(box)
            b._img, b._icon, b._lbl, b._tr_key = img, icon, lbl, tr_key
            if self.btns:
                b.set_group(self.btns[0])
            b.connect("toggled", self._toggled, i)
            self.append(b)
            self.btns.append(b)

    def start(self):
        self.btns[0].set_active(True)

    def update_labels(self):
        for b in self.btns:
            b._lbl.set_text(tr(b._tr_key))

    def set_compact(self, compact):
        self.set_spacing(2 if compact else 4)
        for b in self.btns:
            b._img.set_pixel_size(19 if compact else 22)

    def _toggled(self, b, i):
        b._img.set_from_paintable(W.tex(f"icons/{b._icon}{'_red' if b.get_active() else ''}.png"))
        if b.get_active():
            self.on_select(i)


class MainWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=TITLE)
        dw, dh = self._smart_default_size()
        self.set_default_size(dw, dh)
        self.set_size_request(680, 520)
        self.key_capture = None
        self.settings = load_settings()
        if "language" in self.settings:
            i18n.set_lang(self.settings["language"])
        W.apply_language_font(i18n.get_lang())
        self.active_tab = 0
        self._last_state = ("searching", "")
        self._bp_compact = False
        self._bp_wide = False
        self._layout_mode = "standard"
        self._lang_anim = None
        self._tab_anim = None
        self._reveal_anim = None
        self._pending_loaded = False
        self._lang_switching = False
        self._prev_state_name = "searching"
        self._prev_has_staged = False
        self.ctx = Ctx(self)
        self.backend = Backend(self._on_event)
        self.backend.autosave = True

        view = Adw.ToolbarView()
        self.toasts = Adw.ToastOverlay()
        self.toasts.set_child(view)
        self.set_content(self.toasts)

        # ---- cabecalho
        hb = Adw.HeaderBar()
        if sys.platform != "darwin":
            hb.set_decoration_layout(":minimize,maximize,close")
        logo = Gtk.Image.new_from_paintable(W.scaled_texture("icons/logo.png", 92, 64))
        logo.set_pixel_size(70)
        logo.set_margin_end(10)
        hb.pack_start(logo)
        self.tabs = TabBar(self._select_tab)
        hb.set_title_widget(self.tabs)
        self.conn_chip = W.ConnChip(on_click=self._on_conn_chip_clicked)
        self.batt = W.BatteryChip()
        self.batt.set_unknown("—")
        hb.pack_end(self.batt)
        hb.pack_end(self.conn_chip)
        view.add_top_bar(hb)

        # ---- paginas (transição gerida manualmente em 2 fases para evitar sobreposição visual)
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.NONE)
        self.pages = []
        self._build_pages()
        self.root_stack = Gtk.Stack()
        self.root_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.root_stack.set_transition_duration(180)
        self.root_stack.add_named(self.stack, "main")
        self.root_stack.add_named(Gtk.Box(), "boot")

        # ---- tela de conexao (anel de telemetria animado)
        wait = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        wait.set_valign(Gtk.Align.CENTER)
        wait.set_halign(Gtk.Align.CENTER)
        self.wait_ring = W.SyncRing()
        self.wait_ring.set_margin_bottom(8)
        self.wait_title = Gtk.Label(label=tr("wait.searching.title"))
        self.wait_title.add_css_class("title-1")
        self.wait_sub = Gtk.Label(label=tr("wait.searching.sub"))
        self.wait_sub.add_css_class("dim")
        self.wait_sub.set_wrap(True)
        self.wait_sub.set_max_width_chars(52)
        self.wait_sub.set_justify(Gtk.Justification.CENTER)
        for w in (self.wait_ring, self.wait_title, self.wait_sub):
            wait.append(w)
        self.wait_box = wait
        self.root_stack.add_named(wait, "wait")
        self.root_stack.set_visible_child_name("boot")
        self._boot_timer = GLib.timeout_add(180, self._reveal_boot_wait)

        overlay = Gtk.Overlay()
        overlay.set_child(self.root_stack)
        self.notice = W.FloatingNotice()
        overlay.add_overlay(self.notice)
        view.set_content(overlay)

        k = Gtk.EventControllerKey()
        k.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        k.connect("key-pressed", lambda c, kv, kc, st: self._key(True, kv, kc))
        k.connect("key-released", lambda c, kv, kc, st: self._key(False, kv, kc))
        self.add_controller(k)
        self.connect("close-request", self._closing)
        self.tabs.start()
        self._setup_breakpoints()
        self.maximize()
        self.backend.start()

    # ------------------------------------------------------------------ util
    @staticmethod
    def _smart_default_size():
        try:
            disp = Gdk.Display.get_default()
            mons = disp.get_monitors() if disp else None
            if mons and mons.get_n_items() > 0:
                geo = mons.get_item(0).get_geometry()
                return (max(760, min(1440, int(geo.width * 0.85))),
                        max(560, min(920, int(geo.height * 0.85))))
        except Exception:
            pass
        return (1240, 820)

    def _setup_breakpoints(self):
        bp_c = Adw.Breakpoint.new(Adw.BreakpointCondition.parse("max-width: 980sp"))
        bp_c.connect("apply", lambda *_: self._set_bp(compact=True))
        bp_c.connect("unapply", lambda *_: self._set_bp(compact=False))
        self.add_breakpoint(bp_c)

        bp_w = Adw.Breakpoint.new(Adw.BreakpointCondition.parse("min-width: 1560sp"))
        bp_w.connect("apply", lambda *_: self._set_bp(wide=True))
        bp_w.connect("unapply", lambda *_: self._set_bp(wide=False))
        self.add_breakpoint(bp_w)

    def _set_bp(self, compact=None, wide=None):
        if compact is not None:
            self._bp_compact = compact
        if wide is not None:
            self._bp_wide = wide
        mode = "compact" if self._bp_compact else ("wide" if self._bp_wide else "standard")
        if mode != self._layout_mode:
            self._layout_mode = mode
            self._apply_layout_mode()

    def _apply_layout_mode(self):
        mode = self._layout_mode
        (self.add_css_class if mode == "compact" else self.remove_css_class)("layout-compact")
        (self.add_css_class if mode == "wide" else self.remove_css_class)("layout-wide")
        self.tabs.set_compact(mode == "compact")
        for p in self.pages:
            p.set_layout_mode(mode)

    def _build_pages(self):
        for p in self.pages:
            self.stack.remove(p)
        self.pages = [
            ButtonPage(self.ctx),
            SensorPage(self.ctx),
            MacroPage(self.ctx),
            LightPage(self.ctx),
            SettingPage(self.ctx),
        ]
        # Adiciona a aba ativa primeiro para o Gtk.Stack nunca selecionar p0 temporariamente
        active = self.active_tab if 0 <= self.active_tab < len(self.pages) else 0
        self.stack.add_named(self.pages[active], f"p{active}")
        for i, p in enumerate(self.pages):
            if i != active:
                self.stack.add_named(p, f"p{i}")
        self._apply_layout_mode()

    def _apply_language_rebuild(self):
        """Reconstrói páginas e rótulos preservando a aba ativa e a posição de rolagem."""
        scroll_y = 0.0
        if 0 <= self.active_tab < len(self.pages):
            vadj = self.pages[self.active_tab].get_vadjustment()
            if vadj is not None:
                scroll_y = vadj.get_value()

        if self.key_capture:
            self.pages[2].stop_rec()

        # Desativa qualquer transição pendente para reconstruir limpo sem piscar
        if self._tab_anim is not None:
            self._tab_anim.skip()
            self._tab_anim = None
        W.apply_language_font(i18n.get_lang())
        self.stack.set_transition_type(Gtk.StackTransitionType.NONE)
        self.tabs.update_labels()
        self.notice.dismiss()
        self._build_pages()
        self.stack.set_visible_child_name(f"p{self.active_tab}")
        if self.backend.flash is not None or self._last_state[0] == "bluetooth":
            self.refresh_pages(full=True)
        st_name = self._last_state[0]
        if self.backend.battery is not None and st_name in ("ready", "bluetooth"):
            self.batt.set_value(*self.backend.battery)
        elif st_name == "bluetooth":
            self.batt.set_unknown("BT")
        elif st_name == "asleep":
            self.batt.set_unknown(tr("batt.asleep"))
        self._sync_ui_mode()
        self.backend.set_live_telemetry(self.active_tab == 4)
        self._apply_wait_texts(*self._last_state)

        if scroll_y > 0.0 and 0 <= self.active_tab < len(self.pages):
            target_page = self.pages[self.active_tab]
            def _restore_scroll():
                vadj = target_page.get_vadjustment()
                if vadj is not None:
                    hi = max(0.0, vadj.get_upper() - vadj.get_page_size())
                    vadj.set_value(min(scroll_y, hi))
                return False
            GLib.idle_add(_restore_scroll)

    def rebuild_ui(self, animate=True):
        """Reconstrói a interface no novo idioma com transição suave e sem troca visual de aba."""
        if not animate or not self.get_mapped():
            self._apply_language_rebuild()
            return

        if self._tab_anim is not None:
            self._tab_anim.skip()
            self._tab_anim = None
        if self._lang_anim is not None:
            self._lang_anim.skip()
            self._lang_anim = None

        self._lang_switching = True
        target = Adw.PropertyAnimationTarget.new(self.stack, "opacity")
        fade_out = Adw.TimedAnimation.new(self.stack, self.stack.get_opacity(), 0.0, 110, target)
        fade_out.set_easing(Adw.Easing.EASE_OUT_CUBIC)

        def on_out(_anim):
            if self._lang_anim is not fade_out:
                return
            self._apply_language_rebuild()
            fade_in = Adw.TimedAnimation.new(self.stack, 0.0, 1.0, 160, target)
            fade_in.set_easing(Adw.Easing.EASE_OUT_CUBIC)

            def on_in(_anim2):
                self.stack.set_opacity(1.0)
                if self._lang_anim is fade_in:
                    self._lang_anim = None
                self._lang_switching = False

            fade_in.connect("done", on_in)
            self._lang_anim = fade_in
            fade_in.play()

        fade_out.connect("done", on_out)
        self._lang_anim = fade_out
        fade_out.play()

    def _apply_wait_texts(self, state, text):
        titles = {
            "searching": tr("wait.searching.title"),
            "reading": tr("wait.reading.title"),
            "offline": tr("wait.offline.title"),
            "waking": tr("wait.waking.title"),
            "asleep": tr("wait.waking.title"),
        }
        default_subs = {
            "searching": tr("wait.searching.sub"),
            "reading": tr("wait.reading.sub"),
            "waking": tr("wait.waking.sub"),
            "asleep": tr("wait.waking.sub"),
        }
        self.wait_title.set_text(titles.get(state, state))
        self.wait_sub.set_text(default_subs.get(state, text or ""))

    def _key(self, down, keyval, keycode):
        if self.key_capture:
            self.key_capture(down, keyval, keycode)
            return True
        return False

    def _select_tab(self, i):
        if self.key_capture:
            self.pages[2].stop_rec()
        target_name = f"p{i}"
        if i == self.active_tab and self.stack.get_visible_child_name() == target_name:
            return
        self.active_tab = i
        self.backend.set_live_telemetry(i == 4)
        if not self.get_mapped() or self._lang_switching:
            if self._tab_anim is not None:
                self._tab_anim.skip()
                self._tab_anim = None
            self.stack.set_visible_child_name(target_name)
            self.stack.set_opacity(1.0)
            return

        if self._tab_anim is not None:
            self._tab_anim.skip()
            self._tab_anim = None

        target = Adw.PropertyAnimationTarget.new(self.stack, "opacity")
        fade_out = Adw.TimedAnimation.new(self.stack, self.stack.get_opacity(), 0.0, 75, target)
        fade_out.set_easing(Adw.Easing.EASE_OUT_CUBIC)

        def on_out(_anim):
            if self._tab_anim is not fade_out:
                return
            self.stack.set_visible_child_name(f"p{self.active_tab}")
            fade_in = Adw.TimedAnimation.new(self.stack, 0.0, 1.0, 125, target)
            fade_in.set_easing(Adw.Easing.EASE_OUT_CUBIC)

            def on_in(_anim2):
                self.stack.set_opacity(1.0)
                if self._tab_anim is fade_in:
                    self._tab_anim = None

            fade_in.connect("done", on_in)
            self._tab_anim = fade_in
            fade_in.play()

        fade_out.connect("done", on_out)
        self._tab_anim = fade_out
        fade_out.play()

    def save_prefs(self):
        save_settings(self.settings)

    def refresh_pages(self, full=False):
        for i, p in enumerate(self.pages):
            if i == 2 and not full:
                continue                    # nao apaga um macro que o usuario esta editando
            p.reload()

    def _cancel_boot_timer(self):
        if getattr(self, "_boot_timer", 0):
            GLib.source_remove(self._boot_timer)
            self._boot_timer = 0

    def _reveal_boot_wait(self):
        self._boot_timer = 0
        if self.root_stack.get_visible_child_name() == "boot" and self._last_state[0] == "searching":
            self.root_stack.set_visible_child_name("wait")
            self.wait_ring.set_state("searching")
        return False

    def _cancel_reveal_anim(self):
        if self._reveal_anim is not None:
            anim = self._reveal_anim
            self._reveal_anim = None
            anim.skip()
        self._pending_loaded = False
        if hasattr(self, "wait_box"):
            self.wait_box.set_opacity(1.0)
        if hasattr(self, "stack"):
            self.stack.set_opacity(1.0)
        if hasattr(self, "root_stack"):
            self.root_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)

    def _closing(self, *_):
        self._cancel_boot_timer()
        self._cancel_reveal_anim()
        if self._tab_anim is not None:
            self._tab_anim.skip()
            self._tab_anim = None
        if self._lang_anim is not None:
            self._lang_anim.skip()
            self._lang_anim = None
        self.notice.cleanup()
        self.wait_ring.set_running(False)
        self.backend.stop()
        return False

    def _discard_bt_queue(self, *_):
        if self._last_state[0] == "bluetooth" and self.backend.has_staged:
            self.backend.discard_staged()
            self.notice.dismiss()
            self.ctx.toast(tr("bt.staged.discarded"))

    def _on_conn_chip_clicked(self):
        state = self._last_state[0]
        if state == "bluetooth":
            if self.notice.get_reveal_child():
                self.notice.dismiss()
            elif self.backend.has_staged:
                body_key = "notice.bt_queued.body_dongle" if self.backend.dongle_present else "notice.bt_queued.body"
                self.notice.show_notice(
                    tr("notice.bt_queued.title"),
                    tr(body_key),
                    kind="warn",
                    duration_ms=0,
                    action_label=tr("banner.bt_discard"),
                    on_action=self._discard_bt_queue,
                )
            elif self.backend.flash is not None:
                body_key = "notice.bt.body_dongle" if self.backend.dongle_present else "notice.bt.body"
                self.notice.show_notice(
                    tr("notice.bt.title"),
                    tr(body_key),
                    kind="bt",
                    duration_ms=8000,
                )
            else:
                body_key = "notice.bt_nocache.body_dongle" if self.backend.dongle_present else "notice.bt_nocache.body"
                self.notice.show_notice(
                    tr("notice.bt_nocache.title"),
                    tr(body_key),
                    kind="bt",
                    duration_ms=8000,
                )
        elif state == "ready":
            self.ctx.select_tab(4)

    def _sync_ui_mode(self):
        state = self._last_state[0]
        has_flash = self.backend.flash is not None
        editable = state in ("ready", "bluetooth") and has_flash
        self.conn_chip.update_state(
            state,
            self.backend.conn_mode,
            has_flash,
            self.backend.has_staged,
            self.backend.dongle_present,
        )
        for p in self.pages:
            p.set_hardware_editable(editable, has_flash)

    # ------------------------------------------------------------- eventos
    def _on_event(self, ev, *a):
        if ev == "state":
            state, text = a
            prev_state = self._prev_state_name
            self._prev_state_name = state
            self._last_state = (state, text)
            if state in ("ready", "bluetooth"):
                self._cancel_boot_timer()

                def _apply_main_ready(from_loaded_pending=False):
                    if self._last_state[0] not in ("ready", "bluetooth"):
                        return
                    self.wait_ring.set_running(False)
                    self.root_stack.set_visible_child_name("main")
                    if self._last_state[0] == "bluetooth":
                        self.pages[2].stop_rec()
                        if self.backend.battery is not None:
                            self.batt.set_value(*self.backend.battery)
                        else:
                            self.batt.set_unknown("BT")
                        self.refresh_pages(full=True)
                        if self.backend.flash is None and self.active_tab != 4:
                            self.ctx.select_tab(4)
                    else:
                        if prev_state in ("asleep", "bluetooth"):
                            self.notice.dismiss()
                        if from_loaded_pending:
                            self.refresh_pages(full=True)
                    self._sync_ui_mode()
                    self.pages[4].refresh_info()

                def _transition_to_main():
                    if self._last_state[0] != "ready":
                        return
                    self.wait_ring.set_running(False)
                    if not self.get_mapped():
                        pending = self._pending_loaded
                        self._pending_loaded = False
                        _apply_main_ready(from_loaded_pending=pending)
                        return

                    target_out = Adw.PropertyAnimationTarget.new(self.wait_box, "opacity")
                    fade_out = Adw.TimedAnimation.new(
                        self.wait_box, self.wait_box.get_opacity(), 0.0, 130, target_out
                    )
                    fade_out.set_easing(Adw.Easing.EASE_IN_CUBIC)

                    def on_wait_faded(_anim):
                        if self._reveal_anim is not fade_out:
                            return
                        if self._last_state[0] != "ready":
                            self._reveal_anim = None
                            self.wait_box.set_opacity(1.0)
                            return
                        pending = self._pending_loaded
                        self._pending_loaded = False
                        self.root_stack.set_transition_type(Gtk.StackTransitionType.NONE)
                        _apply_main_ready(from_loaded_pending=pending)
                        self.wait_box.set_opacity(1.0)
                        self.stack.set_opacity(0.0)

                        target_in = Adw.PropertyAnimationTarget.new(self.stack, "opacity")
                        fade_in = Adw.TimedAnimation.new(self.stack, 0.0, 1.0, 200, target_in)
                        fade_in.set_easing(Adw.Easing.EASE_OUT_CUBIC)

                        def on_main_shown(_anim2):
                            self.stack.set_opacity(1.0)
                            self.root_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
                            if self._reveal_anim is fade_in:
                                self._reveal_anim = None

                        fade_in.connect("done", on_main_shown)
                        self._reveal_anim = fade_in
                        fade_in.play()

                    fade_out.connect("done", on_wait_faded)
                    self._reveal_anim = fade_out
                    fade_out.play()

                if state == "ready" and prev_state == "reading" and self.root_stack.get_visible_child_name() == "wait":
                    self._cancel_reveal_anim()
                    self.wait_ring.finish_reading(_transition_to_main)
                else:
                    self._cancel_reveal_anim()
                    _apply_main_ready()
            else:
                self._cancel_reveal_anim()
                if state == "asleep":
                    self.pages[2].stop_rec()
                self.notice.dismiss()
                self._apply_wait_texts(state, text)
                self.batt.set_unknown(tr("batt.asleep") if state == "asleep" else "—")
                self._sync_ui_mode()
                if state == "searching" and self.root_stack.get_visible_child_name() == "boot" and self._boot_timer:
                    pass
                else:
                    self._cancel_boot_timer()
                    self.root_stack.set_visible_child_name("wait")
                    self.wait_ring.set_state(state)
        elif ev == "progress":
            self.wait_ring.set_progress(a[0])
        elif ev == "battery":
            self.batt.set_value(*a)
            self.pages[4].refresh_battery()
        elif ev == "loaded":
            if self.wait_ring.is_finishing() or self._reveal_anim is not None:
                self._pending_loaded = True
            else:
                self.refresh_pages(full=True)
                self._sync_ui_mode()
        elif ev == "synced":
            self.refresh_pages()
        elif ev == "staged":
            staged_now = bool(a[0])
            if staged_now and not self._prev_has_staged and self._last_state[0] == "bluetooth":
                body_key = "notice.bt_queued.body_dongle" if self.backend.dongle_present else "notice.bt_queued.body"
                self.notice.show_notice(
                    tr("notice.bt_queued.title"),
                    tr(body_key),
                    kind="warn",
                    duration_ms=0,
                    action_label=tr("banner.bt_discard"),
                    on_action=self._discard_bt_queue,
                )
            self._prev_has_staged = staged_now
            self._sync_ui_mode()
        elif ev == "staged_synced":
            ok, text = a
            if ok:
                self.notice.show_notice(
                    tr("notice.bt_synced.title"),
                    tr("notice.bt_synced.body"),
                    kind="ok",
                    duration_ms=5000,
                )
            else:
                self.ctx.toast(tr("bt.staged.sync_failed", text=text))
        elif ev == "info":
            self.pages[4].refresh_info()
            self._sync_ui_mode()
        elif ev == "saved":
            ok, text = a
            if not ok:
                self.ctx.toast(tr("err.save", text=text))


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id="br.local.RedragonM719", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        disp = Gdk.Display.get_default()
        if disp is not None:
            Gtk.IconTheme.get_for_display(disp).add_search_path(os.path.join(W.RES, "icons"))
        Gtk.Window.set_default_icon_name("br.local.RedragonM719")
        W.install_theme()
        win = self.props.active_window or MainWindow(self)
        win.present()


def main():
    return App().run(sys.argv)

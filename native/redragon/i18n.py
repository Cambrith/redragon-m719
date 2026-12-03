"""Internacionalização (Português / English) do configurador Redragon M719RGB-PRO V2."""
import locale
import os

LANGUAGES = [
    ("pt", "Português (Brasil)"),
    ("en", "English"),
]


def detect_default_lang() -> str:
    """Detecta o idioma inicial a partir das variáveis de ambiente do sistema."""
    for env in ("LC_ALL", "LC_MESSAGES", "LANG"):
        val = os.environ.get(env, "").lower()
        if val:
            return "pt" if val.startswith("pt") else "en"
    loc = (locale.getlocale()[0] or "").lower()
    return "pt" if loc.startswith("pt") else "en"


_lang = detect_default_lang()


def get_lang() -> str:
    return _lang


def set_lang(code: str) -> str:
    global _lang
    _lang = "pt" if code == "pt" else "en"
    return _lang


STRINGS = {
    # ---- Tabs & window
    "tab.buttons": {"pt": "Botões", "en": "Buttons"},
    "tab.sensor": {"pt": "Sensor", "en": "Sensor"},
    "tab.macros": {"pt": "Macros", "en": "Macros"},
    "tab.light": {"pt": "Luz", "en": "Lighting"},
    "tab.settings": {"pt": "Ajustes", "en": "Settings"},

    # ---- Banners & connection states
    "banner.asleep": {
        "pt": "O mouse está dormindo. Mexa-o para voltar a sincronizar.",
        "en": "The mouse is asleep. Move it to resume syncing.",
    },
    "batt.asleep": {"pt": "dormindo", "en": "asleep"},
    "batt.tooltip": {"pt": "Bateria {pct}%  ·  {v:.2f} V", "en": "Battery {pct}%  ·  {v:.2f} V"},
    "batt.charging_suffix": {"pt": "  ·  carregando", "en": "  ·  charging"},

    "wait.searching.title": {"pt": "Procurando o mouse…", "en": "Searching for mouse…"},
    "wait.searching.sub": {
        "pt": "Verificando receptor 2.4G e conexão via cabo USB-C",
        "en": "Checking 2.4G wireless receiver and USB-C cable",
    },
    "wait.reading.title": {"pt": "Lendo configurações", "en": "Reading settings"},
    "wait.reading.sub": {
        "pt": "Sincronizando a memória interna do mouse…",
        "en": "Syncing onboard mouse memory…",
    },
    "wait.waking.title": {"pt": "Mouse em repouso", "en": "Mouse is asleep"},
    "wait.waking.sub": {
        "pt": "Mexa o mouse ou clique em qualquer botão para acordá-lo",
        "en": "Move the mouse or click any button to wake it up",
    },
    "wait.offline.title": {"pt": "Mouse não encontrado", "en": "Mouse not found"},
    "wait.offline.lost": {
        "pt": "Conexão com o mouse perdida.",
        "en": "Connection to the mouse was lost.",
    },

    # ---- Protocol & backend errors
    "err.generic": {"pt": "Erro: {e}", "en": "Error: {e}"},
    "err.save": {"pt": "Erro ao gravar: {text}", "en": "Failed to save: {text}"},
    "err.device_access": {
        "pt": "Erro de acesso ao dispositivo: {e}",
        "en": "Device access error: {e}",
    },
    "err.not_found": {
        "pt": "Receptor ou mouse Redragon não encontrado (3554:F5D5 / 3554:F55E).",
        "en": "Redragon receiver or mouse not found (3554:F5D5 / 3554:F55E).",
    },
    "err.permission": {
        "pt": "Sem permissão em {path}. Instale a regra udev (70-redragon-m719.rules).",
        "en": "Permission denied on {path}. Install the udev rule (70-redragon-m719.rules).",
    },
    "err.no_response": {
        "pt": "Sem resposta do mouse (cmd {cmd}). Ele está ligado?",
        "en": "No response from mouse (cmd {cmd}). Is it turned on?",
    },
    "err.verify_failed": {
        "pt": "Verificação falhou ao gravar em {addr}.",
        "en": "Verification failed while writing to {addr}.",
    },
    "status.saved": {"pt": "Salvo", "en": "Saved"},

    # ---- Common & dialogs
    "reset.no_backup": {
        "pt": "Não há cópia original salva.",
        "en": "No original factory backup found.",
    },
    "reset.title": {
        "pt": "Restaurar a configuração original?",
        "en": "Restore original configuration?",
    },
    "reset.body": {
        "pt": "Isso grava no mouse a configuração salva na primeira conexão. Todas as suas alterações serão desfeitas.",
        "en": "This writes back the configuration saved on first connection. All your changes will be undone.",
    },
    "common.cancel": {"pt": "Cancelar", "en": "Cancel"},
    "common.apply": {"pt": "Aplicar", "en": "Apply"},
    "common.restore": {"pt": "Restaurar", "en": "Restore"},
    "common.delete": {"pt": "Excluir", "en": "Delete"},
    "common.insert": {"pt": "Inserir", "en": "Insert"},
    "common.open": {"pt": "Abrir", "en": "Open"},
    "common.export": {"pt": "Exportar…", "en": "Export…"},
    "common.import": {"pt": "Importar…", "en": "Import…"},

    "combo.title": {
        "pt": "Pressione a combinação de teclas",
        "en": "Press the key combination",
    },
    "combo.sub": {
        "pt": "Até 3 teclas. Esc cancela.",
        "en": "Up to 3 keys. Press Esc to cancel.",
    },

    # ---- Custom Color Picker
    "color.title": {"pt": "Selecionar cor", "en": "Select color"},
    "color.hex": {"pt": "HEX", "en": "HEX"},
    "color.alpha": {"pt": "A (%)", "en": "A (%)"},
    "color.copy_hex": {"pt": "HEX", "en": "HEX"},
    "color.copy_rgba": {"pt": "RGBA", "en": "RGBA"},
    "color.quick": {"pt": "CORES RÁPIDAS", "en": "QUICK COLORS"},

    # ---- Buttons page & MousePhoto (official Redragon manual naming)
    "buttons.layout_tag": {"pt": "DIAGRAMA INTERATIVO", "en": "INTERACTIVE LAYOUT"},
    "buttons.group.title": {"pt": "Mapeamento de botões", "en": "Button mapping"},
    "buttons.group.desc": {
        "pt": "Selecione um botão na lista ou diretamente na imagem para personalizar.",
        "en": "Select a button from the list or directly on the mouse diagram to customize.",
    },
    "buttons.edit.title": {"pt": "Função do botão", "en": "Button assignment"},
    "buttons.edit.title_n": {"pt": "Botão {n}", "en": "Button {n}"},
    "buttons.field.function": {"pt": "Função", "en": "Action"},
    "buttons.field.option": {"pt": "Opção", "en": "Option"},
    "buttons.field.combo": {"pt": "Combinação de teclas", "en": "Key combination"},
    "buttons.field.record": {"pt": "Gravar…", "en": "Record…"},
    "buttons.field.repeats": {"pt": "Repetições", "en": "Repeats"},
    "buttons.field.repeats_sub": {
        "pt": "0 = repetir enquanto segurar",
        "en": "0 = repeat while held",
    },
    "buttons.field.interval": {"pt": "Intervalo", "en": "Interval"},
    "buttons.field.interval_sub": {
        "pt": "Tempo entre repetições (ms)",
        "en": "Delay between repeats (ms)",
    },
    "buttons.reset.title": {
        "pt": "Restaurar botões padrão",
        "en": "Reset default buttons",
    },
    "buttons.reset.sub": {
        "pt": "Restaura os botões esquerdo, direito, rolagem, avançar e voltar",
        "en": "Restores left, right, middle, forward, and back buttons",
    },
    "buttons.reset.toast": {
        "pt": "Botões principais restaurados ao padrão de fábrica.",
        "en": "Primary buttons restored to factory defaults.",
    },
    "buttons.combo.none": {
        "pt": "Nenhuma combinação gravada",
        "en": "No key combination recorded",
    },
    "buttons.macro.empty_slot": {"pt": "(vazio {n})", "en": "(empty {n})"},
    "buttons.macro.none": {"pt": "(nenhum macro criado)", "en": "(no macros created)"},

    # Official Redragon Invader Pro M719RGB-PRO V2 manual button names
    "phys.1": {"pt": "Botão esquerdo", "en": "Left button"},
    "phys.2": {"pt": "Botão direito", "en": "Right button"},
    "phys.3": {"pt": "Roda de rolagem (botão do meio)", "en": "Scroll wheel (middle button)"},
    "phys.4": {"pt": "Botão de disparo rápido", "en": "Rapid fire button"},
    "phys.5": {"pt": "Botão lateral avançar", "en": "Side forward button"},
    "phys.6": {"pt": "Botão lateral voltar", "en": "Side back button"},
    "phys.7": {"pt": "Botão DPI+", "en": "DPI+ button"},
    "phys.8": {"pt": "Botão DPI−", "en": "DPI− button"},

    # ---- Sensor page
    "sensor.dpi.title": {"pt": "Níveis de DPI", "en": "DPI stages"},
    "sensor.dpi.desc": {
        "pt": "Escolha um nível para editar. Os botões DPI+ e DPI− alternam entre eles.",
        "en": "Select a stage to edit. The DPI+ and DPI− buttons cycle through them.",
    },
    "sensor.dpi.active_count": {"pt": "Níveis ativos", "en": "Active stages"},
    "sensor.dpi.active_count_sub": {
        "pt": "Quantidade de níveis disponíveis no mouse",
        "en": "Number of stages available on the mouse",
    },
    "sensor.dpi.selected": {"pt": "DPI do nível selecionado", "en": "Selected stage DPI"},
    "sensor.dpi.range": {"pt": "De 100 a 16000 DPI", "en": "From 100 to 16000 DPI"},
    "sensor.dpi.color": {"pt": "Cor do nível", "en": "Stage color"},
    "sensor.dpi.color_sub": {
        "pt": "Cor do LED indicador quando este nível está ativo",
        "en": "Indicator LED color when this stage is active",
    },
    "sensor.dpi.use_now": {"pt": "Usar este nível agora", "en": "Use this stage now"},
    "sensor.dpi.use_now_btn": {"pt": "Ativar agora", "en": "Apply now"},
    "sensor.dpi.use_now_sub": {
        "pt": "Define este nível como o DPI ativo do mouse",
        "en": "Sets this stage as the mouse's active DPI",
    },
    "sensor.dpi.in_use": {"pt": "● em uso", "en": "● active"},

    "sensor.dpiled.title": {"pt": "Luz do DPI", "en": "DPI indicator LED"},
    "sensor.dpiled.desc": {
        "pt": "Efeito visual do LED ao alternar o nível de DPI.",
        "en": "LED indicator behavior when switching DPI stages.",
    },
    "sensor.dpiled.effect": {"pt": "Efeito", "en": "Effect"},
    "sensor.dpiled.speed": {"pt": "Velocidade", "en": "Speed"},
    "sensor.dpiled.bright": {"pt": "Brilho", "en": "Brightness"},
    "dpiled.off": {"pt": "Desligado", "en": "Off"},
    "dpiled.steady": {"pt": "Luz fixa", "en": "Steady"},
    "dpiled.breathing": {"pt": "Pulsando", "en": "Breathing"},

    "sensor.rate.title": {"pt": "Taxa de resposta", "en": "Polling rate"},
    "sensor.rate.freq": {"pt": "Frequência", "en": "Frequency"},
    "sensor.rate.freq_sub": {
        "pt": "Também alterna pelos botões 3 + 5 do mouse",
        "en": "Can also be switched with mouse buttons 3 + 5",
    },

    "sensor.group.title": {"pt": "Sensor", "en": "Sensor"},
    "sensor.mode": {"pt": "Modo do sensor", "en": "Sensor mode"},
    "sensor.mode.lp": {"pt": "LP (baixo consumo)", "en": "LP (low power)"},
    "sensor.mode.hp": {"pt": "HP (alto desempenho)", "en": "HP (high performance)"},
    "sensor.mode.wired": {"pt": "Com fio", "en": "Wired"},
    "sensor.lod": {"pt": "Altura de corte (LOD)", "en": "Lift-off distance (LOD)"},
    "sensor.lod_sub": {
        "pt": "Distância em que o sensor para de rastrear ao levantar o mouse",
        "en": "Height at which the sensor stops tracking when lifted",
    },
    "lod.07": {"pt": "0,7 mm", "en": "0.7 mm"},
    "lod.1": {"pt": "1 mm", "en": "1 mm"},
    "lod.2": {"pt": "2 mm", "en": "2 mm"},
    "sensor.ripple": {"pt": "Controle de ondulação", "en": "Ripple control"},
    "sensor.ripple_sub": {
        "pt": "Suaviza o rastreio em altos DPI",
        "en": "Smooths out tracking jitter at high DPI",
    },
    "sensor.linear": {"pt": "Correção de linha", "en": "Angle snapping"},
    "sensor.linear_sub": {
        "pt": "Alinha traços quase retos (angle snapping)",
        "en": "Straightens nearly straight movements",
    },
    "sensor.sync": {"pt": "Motion Sync", "en": "Motion Sync"},
    "sensor.sync_sub": {
        "pt": "Sincroniza o sensor com a taxa de resposta",
        "en": "Synchronizes sensor polling with USB report rate",
    },
    "sensor.full": {"pt": "Desempenho máximo", "en": "Peak performance"},
    "sensor.full_sub": {
        "pt": "Mantém o sensor no máximo por um tempo depois de mover",
        "en": "Keeps the sensor at peak rate briefly after movement",
    },
    "sensor.full_dur": {
        "pt": "Duração do desempenho máximo",
        "en": "Peak performance duration",
    },

    # ---- Macros studio (redesigned)
    "macro.col.macros": {"pt": "Macros", "en": "Macros"},
    "macro.btn.new_short": {"pt": "Novo", "en": "New"},
    "macro.btn.new": {"pt": "Novo macro", "en": "New macro"},
    "macro.slots_used": {"pt": "{used} / {total}", "en": "{used} / {total}"},
    "macro.empty_list": {"pt": "Nenhum macro criado", "en": "No macros yet"},
    "macro.empty_list_sub": {
        "pt": "Clique em Novo para criar",
        "en": "Click New to create one",
    },
    "macro.welcome.title": {"pt": "Estúdio de Macros", "en": "Macro Studio"},
    "macro.welcome.desc": {
        "pt": "Crie sequências personalizadas de teclas, cliques e atrasos gravadas diretamente na memória do mouse. Até 16 macros com até 70 ações cada.",
        "en": "Create custom sequences of keystrokes, mouse clicks, and delays stored directly in onboard memory. Up to 16 macros with 70 actions each.",
    },
    "macro.welcome.cta": {"pt": "Criar primeiro macro", "en": "Create first macro"},
    "macro.name": {"pt": "Nome do macro", "en": "Macro name"},
    "macro.slot_cap": {
        "pt": "Slot {slot}  ·  {n} / 70 ações",
        "en": "Slot {slot}  ·  {n} / 70 actions",
    },
    "macro.slot_cap_dur": {
        "pt": "Slot {slot}  ·  {n} / 70 ações  ·  {ms} ms",
        "en": "Slot {slot}  ·  {n} / 70 actions  ·  {ms} ms",
    },
    "macro.unsaved": {"pt": "alterações não salvas", "en": "unsaved changes"},
    "macro.btn.revert": {"pt": "Desfazer", "en": "Revert"},
    "macro.toast.reverted": {"pt": "Alterações descartadas.", "en": "Changes reverted."},
    "macro.rec.start_short": {"pt": "Gravar", "en": "Record"},
    "macro.rec.stop_short": {"pt": "Parar", "en": "Stop"},
    "macro.rec.banner": {
        "pt": "Gravando teclado — pressione as teclas nesta janela e clique em Parar ao concluir.",
        "en": "Recording keyboard — press keys while this window is focused, then click Stop.",
    },
    "macro.timing.label": {"pt": "Atraso na gravação:", "en": "Recording delay:"},
    "macro.timing.realtime": {"pt": "Tempo real", "en": "Real-time"},
    "macro.timing.fixed": {"pt": "Fixo", "en": "Fixed"},
    "macro.btn.save_short": {"pt": "Salvar no mouse", "en": "Save to mouse"},
    "macro.timeline.empty": {"pt": "Nenhuma ação adicionada", "en": "No actions yet"},
    "macro.timeline.empty_sub": {
        "pt": "Clique em Gravar para capturar teclas ou use os botões abaixo para inserir cliques e atrasos.",
        "en": "Click Record to capture keystrokes or use the buttons below to insert clicks and delays.",
    },
    "macro.timeline.clear": {"pt": "Limpar", "en": "Clear"},
    "macro.ins.label": {"pt": "Inserir:", "en": "Insert:"},
    "macro.ins.delay": {"pt": "Atraso", "en": "Delay"},
    "macro.ins.key": {"pt": "Tecla", "en": "Key"},
    "macro.ins.lclick": {"pt": "Clique esq.", "en": "Left click"},
    "macro.ins.rclick": {"pt": "Clique dir.", "en": "Right click"},
    "macro.ins.mclick": {"pt": "Meio", "en": "Middle"},
    "macro.ins.more": {"pt": "Mais cliques", "en": "More clicks"},
    "macro.ev.press": {"pt": "Pressionar", "en": "Press"},
    "macro.ev.release": {"pt": "Soltar", "en": "Release"},
    "macro.ev.delay": {"pt": "Atraso", "en": "Delay"},
    "macro.ev.move_up": {"pt": "Mover para cima", "en": "Move up"},
    "macro.ev.move_down": {"pt": "Mover para baixo", "en": "Move down"},
    "macro.ev.duplicate": {"pt": "Duplicar ação", "en": "Duplicate action"},
    "macro.ev.remove": {"pt": "Remover ação", "en": "Remove action"},
    "macro.ev.delay_tip": {"pt": "Atraso após esta ação (ms)", "en": "Delay after this action (ms)"},
    "macro.actions_count": {"pt": "{n} ações", "en": "{n} actions"},
    "macro.actions_count_one": {"pt": "1 ação", "en": "1 action"},
    "macro.draft_sub": {"pt": "Rascunho (sem ações)", "en": "Draft (empty)"},
    "macro.toast.full": {
        "pt": "Todos os 16 slots de macro estão em uso.",
        "en": "All 16 macro slots are in use.",
    },
    "macro.toast.min": {
        "pt": "O macro precisa de pelo menos 2 ações para ser salvo.",
        "en": "A macro needs at least 2 actions to be saved.",
    },
    "macro.toast.max": {
        "pt": "O macro pode ter no máximo 70 ações.",
        "en": "A macro can have at most 70 actions.",
    },
    "macro.toast.saved": {"pt": "Macro salvo no mouse.", "en": "Macro saved to mouse."},
    "macro.toast.deleted": {"pt": "Macro excluído.", "en": "Macro deleted."},

    # ---- Lighting page
    "light.bar.title": {"pt": "Barra de LED", "en": "LED strip"},
    "light.bar.desc": {
        "pt": "Iluminação RGB lateral do mouse. Também alterna pelos botões 3 + 6.",
        "en": "Side RGB lighting on the mouse. Can also be switched with buttons 3 + 6.",
    },
    "light.mode.off": {"pt": "Desligado", "en": "Off"},
    "light.mode.rainbow_flow": {"pt": "Arco-íris em movimento", "en": "Flowing rainbow"},
    "light.mode.solid": {"pt": "Cor única", "en": "Solid color"},
    "light.mode.rainbow_static": {"pt": "Arco-íris fixo", "en": "Static rainbow"},
    "light.mode.neon": {"pt": "Neon", "en": "Neon"},
    "light.mode.rainbow_flash": {"pt": "Arco-íris piscando", "en": "Flashing rainbow"},
    "light.mode.colorful_static": {"pt": "Colorido fixo", "en": "Static multicolor"},

    "light.save.title": {"pt": "Economia de luz", "en": "Lighting power saving"},
    "light.save.desc": {
        "pt": "O tempo de inatividade até apagar os LEDs é configurado em Ajustes → Energia.",
        "en": "Idle timeout before LEDs turn off is configured in Settings → Power.",
    },
    "light.save.move": {
        "pt": "Apagar a luz ao mover o mouse",
        "en": "Turn off lighting while moving",
    },
    "light.save.move_sub": {
        "pt": "Economiza bateria desligando os LEDs durante o movimento",
        "en": "Saves battery by disabling LEDs while the mouse is moving",
    },

    "light.color.title": {"pt": "Cor da iluminação", "en": "Lighting color"},
    "light.color.desc": {
        "pt": "Aplicada aos efeitos de cor única e modos compatíveis.",
        "en": "Applied to solid color and compatible lighting modes.",
    },
    "light.color.selected": {"pt": "Cor ativa", "en": "Active color"},
    "light.color.r": {"pt": "Vermelho", "en": "Red"},
    "light.color.g": {"pt": "Verde", "en": "Green"},
    "light.color.b": {"pt": "Azul", "en": "Blue"},

    # ---- Settings page
    "set.buttons.title": {"pt": "Botões", "en": "Buttons"},
    "set.debounce": {"pt": "Tempo de debounce", "en": "Debounce time"},
    "set.debounce_sub": {
        "pt": "Valores muito baixos podem causar clique duplo acidental",
        "en": "Very low values may cause unintended double-clicking",
    },

    "set.power.title": {"pt": "Energia", "en": "Power"},
    "set.power.desc": {
        "pt": "Tempo sem movimento até apagar os LEDs e entrar em repouso profundo (padrão: 3 min).",
        "en": "Idle time before lighting turns off and mouse enters deep sleep (default: 3 min).",
    },
    "set.power.awake": {
        "pt": "Manter o mouse acordado por mais tempo",
        "en": "Keep mouse awake longer",
    },
    "set.power.awake_sub": {
        "pt": "Usa o tempo máximo (40 min). Consome mais bateria.",
        "en": "Uses maximum timeout (40 min). Consumes more battery.",
    },
    "set.power.sleep": {"pt": "Tempo até dormir", "en": "Sleep timeout"},
    "set.power.sleep_sub": {
        "pt": "Tempo parado até apagar a luz e entrar em repouso profundo",
        "en": "Idle time before lighting turns off and mouse enters deep sleep",
    },
    "set.power.custom_ms": {"pt": "{m} min {s} s (atual)", "en": "{m} min {s} s (current)"},
    "set.power.custom_m": {"pt": "{m} min (atual)", "en": "{m} min (current)"},

    "set.wireless.title": {"pt": "Conexão sem fio", "en": "Wireless"},
    "set.wireless.long_range": {"pt": "Modo de longo alcance", "en": "Long-range mode"},
    "set.wireless.long_range_sub": {
        "pt": "Aumenta o alcance e a resistência a interferências (receptor 2.4G)",
        "en": "Increases wireless range and interference resistance (2.4G receiver only)",
    },
    "set.wireless.toast_on": {
        "pt": "Modo de longo alcance ligado.",
        "en": "Long-range mode enabled.",
    },
    "set.wireless.toast_off": {
        "pt": "Modo de longo alcance desligado.",
        "en": "Long-range mode disabled.",
    },

    "set.device.title": {"pt": "Dispositivo", "en": "Device"},
    "set.device.conn": {"pt": "Conexão", "en": "Connection"},
    "set.device.usb": {"pt": "Cabo USB-C (com fio)", "en": "USB-C cable (wired)"},
    "set.device.dongle": {"pt": "Receptor 2.4G", "en": "2.4G Wireless Receiver"},
    "set.device.fw": {"pt": "Firmware", "en": "Firmware"},
    "set.device.id": {"pt": "Identificação", "en": "Identifier"},
    "set.device.type": {"pt": "tipo", "en": "type"},
    "set.device.batt": {"pt": "Bateria", "en": "Battery"},

    "set.sys.title": {"pt": "Sistema", "en": "System"},
    "set.sys.lang": {"pt": "Idioma", "en": "Language"},
    "set.sys.lang_sub": {
        "pt": "Idioma da interface do aplicativo",
        "en": "Application interface language",
    },
    "set.sys.autostart": {"pt": "Iniciar com o sistema", "en": "Start on login"},
    "set.sys.autostart_sub": {
        "pt": "Abre este configurador ao entrar na sessão",
        "en": "Launches this configurator when you log in",
    },
    "set.sys.autostart_missing": {
        "pt": "Instale o atalho do menu primeiro.",
        "en": "Install the desktop menu entry first.",
    },
    "set.sys.mouse.plasma": {
        "pt": "Configurações de mouse do Plasma",
        "en": "KDE Plasma mouse settings",
    },
    "set.sys.mouse.gnome": {
        "pt": "Configurações de mouse do GNOME",
        "en": "GNOME mouse settings",
    },
    "set.sys.mouse.xfce": {
        "pt": "Configurações de mouse do XFCE",
        "en": "XFCE mouse settings",
    },
    "set.sys.mouse.cinnamon": {
        "pt": "Configurações de mouse do Cinnamon",
        "en": "Cinnamon mouse settings",
    },
    "set.sys.mouse.mate": {
        "pt": "Configurações de mouse do MATE",
        "en": "MATE mouse settings",
    },
    "set.sys.mouse.lxqt": {
        "pt": "Configurações de mouse do LXQt",
        "en": "LXQt mouse settings",
    },
    "set.sys.mouse.windows": {
        "pt": "Configurações de mouse do Windows",
        "en": "Windows mouse settings",
    },
    "set.sys.mouse_sub": {
        "pt": "Velocidade do ponteiro, aceleração e botões do sistema",
        "en": "Pointer speed, acceleration, and system mouse options",
    },

    "set.cfg.title": {"pt": "Configuração", "en": "Configuration"},
    "set.cfg.export": {"pt": "Exportar configuração", "en": "Export configuration"},
    "set.cfg.export_sub": {
        "pt": "Salva um arquivo de backup da memória do mouse",
        "en": "Saves a backup file of mouse memory",
    },
    "set.cfg.export_toast": {
        "pt": "Configuração exportada.",
        "en": "Configuration exported.",
    },
    "set.cfg.import": {"pt": "Importar configuração", "en": "Import configuration"},
    "set.cfg.import_sub": {
        "pt": "Carrega um arquivo de backup salvo anteriormente",
        "en": "Loads a previously saved backup file",
    },
    "set.cfg.import_invalid": {
        "pt": "Arquivo inválido: o tamanho não confere com a configuração.",
        "en": "Invalid file: size does not match mouse configuration.",
    },
    "set.cfg.reset": {
        "pt": "Restaurar configuração original",
        "en": "Restore original configuration",
    },
    "set.cfg.reset_sub": {
        "pt": "Grava no mouse a configuração salva na primeira conexão",
        "en": "Writes back the configuration saved on first connection",
    },

    # ---- Keys / functions / media / modifiers
    "mod.rctrl": {"pt": "Ctrl dir.", "en": "R-Ctrl"},
    "mod.rshift": {"pt": "Shift dir.", "en": "R-Shift"},
    "mod.ralt": {"pt": "Alt dir.", "en": "R-Alt"},
    "mod.rwin": {"pt": "Win dir.", "en": "R-Win"},
    "key.space": {"pt": "Espaço", "en": "Space"},

    "ev.delay": {"pt": "Atraso {ms} ms", "en": "Delay {ms} ms"},
    "ev.key": {"pt": "tecla {code}", "en": "key {code}"},
    "ev.type_val": {"pt": "tipo {t} valor {v}", "en": "type {t} value {v}"},

    "fn.left": {"pt": "Botão esquerdo", "en": "Left click"},
    "fn.right": {"pt": "Botão direito", "en": "Right click"},
    "fn.middle": {"pt": "Botão do meio", "en": "Middle click"},
    "fn.back": {"pt": "Voltar", "en": "Back"},
    "fn.forward": {"pt": "Avançar", "en": "Forward"},
    "fn.rate": {"pt": "Alternar taxa de resposta", "en": "Cycle polling rate"},
    "fn.fire": {"pt": "Disparo rápido", "en": "Rapid fire"},
    "fn.combo": {"pt": "Combinação de teclas", "en": "Key combination"},
    "fn.disabled": {"pt": "Desativado", "en": "Disabled"},
    "fn.scroll_v": {"pt": "Rolagem cima/baixo", "en": "Vertical scroll"},
    "fn.scroll_h": {"pt": "Rolagem esquerda/direita", "en": "Horizontal scroll"},
    "fn.dpi": {"pt": "Trocar DPI", "en": "Switch DPI"},
    "fn.media": {"pt": "Tecla de mídia", "en": "Media key"},
    "fn.dpi_lock": {"pt": "Travar DPI", "en": "DPI lock"},
    "fn.macro": {"pt": "Macro", "en": "Macro"},

    "sub.dpi_loop": {"pt": "Alternar DPI", "en": "Cycle DPI"},
    "sub.dpi_up": {"pt": "DPI +", "en": "DPI +"},
    "sub.dpi_down": {"pt": "DPI −", "en": "DPI −"},
    "sub.scroll_left": {"pt": "Rolar para a esquerda", "en": "Scroll left"},
    "sub.scroll_right": {"pt": "Rolar para a direita", "en": "Scroll right"},
    "sub.scroll_up": {"pt": "Rolar para cima", "en": "Scroll up"},
    "sub.scroll_down": {"pt": "Rolar para baixo", "en": "Scroll down"},

    "media.player": {"pt": "Player de mídia", "en": "Media player"},
    "media.play_pause": {"pt": "Play/Pausa", "en": "Play/Pause"},
    "media.next": {"pt": "Próxima", "en": "Next track"},
    "media.prev": {"pt": "Anterior", "en": "Previous track"},
    "media.stop": {"pt": "Parar", "en": "Stop"},
    "media.mute": {"pt": "Mudo", "en": "Mute"},
    "media.vol_up": {"pt": "Volume +", "en": "Volume +"},
    "media.vol_down": {"pt": "Volume −", "en": "Volume −"},
    "media.email": {"pt": "E-mail", "en": "Email"},
    "media.calc": {"pt": "Calculadora", "en": "Calculator"},
    "media.computer": {"pt": "Meu computador", "en": "My Computer"},
    "media.home": {"pt": "Página inicial", "en": "Browser Home"},
    "media.search": {"pt": "Pesquisar", "en": "Search"},
    "media.br_fwd": {"pt": "Navegador: avançar", "en": "Browser: Forward"},
    "media.br_back": {"pt": "Navegador: voltar", "en": "Browser: Back"},
    "media.br_stop": {"pt": "Navegador: parar", "en": "Browser: Stop"},
    "media.br_refresh": {"pt": "Navegador: atualizar", "en": "Browser: Refresh"},
    "media.br_fav": {"pt": "Navegador: favoritos", "en": "Browser: Bookmarks"},

    "desc.media_prefix": {"pt": "Mídia: {name}", "en": "Media: {name}"},
    "desc.media_unknown": {"pt": "Mídia {usage}", "en": "Media {usage}"},
    "desc.combo_prefix": {"pt": "Combinação: {combo}", "en": "Shortcut: {combo}"},
    "desc.combo_empty": {
        "pt": "Combinação de teclas (vazia)",
        "en": "Key combination (empty)",
    },
    "desc.dpi_lock": {"pt": "Travar DPI em {dpi}", "en": "DPI lock at {dpi}"},
    "desc.unknown": {"pt": "Tipo {t} ({p1},{p2})", "en": "Type {t} ({p1},{p2})"},
}


def tr(key: str, **kwargs) -> str:
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(_lang) or entry.get("en") or entry.get("pt") or key
    return text.format(**kwargs) if kwargs else text

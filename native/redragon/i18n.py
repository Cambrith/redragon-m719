"""Internacionalização (Português / English) do configurador Redragon M719RGB-PRO V2."""
import locale
import os

LANGUAGES = [
    ("en", "English"),
    ("pt", "Português (Brasil)"),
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
        "pt": "Dispositivo em modo de repouso. Movimente o mouse para retomar a sincronização.",
        "en": "Device is in sleep mode. Move the mouse to resume synchronization.",
    },
    "batt.asleep": {"pt": "em repouso", "en": "sleeping"},
    "batt.tooltip": {"pt": "Bateria {pct}%  ·  {v:.2f} V", "en": "Battery {pct}%  ·  {v:.2f} V"},
    "batt.charging_suffix": {"pt": "  ·  carregando", "en": "  ·  charging"},

    "wait.searching.title": {"pt": "Buscando dispositivo…", "en": "Searching for device…"},
    "wait.searching.sub": {
        "pt": "Verificando o receptor sem fio 2.4G e a conexão USB-C.",
        "en": "Checking for the 2.4G wireless receiver and USB-C connection.",
    },
    "wait.reading.title": {"pt": "Carregando configurações", "en": "Loading configuration"},
    "wait.reading.sub": {
        "pt": "Sincronizando os perfis da memória interna do dispositivo…",
        "en": "Synchronizing profiles from onboard device memory…",
    },
    "wait.waking.title": {"pt": "Dispositivo em repouso", "en": "Device in sleep mode"},
    "wait.waking.sub": {
        "pt": "Movimente o mouse ou pressione qualquer botão para reativá-lo.",
        "en": "Move the mouse or press any button to wake it.",
    },
    "wait.offline.title": {"pt": "Dispositivo não encontrado", "en": "Device not found"},
    "wait.offline.lost": {
        "pt": "A conexão com o dispositivo foi interrompida.",
        "en": "Connection to the device was interrupted.",
    },

    # ---- Protocol & backend errors
    "err.generic": {"pt": "Erro: {e}", "en": "Error: {e}"},
    "err.save": {"pt": "Falha ao gravar alterações: {text}", "en": "Failed to save changes: {text}"},
    "err.device_access": {
        "pt": "Erro de acesso ao dispositivo: {e}",
        "en": "Device access error: {e}",
    },
    "err.not_found": {
        "pt": "Dispositivo ou receptor Redragon não detectado (USB 3554:F5D5 / 3554:F55E).",
        "en": "Redragon device or receiver not detected (USB 3554:F5D5 / 3554:F55E).",
    },
    "err.permission": {
        "pt": "Permissão negada ao acessar {path}. Instale a regra udev (70-redragon-m719.rules) e reconecte o dispositivo.",
        "en": "Permission denied accessing {path}. Install the udev rule (70-redragon-m719.rules) and reconnect the device.",
    },
    "err.hidapi_missing": {
        "pt": "Biblioteca hidapi não instalada. Execute: pip install hidapi",
        "en": "The hidapi library is not installed. Run: pip install hidapi",
    },
    "err.no_response": {
        "pt": "O dispositivo não respondeu ao comando {cmd}. Verifique se o mouse está ligado e ao alcance do receptor.",
        "en": "Device did not respond to command {cmd}. Verify that the mouse is powered on and within range.",
    },
    "err.verify_failed": {
        "pt": "Falha na verificação de integridade ao gravar no endereço {addr}.",
        "en": "Integrity verification failed while writing to address {addr}.",
    },
    "status.saved": {"pt": "Alterações salvas", "en": "Changes saved"},

    # ---- Common & dialogs
    "reset.no_backup": {
        "pt": "Nenhum backup original de fábrica foi encontrado.",
        "en": "No original factory backup was found.",
    },
    "reset.title": {
        "pt": "Restaurar configuração original?",
        "en": "Restore original configuration?",
    },
    "reset.body": {
        "pt": "Esta ação gravará no dispositivo o backup capturado na primeira conexão. Todas as personalizações atuais serão substituídas.",
        "en": "This will write back the backup captured on initial connection. All current customizations will be replaced.",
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
        "pt": "Registrar atalho de teclado",
        "en": "Record keyboard shortcut",
    },
    "combo.sub": {
        "pt": "Pressione até 3 teclas simultaneamente. Pressione Esc para cancelar.",
        "en": "Press up to 3 keys simultaneously. Press Esc to cancel.",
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
        "pt": "Selecione um botão na lista ou diretamente no diagrama para personalizar.",
        "en": "Select a button from the list or directly on the mouse diagram to customize.",
    },
    "buttons.edit.title": {"pt": "Atribuição do botão", "en": "Button assignment"},
    "buttons.edit.title_n": {"pt": "Botão {n}", "en": "Button {n}"},
    "buttons.field.function": {"pt": "Função", "en": "Action"},
    "buttons.field.option": {"pt": "Opção", "en": "Option"},
    "buttons.field.combo": {"pt": "Atalho de teclado", "en": "Keyboard shortcut"},
    "buttons.field.record": {"pt": "Registrar…", "en": "Record…"},
    "buttons.field.repeats": {"pt": "Repetições", "en": "Repeats"},
    "buttons.field.repeats_sub": {
        "pt": "0 = repetir continuamente enquanto pressionado",
        "en": "0 = repeat continuously while held",
    },
    "buttons.field.interval": {"pt": "Intervalo", "en": "Interval"},
    "buttons.field.interval_sub": {
        "pt": "Intervalo entre disparos (ms)",
        "en": "Delay between repeats (ms)",
    },
    "buttons.reset.title": {
        "pt": "Restaurar botões padrão",
        "en": "Reset default buttons",
    },
    "buttons.reset.sub": {
        "pt": "Restaura as funções padrão dos botões principais e laterais",
        "en": "Restores default assignments for primary and side buttons",
    },
    "buttons.reset.toast": {
        "pt": "Botões principais restaurados ao padrão de fábrica.",
        "en": "Primary buttons restored to factory defaults.",
    },
    "buttons.combo.none": {
        "pt": "Nenhum atalho definido",
        "en": "No shortcut assigned",
    },
    "buttons.macro.empty_slot": {"pt": "(slot {n})", "en": "(slot {n})"},
    "buttons.macro.none": {"pt": "(nenhum macro disponível)", "en": "(no macros available)"},

    # Official Redragon Invader Pro M719RGB-PRO V2 physical button names
    "phys.1": {"pt": "Botão esquerdo", "en": "Left button"},
    "phys.2": {"pt": "Botão direito", "en": "Right button"},
    "phys.3": {"pt": "Roda de rolagem", "en": "Scroll wheel"},
    "phys.4": {"pt": "Botão de disparo rápido", "en": "Rapid fire button"},
    "phys.5": {"pt": "Botão lateral avançar", "en": "Side forward button"},
    "phys.6": {"pt": "Botão lateral voltar", "en": "Side back button"},
    "phys.7": {"pt": "Botão DPI+", "en": "DPI+ button"},
    "phys.8": {"pt": "Botão DPI−", "en": "DPI− button"},

    # ---- Sensor page
    "sensor.dpi.title": {"pt": "Níveis de DPI", "en": "DPI stages"},
    "sensor.dpi.desc": {
        "pt": "Selecione um estágio para configurar. Os botões DPI+ e DPI− alternam entre os níveis ativos.",
        "en": "Select a stage to configure. The DPI+ and DPI− buttons cycle through active stages.",
    },
    "sensor.dpi.active_count": {"pt": "Níveis ativos", "en": "Active stages"},
    "sensor.dpi.active_count_sub": {
        "pt": "Quantidade de estágios disponíveis no dispositivo",
        "en": "Number of stages available on the device",
    },
    "sensor.dpi.selected": {"pt": "Sensibilidade do estágio selecionado", "en": "Selected stage sensitivity"},
    "sensor.dpi.range": {"pt": "Faixa de 100 a 16000 DPI", "en": "Range from 100 to 16000 DPI"},
    "sensor.dpi.color": {"pt": "Cor indicadora", "en": "Indicator color"},
    "sensor.dpi.color_sub": {
        "pt": "Cor do LED indicador quando este estágio estiver ativo",
        "en": "Indicator LED color when this stage is active",
    },
    "sensor.dpi.use_now": {"pt": "Ativar este estágio", "en": "Activate this stage"},
    "sensor.dpi.use_now_btn": {"pt": "Ativar agora", "en": "Apply now"},
    "sensor.dpi.use_now_sub": {
        "pt": "Define este estágio como o nível de DPI ativo no mouse",
        "en": "Sets this stage as the active DPI level on the mouse",
    },
    "sensor.dpi.in_use": {"pt": "● ativo", "en": "● active"},

    "sensor.dpiled.title": {"pt": "Indicador LED de DPI", "en": "DPI indicator LED"},
    "sensor.dpiled.desc": {
        "pt": "Comportamento do indicador luminoso ao alternar os níveis de DPI.",
        "en": "LED indicator behavior when switching DPI stages.",
    },
    "sensor.dpiled.effect": {"pt": "Efeito", "en": "Effect"},
    "sensor.dpiled.speed": {"pt": "Velocidade", "en": "Speed"},
    "sensor.dpiled.bright": {"pt": "Brilho", "en": "Brightness"},
    "dpiled.off": {"pt": "Desligado", "en": "Off"},
    "dpiled.steady": {"pt": "Luz contínua", "en": "Steady"},
    "dpiled.breathing": {"pt": "Respiração", "en": "Breathing"},

    "sensor.rate.title": {"pt": "Taxa de resposta", "en": "Polling rate"},
    "sensor.rate.freq": {"pt": "Frequência", "en": "Frequency"},
    "sensor.rate.freq_sub": {
        "pt": "Atalho físico no dispositivo: Roda de rolagem + Botão lateral avançar",
        "en": "Hardware shortcut: Scroll wheel + Side forward button",
    },

    "sensor.group.title": {"pt": "Sensor", "en": "Sensor"},
    "sensor.mode": {"pt": "Modo de operação", "en": "Operating mode"},
    "sensor.mode.lp": {"pt": "LP (baixo consumo)", "en": "LP (low power)"},
    "sensor.mode.hp": {"pt": "HP (alto desempenho)", "en": "HP (high performance)"},
    "sensor.mode.wired": {"pt": "Com fio", "en": "Wired"},
    "sensor.lod": {"pt": "Altura de corte (LOD)", "en": "Lift-off distance (LOD)"},
    "sensor.lod_sub": {
        "pt": "Distância em que o sensor interrompe o rastreamento ao erguer o mouse",
        "en": "Height at which the sensor stops tracking when lifted",
    },
    "lod.07": {"pt": "0,7 mm", "en": "0.7 mm"},
    "lod.1": {"pt": "1 mm", "en": "1 mm"},
    "lod.2": {"pt": "2 mm", "en": "2 mm"},
    "sensor.ripple": {"pt": "Controle de ondulação", "en": "Ripple control"},
    "sensor.ripple_sub": {
        "pt": "Reduz oscilações de rastreamento em níveis elevados de DPI",
        "en": "Smooths tracking jitter at high DPI levels",
    },
    "sensor.linear": {"pt": "Correção de ângulo", "en": "Angle snapping"},
    "sensor.linear_sub": {
        "pt": "Alinha trajetórias quase retas durante o movimento",
        "en": "Aligns nearly straight trajectories during movement",
    },
    "sensor.sync": {"pt": "Motion Sync", "en": "Motion Sync"},
    "sensor.sync_sub": {
        "pt": "Sincroniza a leitura do sensor com a taxa de resposta USB",
        "en": "Synchronizes sensor polling with the USB report rate",
    },
    "sensor.full": {"pt": "Desempenho máximo", "en": "Peak performance"},
    "sensor.full_sub": {
        "pt": "Mantém o sensor em desempenho máximo por um período após o movimento",
        "en": "Maintains peak sensor performance for a period after movement",
    },
    "sensor.full_dur": {
        "pt": "Duração em desempenho máximo",
        "en": "Peak performance duration",
    },

    # ---- Macros studio
    "macro.col.macros": {"pt": "Macros", "en": "Macros"},
    "macro.btn.new_short": {"pt": "Novo", "en": "New"},
    "macro.btn.new": {"pt": "Novo macro", "en": "New macro"},
    "macro.slots_used": {"pt": "{used} / {total}", "en": "{used} / {total}"},
    "macro.empty_list": {"pt": "Nenhum macro salvo", "en": "No saved macros"},
    "macro.empty_list_sub": {
        "pt": "Selecione Novo para criar uma sequência",
        "en": "Select New to create a sequence",
    },
    "macro.welcome.title": {"pt": "Estúdio de Macros", "en": "Macro Studio"},
    "macro.welcome.desc": {
        "pt": "Configure sequências personalizadas de teclas, cliques e atrasos gravadas diretamente na memória interna do dispositivo. Suporte para até 16 macros com até 70 ações cada.",
        "en": "Configure custom sequences of keystrokes, mouse clicks, and delays stored directly in onboard memory. Supports up to 16 macros with up to 70 actions each.",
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
    "macro.unsaved": {"pt": "alterações pendentes", "en": "unsaved changes"},
    "macro.btn.revert": {"pt": "Desfazer", "en": "Revert"},
    "macro.toast.reverted": {"pt": "Alterações descartadas.", "en": "Changes reverted."},
    "macro.rec.start_short": {"pt": "Gravar", "en": "Record"},
    "macro.rec.stop_short": {"pt": "Parar", "en": "Stop"},
    "macro.rec.banner": {
        "pt": "Captura de teclado ativa — pressione as teclas desejadas com esta janela em foco e selecione Parar ao concluir.",
        "en": "Keyboard capture active — press the desired keys while this window is focused, then select Stop when finished.",
    },
    "macro.timing.label": {"pt": "Intervalo na gravação:", "en": "Recording delay:"},
    "macro.timing.realtime": {"pt": "Tempo real", "en": "Real-time"},
    "macro.timing.fixed": {"pt": "Fixo", "en": "Fixed"},
    "macro.btn.save_short": {"pt": "Salvar no mouse", "en": "Save to mouse"},
    "macro.timeline.empty": {"pt": "Nenhuma ação adicionada", "en": "No actions added"},
    "macro.timeline.empty_sub": {
        "pt": "Selecione Gravar para capturar teclas ou utilize a barra inferior para inserir cliques, teclas e atrasos.",
        "en": "Select Record to capture keystrokes or use the toolbar below to insert clicks, keys, and delays.",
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
        "pt": "Todos os 16 slots de macro estão ocupados.",
        "en": "All 16 macro slots are in use.",
    },
    "macro.toast.min": {
        "pt": "O macro requer ao menos 2 ações para ser gravado.",
        "en": "A macro requires at least 2 actions to be saved.",
    },
    "macro.toast.max": {
        "pt": "O macro pode conter no máximo 70 ações.",
        "en": "A macro can contain at most 70 actions.",
    },
    "macro.toast.saved": {"pt": "Macro gravado na memória do mouse.", "en": "Macro saved to mouse memory."},
    "macro.toast.deleted": {"pt": "Macro excluído.", "en": "Macro deleted."},

    # ---- Lighting page
    "light.bar.title": {"pt": "Iluminação lateral (RGB)", "en": "Side RGB lighting"},
    "light.bar.desc": {
        "pt": "Configuração dos efeitos da barra lateral de LED. Atalho físico: Roda de rolagem + Botão lateral voltar.",
        "en": "Side LED strip effects configuration. Hardware shortcut: Scroll wheel + Side back button.",
    },
    "light.mode.off": {"pt": "Desligado", "en": "Off"},
    "light.mode.rainbow_flow": {"pt": "Arco-íris contínuo", "en": "Flowing rainbow"},
    "light.mode.solid": {"pt": "Cor sólida", "en": "Solid color"},
    "light.mode.rainbow_static": {"pt": "Arco-íris estático", "en": "Static rainbow"},
    "light.mode.neon": {"pt": "Neon", "en": "Neon"},
    "light.mode.rainbow_flash": {"pt": "Arco-íris intermitente", "en": "Flashing rainbow"},
    "light.mode.colorful_static": {"pt": "Multicolorido estático", "en": "Static multicolor"},

    "light.save.title": {"pt": "Economia de energia da iluminação", "en": "Lighting power management"},
    "light.save.desc": {
        "pt": "O tempo de inatividade para desligamento dos LEDs é definido em Ajustes → Energia.",
        "en": "The idle timeout for LED shutoff is configured under Settings → Power.",
    },
    "light.save.move": {
        "pt": "Desativar iluminação durante o movimento",
        "en": "Disable lighting during movement",
    },
    "light.save.move_sub": {
        "pt": "Reduz o consumo de bateria desligando os LEDs enquanto o mouse está em movimento",
        "en": "Reduces battery consumption by turning off LEDs while the mouse is moving",
    },

    "light.color.title": {"pt": "Cor da iluminação", "en": "Lighting color"},
    "light.color.desc": {
        "pt": "Aplicada aos efeitos de cor sólida e modos compatíveis.",
        "en": "Applied to solid color and compatible lighting modes.",
    },
    "light.color.selected": {"pt": "Cor selecionada", "en": "Selected color"},
    "light.color.r": {"pt": "Vermelho", "en": "Red"},
    "light.color.g": {"pt": "Verde", "en": "Green"},
    "light.color.b": {"pt": "Azul", "en": "Blue"},

    # ---- Settings page
    "set.buttons.title": {"pt": "Botões", "en": "Buttons"},
    "set.debounce": {"pt": "Tempo de debounce", "en": "Debounce time"},
    "set.debounce_sub": {
        "pt": "Valores muito reduzidos podem ocasionar duplo clique acidental",
        "en": "Very low values may cause unintended double-clicking",
    },

    "set.power.title": {"pt": "Energia", "en": "Power"},
    "set.power.desc": {
        "pt": "Tempo de inatividade até o desligamento dos LEDs e entrada em modo de repouso (padrão: 3 min).",
        "en": "Idle period before LEDs turn off and the device enters sleep mode (default: 3 min).",
    },
    "set.power.awake": {
        "pt": "Estender tempo de atividade",
        "en": "Extend active timeout",
    },
    "set.power.awake_sub": {
        "pt": "Define o limite máximo de inatividade (40 min). Aumenta o consumo de bateria.",
        "en": "Sets the maximum idle timeout (40 min). Increases battery consumption.",
    },
    "set.power.sleep": {"pt": "Tempo até repouso", "en": "Sleep timeout"},
    "set.power.sleep_sub": {
        "pt": "Período de inatividade antes de desligar os LEDs e entrar em repouso",
        "en": "Idle period before disabling LEDs and entering sleep mode",
    },
    "set.power.custom_ms": {"pt": "{m} min {s} s (atual)", "en": "{m} min {s} s (current)"},
    "set.power.custom_m": {"pt": "{m} min (atual)", "en": "{m} min (current)"},

    "set.wireless.title": {"pt": "Conexão sem fio", "en": "Wireless"},
    "set.wireless.long_range": {"pt": "Modo de longo alcance", "en": "Long-range mode"},
    "set.wireless.long_range_sub": {
        "pt": "Amplia o alcance e a imunidade a interferências (exclusivo do receptor 2.4G)",
        "en": "Extends wireless range and interference immunity (2.4G receiver only)",
    },
    "set.wireless.toast_on": {
        "pt": "Modo de longo alcance ativado.",
        "en": "Long-range mode enabled.",
    },
    "set.wireless.toast_off": {
        "pt": "Modo de longo alcance desativado.",
        "en": "Long-range mode disabled.",
    },

    "set.device.title": {"pt": "Dispositivo", "en": "Device"},
    "set.device.conn": {"pt": "Conexão", "en": "Connection"},
    "set.device.usb": {"pt": "Cabo USB-C (com fio)", "en": "USB-C cable (wired)"},
    "set.device.dongle": {"pt": "Receptor sem fio 2.4G", "en": "2.4G Wireless Receiver"},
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
    "set.sys.autostart": {"pt": "Iniciar com o sistema", "en": "Launch at system startup"},
    "set.sys.autostart_sub": {
        "pt": "Inicia o Invader Control automaticamente ao iniciar a sessão",
        "en": "Starts Invader Control automatically when signing in",
    },
    "set.sys.autostart_missing": {
        "pt": "Atalho de aplicativo não encontrado. Instale o lançador do menu antes de ativar.",
        "en": "Application launcher not found. Install the desktop entry before enabling.",
    },
    "set.sys.mouse": {
        "pt": "Configurações de mouse do sistema",
        "en": "System mouse settings",
    },
    "set.sys.mouse_sub": {
        "pt": "Velocidade do ponteiro, aceleração e preferências do sistema operacional",
        "en": "Pointer speed, acceleration, and operating system preferences",
    },

    "set.cfg.title": {"pt": "Configuração", "en": "Configuration"},
    "set.cfg.export": {"pt": "Exportar configuração", "en": "Export configuration"},
    "set.cfg.export_sub": {
        "pt": "Salva uma cópia de segurança da memória interna do dispositivo",
        "en": "Saves a backup copy of onboard device memory",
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
        "pt": "Arquivo inválido: o tamanho não corresponde à memória de configuração.",
        "en": "Invalid file: size does not match mouse configuration memory.",
    },
    "set.cfg.reset": {
        "pt": "Restaurar configuração original",
        "en": "Restore original configuration",
    },
    "set.cfg.reset_sub": {
        "pt": "Restaura a configuração original capturada na primeira conexão",
        "en": "Restores the original configuration captured on initial connection",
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

    "fn.left": {"pt": "Clique esquerdo", "en": "Left click"},
    "fn.right": {"pt": "Clique direito", "en": "Right click"},
    "fn.middle": {"pt": "Clique do meio", "en": "Middle click"},
    "fn.back": {"pt": "Voltar", "en": "Back"},
    "fn.forward": {"pt": "Avançar", "en": "Forward"},
    "fn.rate": {"pt": "Alternar taxa de resposta", "en": "Cycle polling rate"},
    "fn.fire": {"pt": "Disparo rápido", "en": "Rapid fire"},
    "fn.combo": {"pt": "Atalho de teclado", "en": "Keyboard shortcut"},
    "fn.disabled": {"pt": "Desativado", "en": "Disabled"},
    "fn.scroll_v": {"pt": "Rolagem vertical", "en": "Vertical scroll"},
    "fn.scroll_h": {"pt": "Rolagem horizontal", "en": "Horizontal scroll"},
    "fn.dpi": {"pt": "Controle de DPI", "en": "DPI control"},
    "fn.media": {"pt": "Controle de mídia", "en": "Media control"},
    "fn.dpi_lock": {"pt": "Trava de DPI", "en": "DPI lock"},
    "fn.macro": {"pt": "Macro", "en": "Macro"},

    "sub.dpi_loop": {"pt": "Alternar DPI", "en": "Cycle DPI"},
    "sub.dpi_up": {"pt": "DPI +", "en": "DPI +"},
    "sub.dpi_down": {"pt": "DPI −", "en": "DPI −"},
    "sub.scroll_left": {"pt": "Rolar para a esquerda", "en": "Scroll left"},
    "sub.scroll_right": {"pt": "Rolar para a direita", "en": "Scroll right"},
    "sub.scroll_up": {"pt": "Rolar para cima", "en": "Scroll up"},
    "sub.scroll_down": {"pt": "Rolar para baixo", "en": "Scroll down"},

    "media.player": {"pt": "Reprodutor de mídia", "en": "Media player"},
    "media.play_pause": {"pt": "Reproduzir/Pausar", "en": "Play/Pause"},
    "media.next": {"pt": "Próxima faixa", "en": "Next track"},
    "media.prev": {"pt": "Faixa anterior", "en": "Previous track"},
    "media.stop": {"pt": "Parar", "en": "Stop"},
    "media.mute": {"pt": "Silenciar", "en": "Mute"},
    "media.vol_up": {"pt": "Aumentar volume", "en": "Volume +"},
    "media.vol_down": {"pt": "Diminuir volume", "en": "Volume −"},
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
    "desc.combo_prefix": {"pt": "Atalho: {combo}", "en": "Shortcut: {combo}"},
    "desc.combo_empty": {
        "pt": "Atalho de teclado (vazio)",
        "en": "Keyboard shortcut (empty)",
    },
    "desc.dpi_lock": {"pt": "Trava de DPI ({dpi})", "en": "DPI lock ({dpi})"},
    "desc.unknown": {"pt": "Tipo {t} ({p1},{p2})", "en": "Type {t} ({p1},{p2})"},
}


def tr(key: str, **kwargs) -> str:
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(_lang) or entry.get("en") or entry.get("pt") or key
    return text.format(**kwargs) if kwargs else text

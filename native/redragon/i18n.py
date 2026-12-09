"""Internationalization (English (United States) / 简体中文（中国） / Português (Brasil)) for Invader Control."""
import math

LANGUAGES = [
    ("en", "English (United States)"),
    ("zh", "简体中文（中国）"),
    ("pt", "Português (Brasil)"),
]


def detect_default_lang() -> str:
    """Default application language for fresh installations is English."""
    return "en"


_lang = detect_default_lang()


def get_lang() -> str:
    return _lang


def set_lang(code: str) -> str:
    global _lang
    norm = (code or "").strip().lower().replace("_", "-")
    if norm.startswith("pt"):
        _lang = "pt"
    elif norm.startswith("zh"):
        _lang = "zh"
    else:
        _lang = "en"
    return _lang


STRINGS = {
    # ---- Tabs & window
    "tab.buttons": {"en": "Buttons", "pt": "Botões", "zh": "按键"},
    "tab.sensor": {"en": "Sensor", "pt": "Sensor", "zh": "传感器"},
    "tab.macros": {"en": "Macros", "pt": "Macros", "zh": "宏"},
    "tab.light": {"en": "Lighting", "pt": "Iluminação", "zh": "灯光"},
    "tab.settings": {"en": "Settings", "pt": "Ajustes", "zh": "设置"},

    # ---- Duration units (value stored in hardware as multiples of 10 seconds)
    "dur.s": {"en": "{s} s", "pt": "{s} s", "zh": "{s} 秒"},
    "dur.m": {"en": "{m} min", "pt": "{m} min", "zh": "{m} 分钟"},
    "dur.ms": {"en": "{m} min {s} s", "pt": "{m} min {s} s", "zh": "{m} 分 {s} 秒"},

    # ---- Banners & connection states
    "banner.asleep": {
        "en": "Mouse is asleep or powered off. Move it, press any button, or check the power switch to resume syncing.",
        "pt": "Mouse desligado ou em repouso. Movimente-o, pressione qualquer botão ou verifique a chave liga/desliga para retomar a sincronização.",
        "zh": "鼠标已关闭或处于休眠状态。请移动鼠标、按下任意按键或检查电源开关以恢复同步。",
    },
    "banner.bluetooth": {
        "en": "Bluetooth · Settings cannot be saved over Bluetooth. Changes made here are queued and synced automatically when you switch to the wireless receiver or USB.",
        "pt": "Bluetooth · O firmware não grava por Bluetooth. As alterações feitas aqui ficam na fila e são sincronizadas automaticamente ao mudar para o receptor sem fio ou cabo USB.",
        "zh": "蓝牙 · 固件不支持通过蓝牙写入。此处的修改将暂存至队列，切换至无线接收器或 USB 后自动同步至鼠标。",
    },
    "banner.bluetooth_staged": {
        "en": "Bluetooth · Changes queued. Switch to the wireless receiver or connect the USB cable to sync them to the mouse automatically.",
        "pt": "Bluetooth · Alterações na fila prontas para gravar. Mude para o receptor sem fio ou conecte o cabo USB para aplicar automaticamente no mouse.",
        "zh": "蓝牙 · 有待同步的修改。请切换至无线接收器或连接 USB 数据线以自动写入鼠标。",
    },
    "banner.bluetooth_nocache": {
        "en": "Connected via Bluetooth. Connect once via the wireless receiver or USB cable to load onboard settings and enable editing.",
        "pt": "Conectado via Bluetooth. Conecte uma vez pelo receptor sem fio ou cabo USB para ler a memória interna e liberar a edição.",
        "zh": "已通过蓝牙连接。请先通过无线接收器或 USB 连接一次以读取板载内存并解锁编辑。",
    },
    "banner.bt_discard": {"en": "Discard queue", "pt": "Descartar fila", "zh": "清空队列"},
    "bt.staged.discarded": {
        "en": "Queued Bluetooth changes discarded.",
        "pt": "Alterações na fila do Bluetooth descartadas.",
        "zh": "已清空蓝牙待同步队列中的修改。",
    },
    "bt.staged.synced": {
        "en": "Queued Bluetooth changes synced to the mouse.",
        "pt": "Alterações da fila Bluetooth gravadas no mouse com sucesso.",
        "zh": "蓝牙待同步队列中的修改已成功写入鼠标。",
    },
    "bt.staged.sync_failed": {
        "en": "Failed to sync queued Bluetooth changes: {text}",
        "pt": "Falha ao gravar a fila do Bluetooth: {text}",
        "zh": "写入蓝牙待同步队列失败：{text}",
    },
    "bt.staged.queued": {
        "en": "Change queued. It will sync automatically over the wireless receiver or USB.",
        "pt": "Alteração na fila. Ela será gravada ao conectar pelo receptor sem fio ou cabo USB.",
        "zh": "修改已加入队列，切换至无线接收器或 USB 后将自动写入。",
    },
    "pill.bt": {"en": "Bluetooth", "pt": "Bluetooth", "zh": "蓝牙"},
    "pill.bt_queue": {"en": "BT · Pending", "pt": "BT · Fila", "zh": "蓝牙 · 待同步"},
    "pill.asleep": {"en": "Asleep", "pt": "Repouso", "zh": "休眠中"},
    "notice.bt.title": {
        "en": "Bluetooth mode",
        "pt": "Modo Bluetooth",
        "zh": "蓝牙模式",
    },
    "notice.bt.body": {
        "en": "The mouse firmware does not support saving settings over Bluetooth. Your changes are queued and will sync automatically when you switch to the wireless receiver or plug in the USB cable (works in any switch position).",
        "pt": "O firmware não grava por Bluetooth. Suas alterações ficam salvas na fila e são aplicadas automaticamente ao mudar para o receptor sem fio ou conectar o cabo USB (funciona em qualquer posição da chave).",
        "zh": "固件不支持通过蓝牙写入。您的修改将保存在队列中，切换至无线接收器或连接 USB 数据线后（任意开关位置均有效）自动写入鼠标。",
    },
    "notice.bt.body_dongle": {
        "en": "The mouse firmware does not support saving settings over Bluetooth. The wireless receiver is already connected: slide the bottom switch to 2.4G or plug in the USB cable (works in any switch position) to sync queued changes.",
        "pt": "O firmware não grava por Bluetooth. O receptor sem fio já está conectado: basta mover a chave inferior para 2.4G ou conectar o cabo USB (funciona em qualquer posição) para gravar a fila.",
        "zh": "固件不支持通过蓝牙写入。检测到无线接收器已插入，只需将底部开关拨至 2.4G，或在任意开关位置插入 USB 数据线即可自动同步队列中的修改。",
    },
    "notice.bt_nocache.title": {
        "en": "Bluetooth connected",
        "pt": "Bluetooth conectado",
        "zh": "已连接蓝牙",
    },
    "notice.bt_nocache.body": {
        "en": "Connect once via the wireless receiver or USB cable (works in any switch position) to load onboard settings and enable queued editing.",
        "pt": "Conecte uma vez pelo receptor sem fio ou cabo USB (funciona em qualquer posição da chave) para ler a memória interna e liberar a edição em fila.",
        "zh": "请先通过无线接收器或 USB（任意开关位置均可）连接一次，读取板载内存后即可启用蓝牙队列编辑。",
    },
    "notice.bt_nocache.body_dongle": {
        "en": "The wireless receiver is already connected: slide the bottom switch to 2.4G once (or plug in the USB cable) to load onboard settings and enable queued editing.",
        "pt": "O receptor sem fio já está conectado: mova a chave para 2.4G uma vez (ou conecte o cabo USB) para ler a memória interna e liberar a edição em fila.",
        "zh": "检测到无线接收器已插入，将底部开关拨至 2.4G 一次（或插入 USB 数据线）即可读取板载内存并启用蓝牙队列编辑。",
    },
    "notice.bt_queued.title": {
        "en": "Change added to queue",
        "pt": "Alteração adicionada à fila",
        "zh": "修改已加入同步队列",
    },
    "notice.bt_queued.body": {
        "en": "Switch to the wireless receiver or plug in the USB cable whenever you're ready to sync it to the mouse.",
        "pt": "Mude para o receptor sem fio ou conecte o cabo USB quando quiser gravar automaticamente no mouse.",
        "zh": "准备就绪后切换至无线接收器或连接 USB 数据线即可自动写入鼠标。",
    },
    "notice.bt_queued.body_dongle": {
        "en": "The wireless receiver is already connected: slide the bottom switch to 2.4G or plug in the USB cable (any switch position) to sync it to the mouse.",
        "pt": "O receptor sem fio já está conectado: mova a chave inferior para 2.4G ou conecte o cabo USB (em qualquer posição) para gravar no mouse.",
        "zh": "无线接收器已就绪，将底部开关拨至 2.4G 或在任意开关位置插入 USB 数据线即可写入鼠标。",
    },
    "notice.bt_synced.title": {
        "en": "Queue synced to mouse",
        "pt": "Fila gravada no mouse",
        "zh": "队列已同步至鼠标",
    },
    "notice.bt_synced.body": {
        "en": "All changes queued in Bluetooth mode have been synced and verified.",
        "pt": "Todas as alterações preparadas no modo Bluetooth foram gravadas com sucesso.",
        "zh": "在蓝牙模式下准备的所有修改均已成功写入并校验完成。",
    },
    "notice.asleep.title": {
        "en": "Mouse asleep or powered off",
        "pt": "Mouse desligado ou em repouso",
        "zh": "鼠标已关闭或休眠",
    },
    "notice.asleep.body": {
        "en": "Move the mouse, press any button, or check the power switch to resume syncing.",
        "pt": "Movimente o mouse, pressione qualquer botão ou verifique a chave liga/desliga para retomar a sincronização.",
        "zh": "请移动鼠标、按下任意按键或检查底部电源开关以恢复实时同步。",
    },
    "chip.tip.click_details": {
        "en": "Click to view details",
        "pt": "Clique para ver detalhes",
        "zh": "点击查看详情",
    },
    "chip.tip.click_queue": {
        "en": "Click to view or discard queue",
        "pt": "Clique para ver ou descartar a fila",
        "zh": "点击查看或清空队列",
    },
    "chip.tip.click_device": {
        "en": "Click to view device info",
        "pt": "Clique para ver informações do dispositivo",
        "zh": "点击查看设备信息",
    },
    "chip.tip.usb_with_dongle": {
        "en": "USB cable (active)  ·  Wireless receiver ready (standby)",
        "pt": "Cabo USB (ativo)  ·  Receptor sem fio pronto (em espera)",
        "zh": "USB 数据线（当前）  ·  无线接收器已就绪（待机）",
    },
    "chip.tip.bt_with_dongle": {
        "en": "Bluetooth (active)  ·  Wireless receiver ready (standby)",
        "pt": "Bluetooth (ativo)  ·  Receptor sem fio pronto (em espera)",
        "zh": "蓝牙（当前）  ·  无线接收器已就绪（待机）",
    },
    "chip.tip.reading": {
        "en": "Loading configuration…",
        "pt": "Carregando configurações…",
        "zh": "正在读取配置…",
    },
    "notice.close": {"en": "Dismiss", "pt": "Fechar", "zh": "关闭"},
    "batt.asleep": {"en": "asleep", "pt": "em repouso", "zh": "休眠中"},
    "batt.tooltip": {
        "en": "Battery {pct}%  ·  {v}",
        "pt": "Bateria {pct}%  ·  {v}",
        "zh": "电量 {pct}%  ·  {v}",
    },
    "batt.tooltip_novolt": {
        "en": "Battery {pct}%",
        "pt": "Bateria {pct}%",
        "zh": "电量 {pct}%",
    },
    "batt.charging_suffix": {
        "en": "  ·  charging",
        "pt": "  ·  carregando",
        "zh": "  ·  充电中",
    },
    "batt.full_suffix": {
        "en": "  ·  fully charged",
        "pt": "  ·  carga completa",
        "zh": "  ·  已充满",
    },
    "batt.state.charging": {"en": "Charging", "pt": "Carregando", "zh": "充电中"},
    "batt.state.full": {"en": "Fully charged", "pt": "Carga completa", "zh": "已充满"},
    "batt.state.discharging": {"en": "On battery", "pt": "Em uso", "zh": "使用中"},
    "batt.state.asleep": {"en": "Asleep", "pt": "Em repouso", "zh": "休眠中"},
    "batt.source.voltage": {
        "en": "Li-ion curve",
        "pt": "Curva Li-ion",
        "zh": "锂电池曲线",
    },
    "batt.source.ble": {
        "en": "BLE telemetry (firmware estimate)",
        "pt": "Telemetria BLE (estimativa do firmware)",
        "zh": "BLE 遥测（固件估算）",
    },

    "wait.searching.title": {
        "en": "Searching for device…",
        "pt": "Buscando dispositivo…",
        "zh": "正在搜索设备…",
    },
    "wait.searching.sub": {
        "en": "Checking for the wireless receiver, USB cable, or Bluetooth.",
        "pt": "Verificando receptor sem fio, cabo USB ou Bluetooth.",
        "zh": "正在检测无线接收器、USB 有线或蓝牙连接。",
    },
    "wait.reading.title": {
        "en": "Loading configuration",
        "pt": "Carregando configurações",
        "zh": "正在读取配置",
    },
    "wait.reading.sub": {
        "en": "Reading onboard profiles from the mouse…",
        "pt": "Sincronizando os perfis da memória interna do dispositivo…",
        "zh": "正在同步鼠标板载内存配置…",
    },
    "wait.waking.title": {
        "en": "Mouse asleep or powered off",
        "pt": "Mouse desligado ou em repouso",
        "zh": "鼠标已关闭或处于休眠状态",
    },
    "wait.waking.sub": {
        "en": "The wireless receiver is connected, but the mouse isn't responding. It may be powered off, asleep, or out of battery. Move it, press a button, check the switch, or connect the USB cable.",
        "pt": "O receptor sem fio está conectado, mas o mouse não responde. Ele pode estar desligado, em repouso ou descarregado. Movimente-o, pressione um botão, verifique a chave ou conecte o cabo USB.",
        "zh": "已检测到无线接收器，但鼠标未响应。鼠标可能已关机、处于休眠状态或电量耗尽。请移动鼠标、按下任意按键、检查电源开关或连接 USB 数据线。",
    },
    "wait.offline.title": {
        "en": "Device not found",
        "pt": "Dispositivo não encontrado",
        "zh": "未检测到设备",
    },
    "wait.offline.lost": {
        "en": "Connection to the device was interrupted.",
        "pt": "A conexão com o dispositivo foi interrompida.",
        "zh": "与设备的连接已断开。",
    },

    # ---- Protocol & backend errors
    "err.generic": {"en": "Error: {e}", "pt": "Erro: {e}", "zh": "错误：{e}"},
    "err.save": {
        "en": "Failed to save changes: {text}",
        "pt": "Falha ao gravar alterações: {text}",
        "zh": "写入更改失败：{text}",
    },
    "err.device_access": {
        "en": "Device access error: {e}",
        "pt": "Erro de acesso ao dispositivo: {e}",
        "zh": "设备访问错误：{e}",
    },
    "err.not_found": {
        "en": "Connect the wireless receiver, USB cable, or pair via Bluetooth.",
        "pt": "Conecte o receptor sem fio, o cabo USB ou pareie por Bluetooth.",
        "zh": "请连接无线接收器、USB 数据线，或通过蓝牙配对。",
    },
    "err.permission": {
        "en": "Permission denied accessing {path}. Install the udev rule (68-redragon-m719.rules) and reconnect the device.",
        "pt": "Permissão negada ao acessar {path}. Instale a regra udev (68-redragon-m719.rules) e reconecte o dispositivo.",
        "zh": "访问 {path} 权限不足。请安装 udev 规则（68-redragon-m719.rules）并重新插拔设备。",
    },
    "err.hidapi_missing": {
        "en": "The hidapi library is not installed. Run: pip install hidapi",
        "pt": "Biblioteca hidapi não instalada. Execute: pip install hidapi",
        "zh": "未安装 hidapi 库。请运行：pip install hidapi",
    },
    "err.no_response": {
        "en": "Device did not respond to command {cmd}. Verify that the mouse is powered on and within range.",
        "pt": "O dispositivo não respondeu ao comando {cmd}. Verifique se o mouse está ligado e ao alcance do receptor.",
        "zh": "设备未响应命令 {cmd}。请确认鼠标已开启并处于接收器有效范围内。",
    },
    "err.verify_failed": {
        "en": "Integrity verification failed while writing to address {addr}.",
        "pt": "Falha na verificação de integridade ao gravar no endereço {addr}.",
        "zh": "写入地址 {addr} 时数据校验失败。",
    },
    "status.saved": {"en": "Changes saved", "pt": "Alterações salvas", "zh": "已保存"},

    # ---- Common & dialogs
    "reset.no_backup": {
        "en": "No original factory backup was found.",
        "pt": "Nenhum backup original de fábrica foi encontrado.",
        "zh": "未找到初始出厂备份文件。",
    },
    "reset.title": {
        "en": "Restore original configuration?",
        "pt": "Restaurar configuração original?",
        "zh": "恢复出厂配置？",
    },
    "reset.body": {
        "en": "This will restore the factory backup captured on first connection. All current customizations will be overwritten.",
        "pt": "Esta ação gravará no dispositivo o backup capturado na primeira conexão. Todas as personalizações atuais serão substituídas.",
        "zh": "此操作将把首次连接时自动备份的配置写回鼠标，当前的所有自定义设置将被覆盖。",
    },
    "common.cancel": {"en": "Cancel", "pt": "Cancelar", "zh": "取消"},
    "common.apply": {"en": "Apply", "pt": "Aplicar", "zh": "应用"},
    "common.restore": {"en": "Restore", "pt": "Restaurar", "zh": "恢复"},
    "common.delete": {"en": "Delete", "pt": "Excluir", "zh": "删除"},
    "common.insert": {"en": "Insert", "pt": "Inserir", "zh": "插入"},
    "common.open": {"en": "Open", "pt": "Abrir", "zh": "打开"},
    "common.export": {"en": "Export…", "pt": "Exportar…", "zh": "导出…"},
    "common.import": {"en": "Import…", "pt": "Importar…", "zh": "导入…"},

    "combo.title": {
        "en": "Record keyboard shortcut",
        "pt": "Gravar atalho de teclado",
        "zh": "录制键盘快捷键",
    },
    "combo.sub": {
        "en": "Press up to 3 keys simultaneously. Press Esc to cancel.",
        "pt": "Pressione até 3 teclas simultaneamente. Pressione Esc para cancelar.",
        "zh": "最多同时按下 3 个按键，按 Esc 取消。",
    },

    # ---- Custom Color Picker
    "color.title": {"en": "Select color", "pt": "Selecionar cor", "zh": "选择颜色"},
    "color.hex": {"en": "HEX", "pt": "HEX", "zh": "HEX"},
    "color.alpha": {"en": "A (%)", "pt": "A (%)", "zh": "不透明度（%）"},
    "color.mode.rgb": {"en": "RGB", "pt": "RGB", "zh": "RGB"},
    "color.mode.rgba": {"en": "RGBA", "pt": "RGBA", "zh": "RGBA"},
    "color.copy_hex": {"en": "Copy HEX", "pt": "Copiar HEX", "zh": "复制 HEX"},
    "color.copy_rgb": {"en": "Copy RGB", "pt": "Copiar RGB", "zh": "复制 RGB"},
    "color.copy_rgba": {"en": "Copy RGBA", "pt": "Copiar RGBA", "zh": "复制 RGBA"},
    "color.copied": {"en": "Copied", "pt": "Copiado", "zh": "已复制"},
    "color.alpha_tip": {
        "en": "Adjusts LED intensity when applied to the mouse",
        "pt": "Ajusta a intensidade do LED ao aplicar no mouse",
        "zh": "应用到鼠标时按不透明度调节灯光亮度",
    },
    "color.quick": {"en": "QUICK COLORS", "pt": "CORES RÁPIDAS", "zh": "预设颜色"},

    # ---- Buttons page & MousePhoto
    "buttons.layout_tag": {
        "en": "INTERACTIVE LAYOUT",
        "pt": "DIAGRAMA INTERATIVO",
        "zh": "交互式按键分布图",
    },
    "buttons.group.title": {
        "en": "Button mapping",
        "pt": "Mapeamento de botões",
        "zh": "按键映射",
    },
    "buttons.group.desc": {
        "en": "Select a button from the list or directly on the mouse diagram to customize.",
        "pt": "Selecione um botão na lista ou diretamente no diagrama para personalizar.",
        "zh": "在列表中或直接在图示上选择需要自定义的按键。",
    },
    "buttons.edit.title": {
        "en": "Button assignment",
        "pt": "Atribuição do botão",
        "zh": "按键功能",
    },
    "buttons.edit.title_n": {"en": "Button {n}", "pt": "Botão {n}", "zh": "按键 {n}"},
    "buttons.field.function": {"en": "Action", "pt": "Função", "zh": "功能"},
    "buttons.field.option": {"en": "Option", "pt": "Opção", "zh": "选项"},
    "buttons.field.combo": {"en": "Keyboard shortcut", "pt": "Atalho de teclado", "zh": "键盘快捷键"},
    "buttons.field.record": {"en": "Record…", "pt": "Gravar…", "zh": "录制…"},
    "buttons.field.repeats": {"en": "Repeats", "pt": "Repetições", "zh": "连发次数"},
    "buttons.field.repeats_sub": {
        "en": "0 = repeat continuously while held",
        "pt": "0 = repetir continuamente enquanto pressionado",
        "zh": "0 = 按住期间持续连发",
    },
    "buttons.field.interval": {"en": "Interval", "pt": "Intervalo", "zh": "触发间隔"},
    "buttons.field.interval_sub": {
        "en": "Delay between clicks (ms)",
        "pt": "Atraso entre disparos (ms)",
        "zh": "每次连发之间的延迟（ms）",
    },
    "buttons.reset.title": {
        "en": "Reset default buttons",
        "pt": "Restaurar botões padrão",
        "zh": "恢复默认按键",
    },
    "buttons.reset.sub": {
        "en": "Restores default assignments for primary and side buttons",
        "pt": "Restaura as funções padrão dos botões principais e laterais",
        "zh": "恢复主键及侧键的出厂默认功能",
    },
    "buttons.reset.toast": {
        "en": "Primary buttons restored to factory defaults.",
        "pt": "Botões principais restaurados ao padrão de fábrica.",
        "zh": "主要按键已恢复为出厂默认设置。",
    },
    "buttons.combo.none": {
        "en": "No shortcut assigned",
        "pt": "Nenhum atalho definido",
        "zh": "未设置快捷键",
    },
    "buttons.macro.empty_slot": {"en": "(slot {n})", "pt": "(slot {n})", "zh": "（槽位 {n}）"},
    "buttons.macro.none": {
        "en": "(no macros available)",
        "pt": "(nenhum macro disponível)",
        "zh": "（暂无可用宏）",
    },

    # Official physical button names
    "phys.1": {"en": "Left button", "pt": "Botão esquerdo", "zh": "左键"},
    "phys.2": {"en": "Right button", "pt": "Botão direito", "zh": "右键"},
    "phys.3": {"en": "Scroll wheel", "pt": "Roda de rolagem", "zh": "滚轮"},
    "phys.4": {"en": "Rapid fire button", "pt": "Botão de disparo rápido", "zh": "火力键"},
    "phys.5": {"en": "Side forward button", "pt": "Botão lateral avançar", "zh": "左侧前进键"},
    "phys.6": {"en": "Side back button", "pt": "Botão lateral voltar", "zh": "左侧后退键"},
    "phys.7": {"en": "DPI+ button", "pt": "Botão DPI+", "zh": "DPI+ 键"},
    "phys.8": {"en": "DPI− button", "pt": "Botão DPI−", "zh": "DPI− 键"},

    # ---- Sensor page
    "sensor.dpi.title": {"en": "DPI stages", "pt": "Níveis de DPI", "zh": "DPI 档位"},
    "sensor.dpi.desc": {
        "en": "Select a stage to configure. The DPI+ and DPI− buttons cycle through active stages.",
        "pt": "Selecione um nível para configurar. Os botões DPI+ e DPI− alternam entre os níveis ativos.",
        "zh": "选择一个档位进行调节。可通过鼠标上的 DPI+ 与 DPI− 按键循环切换已启用的档位。",
    },
    "sensor.dpi.active_count": {"en": "Active stages", "pt": "Níveis ativos", "zh": "启用档位数"},
    "sensor.dpi.active_count_sub": {
        "en": "Number of stages available on the device",
        "pt": "Quantidade de níveis disponíveis no mouse",
        "zh": "鼠标上可循环切换的 DPI 档位数量",
    },
    "sensor.dpi.selected": {
        "en": "Selected stage sensitivity",
        "pt": "Sensibilidade do nível selecionado",
        "zh": "当前档位灵敏度",
    },
    "sensor.dpi.range": {
        "en": "Range: 100 to 16,000 DPI",
        "pt": "Faixa de 100 a 16.000 DPI",
        "zh": "可调范围：100 至 16000 DPI",
    },
    "sensor.dpi.color": {"en": "Indicator color", "pt": "Cor indicadora", "zh": "指示灯颜色"},
    "sensor.dpi.color_sub": {
        "en": "Indicator LED color when this stage is active",
        "pt": "Cor do LED indicador quando este nível estiver ativo",
        "zh": "激活此 DPI 档位时指示灯显示的颜色",
    },
    "sensor.dpi.use_now": {
        "en": "Activate this stage",
        "pt": "Ativar este nível",
        "zh": "立即启用此档位",
    },
    "sensor.dpi.use_now_btn": {"en": "Apply now", "pt": "Ativar agora", "zh": "立即应用"},
    "sensor.dpi.use_now_sub": {
        "en": "Sets this stage as the active DPI level on the mouse",
        "pt": "Define este nível como o DPI ativo no mouse",
        "zh": "将此档位设为鼠标当前生效的 DPI",
    },
    "sensor.dpi.in_use": {"en": "● active", "pt": "● ativo", "zh": "● 当前"},

    "sensor.dpiled.title": {"en": "DPI indicator LED", "pt": "Indicador LED de DPI", "zh": "DPI 指示灯"},
    "sensor.dpiled.desc": {
        "en": "LED indicator behavior when switching DPI stages.",
        "pt": "Comportamento do indicador luminoso ao alternar os níveis de DPI.",
        "zh": "切换 DPI 档位时指示灯的发光模式。",
    },
    "sensor.dpiled.effect": {"en": "Effect", "pt": "Efeito", "zh": "灯效"},
    "sensor.dpiled.speed": {"en": "Speed", "pt": "Velocidade", "zh": "速度"},
    "sensor.dpiled.bright": {"en": "Brightness", "pt": "Brilho", "zh": "亮度"},
    "dpiled.off": {"en": "Off", "pt": "Desligado", "zh": "关闭"},
    "dpiled.steady": {"en": "Steady", "pt": "Luz contínua", "zh": "常亮"},
    "dpiled.breathing": {"en": "Breathing", "pt": "Respiração", "zh": "呼吸"},

    "sensor.rate.title": {"en": "Polling rate", "pt": "Taxa de resposta", "zh": "回报率"},
    "sensor.rate.freq": {"en": "Frequency", "pt": "Frequência", "zh": "频率"},
    "sensor.rate.freq_sub": {
        "en": "Hardware shortcut: Scroll wheel + Side forward button",
        "pt": "Atalho físico no dispositivo: Roda de rolagem + Botão lateral avançar",
        "zh": "硬件快捷键：滚轮 + 左侧前进键",
    },

    "sensor.group.title": {"en": "Tracking", "pt": "Rastreamento", "zh": "追踪参数"},
    "sensor.mode": {"en": "Operating mode", "pt": "Modo de operação", "zh": "工作模式"},
    "sensor.mode.lp": {"en": "LP (low power)", "pt": "LP (baixo consumo)", "zh": "LP（低功耗模式）"},
    "sensor.mode.hp": {"en": "HP (high performance)", "pt": "HP (alto desempenho)", "zh": "HP（高性能模式）"},
    "sensor.mode.wired": {"en": "Wired", "pt": "Com fio", "zh": "有线模式"},
    "sensor.lod": {"en": "Lift-off distance (LOD)", "pt": "Altura de corte (LOD)", "zh": "静默高度（LOD）"},
    "sensor.lod_sub": {
        "en": "Height at which the sensor stops tracking when lifted",
        "pt": "Distância em que o sensor interrompe o rastreamento ao erguer o mouse",
        "zh": "抬起鼠标时传感器停止追踪的高度",
    },
    "lod.07": {"en": "0.7 mm", "pt": "0,7 mm", "zh": "0.7 mm"},
    "lod.1": {"en": "1 mm", "pt": "1 mm", "zh": "1 mm"},
    "lod.2": {"en": "2 mm", "pt": "2 mm", "zh": "2 mm"},
    "sensor.ripple": {"en": "Ripple control", "pt": "Controle de ondulação", "zh": "波纹控制"},
    "sensor.ripple_sub": {
        "en": "Smooths tracking jitter at high DPI levels",
        "pt": "Suaviza tremores no rastreamento em níveis altos de DPI",
        "zh": "在高 DPI 下抑制细微抖动，使光标移动更平滑",
    },
    "sensor.linear": {"en": "Angle snapping", "pt": "Correção de ângulo", "zh": "直线修正"},
    "sensor.linear_sub": {
        "en": "Straightens nearly linear cursor movements",
        "pt": "Corrige movimentos quase retos para deixar a trajetória mais linear",
        "zh": "自动校准接近直线的移动轨迹",
    },
    "sensor.sync": {"en": "Motion Sync", "pt": "Motion Sync", "zh": "Motion Sync（移动同步）"},
    "sensor.sync_sub": {
        "en": "Synchronizes sensor polling with the USB report rate",
        "pt": "Sincroniza a leitura do sensor com a taxa de resposta USB",
        "zh": "将传感器采样与 USB 回报周期精准同步",
    },
    "sensor.full": {"en": "Peak performance", "pt": "Desempenho máximo", "zh": "性能全开"},
    "sensor.full_sub": {
        "en": "Keeps the sensor at peak performance for a set time after movement",
        "pt": "Mantém o sensor em desempenho máximo por um período após o movimento",
        "zh": "移动鼠标后在设定时间内保持传感器处于最高性能状态",
    },
    "sensor.full_dur": {
        "en": "Peak performance duration",
        "pt": "Duração em desempenho máximo",
        "zh": "性能全开持续时间",
    },

    # ---- Macros studio
    "macro.col.macros": {"en": "Macros", "pt": "Macros", "zh": "宏列表"},
    "macro.btn.new_short": {"en": "New", "pt": "Novo", "zh": "新建"},
    "macro.btn.new": {"en": "New macro", "pt": "Novo macro", "zh": "新建宏"},
    "macro.slots_used": {"en": "{used} / {total}", "pt": "{used} / {total}", "zh": "{used} / {total}"},
    "macro.empty_list": {"en": "No saved macros", "pt": "Nenhum macro salvo", "zh": "尚无已保存的宏"},
    "macro.empty_list_sub": {
        "en": "Click New to create a macro",
        "pt": "Clique em Novo para criar uma sequência",
        "zh": "点击“新建”创建宏序列",
    },
    "macro.welcome.title": {"en": "Macro Studio", "pt": "Estúdio de Macros", "zh": "宏编辑器"},
    "macro.welcome.desc": {
        "en": "Configure custom sequences of keystrokes, mouse clicks, and delays stored directly in onboard memory. Supports up to 16 macros with up to 70 actions each.",
        "pt": "Configure sequências personalizadas de teclas, cliques e atrasos gravadas diretamente na memória interna do dispositivo. Suporte para até 16 macros com até 70 ações cada.",
        "zh": "编辑自定义按键、鼠标点击与延时序列并直接保存至鼠标板载内存。最多支持 16 组宏，每组最多 70 个动作。",
    },
    "macro.welcome.cta": {
        "en": "Create first macro",
        "pt": "Criar primeiro macro",
        "zh": "创建第一个宏",
    },
    "macro.default_name": {"en": "Macro {n}", "pt": "Macro {n}", "zh": "宏 {n}"},
    "macro.name": {"en": "Macro name", "pt": "Nome do macro", "zh": "宏名称"},
    "macro.slot_cap": {
        "en": "Slot {slot}  ·  {n} / 70 actions",
        "pt": "Slot {slot}  ·  {n} / 70 ações",
        "zh": "槽位 {slot}  ·  {n} / 70 个动作",
    },
    "macro.slot_cap_dur": {
        "en": "Slot {slot}  ·  {n} / 70 actions  ·  {ms} ms",
        "pt": "Slot {slot}  ·  {n} / 70 ações  ·  {ms} ms",
        "zh": "槽位 {slot}  ·  {n} / 70 个动作  ·  {ms} ms",
    },
    "macro.unsaved": {
        "en": "unsaved changes",
        "pt": "alterações pendentes",
        "zh": "有未保存更改",
    },
    "macro.btn.revert": {"en": "Revert", "pt": "Descartar", "zh": "撤销"},
    "macro.toast.reverted": {
        "en": "Changes reverted.",
        "pt": "Alterações descartadas.",
        "zh": "已撤销未保存的更改。",
    },
    "macro.rec.start_short": {"en": "Record", "pt": "Gravar", "zh": "录制"},
    "macro.rec.stop_short": {"en": "Stop", "pt": "Parar", "zh": "停止"},
    "macro.rec.banner": {
        "en": "Recording keystrokes: keep this window in focus, press the keys you want, and click Stop when done.",
        "pt": "Captura de teclado ativa: pressione as teclas desejadas com esta janela em foco e clique em Parar ao concluir.",
        "zh": "正在录制键盘输入：保持本窗口处于前台并按下所需按键，完成后点击“停止”。",
    },
    "macro.timing.label": {
        "en": "Recording delay:",
        "pt": "Intervalo na gravação:",
        "zh": "录制延时：",
    },
    "macro.timing.realtime": {"en": "Real-time", "pt": "Tempo real", "zh": "实时"},
    "macro.timing.fixed": {"en": "Fixed", "pt": "Fixo", "zh": "固定"},
    "macro.btn.save_short": {
        "en": "Save to mouse",
        "pt": "Salvar no mouse",
        "zh": "保存到鼠标",
    },
    "macro.timeline.empty": {
        "en": "No actions added",
        "pt": "Nenhuma ação adicionada",
        "zh": "尚未添加动作",
    },
    "macro.timeline.empty_sub": {
        "en": "Click Record to capture keystrokes or use the toolbar below to insert clicks, keys, and delays.",
        "pt": "Clique em Gravar para capturar teclas ou use a barra inferior para inserir cliques, teclas e atrasos.",
        "zh": "点击“录制”捕获键盘操作，或使用下方工具栏插入点击、按键和延时。",
    },
    "macro.timeline.clear": {"en": "Clear", "pt": "Limpar", "zh": "清空"},
    "macro.ins.label": {"en": "Insert:", "pt": "Inserir:", "zh": "插入："},
    "macro.ins.delay": {"en": "Delay", "pt": "Atraso", "zh": "延时"},
    "macro.ins.key": {"en": "Key", "pt": "Tecla", "zh": "按键"},
    "macro.ins.lclick": {"en": "Left click", "pt": "Clique esq.", "zh": "左键点击"},
    "macro.ins.rclick": {"en": "Right click", "pt": "Clique dir.", "zh": "右键点击"},
    "macro.ins.mclick": {"en": "Middle", "pt": "Meio", "zh": "中键"},
    "macro.ins.more": {"en": "More clicks", "pt": "Mais cliques", "zh": "更多点击"},
    "macro.ev.press": {"en": "Press", "pt": "Pressionar", "zh": "按下"},
    "macro.ev.release": {"en": "Release", "pt": "Soltar", "zh": "松开"},
    "macro.ev.delay": {"en": "Delay", "pt": "Atraso", "zh": "延时"},
    "macro.ev.move_up": {"en": "Move up", "pt": "Mover para cima", "zh": "上移"},
    "macro.ev.move_down": {"en": "Move down", "pt": "Mover para baixo", "zh": "下移"},
    "macro.ev.duplicate": {"en": "Duplicate action", "pt": "Duplicar ação", "zh": "复制动作"},
    "macro.ev.remove": {"en": "Remove action", "pt": "Remover ação", "zh": "删除动作"},
    "macro.ev.delay_tip": {
        "en": "Delay after this action (ms)",
        "pt": "Atraso após esta ação (ms)",
        "zh": "此动作之后的延时（ms）",
    },
    "macro.actions_count": {"en": "{n} actions", "pt": "{n} ações", "zh": "{n} 个动作"},
    "macro.actions_count_one": {"en": "1 action", "pt": "1 ação", "zh": "1 个动作"},
    "macro.draft_sub": {"en": "Draft (empty)", "pt": "Rascunho (sem ações)", "zh": "草稿（空）"},
    "macro.toast.full": {
        "en": "All 16 macro slots are in use.",
        "pt": "Todos os 16 slots de macro estão ocupados.",
        "zh": "16 个宏槽位已全部占用。",
    },
    "macro.toast.min": {
        "en": "A macro requires at least 2 actions to be saved.",
        "pt": "O macro precisa de pelo menos 2 ações para ser salvo.",
        "zh": "宏至少需要 2 个动作才能保存。",
    },
    "macro.toast.max": {
        "en": "A macro can contain at most 70 actions.",
        "pt": "O macro pode conter no máximo 70 ações.",
        "zh": "每个宏最多包含 70 个动作。",
    },
    "macro.toast.saved": {
        "en": "Macro saved to mouse memory.",
        "pt": "Macro salvo na memória do mouse.",
        "zh": "宏已保存至鼠标内存。",
    },
    "macro.toast.deleted": {"en": "Macro deleted.", "pt": "Macro excluído.", "zh": "宏已删除。"},

    # ---- Lighting page
    "light.bar.title": {
        "en": "Side RGB lighting",
        "pt": "Iluminação lateral (RGB)",
        "zh": "侧边 RGB 灯带",
    },
    "light.bar.desc": {
        "en": "Configure the side LED strip effects. Hardware shortcut: Scroll wheel + Side back button.",
        "pt": "Configure os efeitos da barra lateral de LED. Atalho físico: Roda de rolagem + Botão lateral voltar.",
        "zh": "侧边 LED 灯带效果设置。硬件快捷键：滚轮 + 左侧后退键。",
    },
    "light.mode.off": {"en": "Off", "pt": "Desligado", "zh": "关闭"},
    "light.mode.rainbow_flow": {"en": "Flowing rainbow", "pt": "Arco-íris contínuo", "zh": "流光彩虹"},
    "light.mode.solid": {"en": "Solid color", "pt": "Cor sólida", "zh": "单色常亮"},
    "light.mode.rainbow_static": {"en": "Static rainbow", "pt": "Arco-íris estático", "zh": "静态彩虹"},
    "light.mode.neon": {"en": "Neon", "pt": "Neon", "zh": "霓虹渐变"},
    "light.mode.rainbow_flash": {"en": "Flashing rainbow", "pt": "Arco-íris intermitente", "zh": "彩虹闪烁"},
    "light.mode.colorful_static": {"en": "Static multicolor", "pt": "Multicolorido estático", "zh": "静态多色"},

    "light.save.title": {
        "en": "Lighting power management",
        "pt": "Economia de energia da iluminação",
        "zh": "灯光节能",
    },
    "light.save.desc": {
        "en": "The idle timeout for LED shutoff is configured under Settings → Power.",
        "pt": "O tempo de inatividade para desligamento dos LEDs é definido em Ajustes → Energia.",
        "zh": "静置熄灯时间可在“设置 → 电源管理”中调整。",
    },
    "light.save.move": {
        "en": "Turn off lighting while moving",
        "pt": "Desativar iluminação durante o movimento",
        "zh": "移动时关闭灯光",
    },
    "light.save.move_sub": {
        "en": "Reduces battery consumption by turning off LEDs while the mouse is moving",
        "pt": "Reduz o consumo de bateria desligando os LEDs enquanto o mouse está em movimento",
        "zh": "移动鼠标期间自动熄灭灯光以节省电量",
    },

    "light.color.title": {"en": "Lighting color", "pt": "Cor da iluminação", "zh": "灯光颜色"},
    "light.color.desc": {
        "en": "Applied to solid color and compatible lighting modes.",
        "pt": "Aplicada aos efeitos de cor sólida e modos compatíveis.",
        "zh": "应用于单色常亮及支持自定义颜色的灯效模式。",
    },
    "light.color.selected": {"en": "Selected color", "pt": "Cor selecionada", "zh": "当前颜色"},
    "light.color.r": {"en": "Red", "pt": "Vermelho", "zh": "红 (R)"},
    "light.color.g": {"en": "Green", "pt": "Verde", "zh": "绿 (G)"},
    "light.color.b": {"en": "Blue", "pt": "Azul", "zh": "蓝 (B)"},

    # ---- Settings page
    "set.buttons.title": {"en": "Clicks and response", "pt": "Cliques e resposta", "zh": "按键响应"},
    "set.debounce": {"en": "Debounce time", "pt": "Tempo de debounce", "zh": "按键去抖时间"},
    "set.debounce_sub": {
        "en": "Very low values may cause unintended double-clicking",
        "pt": "Valores muito baixos podem causar duplo clique acidental",
        "zh": "数值过低可能会导致机械微动误触发双击",
    },

    "set.power.title": {"en": "Power", "pt": "Energia", "zh": "电源管理"},
    "set.power.desc": {
        "en": "Idle period before LEDs turn off and the device enters sleep mode (default: 3 min).",
        "pt": "Tempo de inatividade até o desligamento dos LEDs e entrada em modo de repouso (padrão: 3 min).",
        "zh": "无操作后熄灭灯光并进入休眠状态的等待时间（默认：3 分钟）。",
    },
    "set.power.awake": {
        "en": "Extended sleep timeout",
        "pt": "Estender tempo de atividade",
        "zh": "延长待机时间",
    },
    "set.power.awake_sub": {
        "en": "Sets the maximum idle timeout (40 min). Increases battery consumption.",
        "pt": "Define o limite máximo de inatividade (40 min). Aumenta o consumo de bateria.",
        "zh": "使用最大待机时长（40 分钟），会增加电池耗电。",
    },
    "set.power.sleep": {"en": "Sleep timeout", "pt": "Tempo até o repouso", "zh": "休眠时间"},
    "set.power.sleep_sub": {
        "en": "Idle period before disabling LEDs and entering sleep mode",
        "pt": "Período de inatividade antes de desligar os LEDs e entrar em repouso",
        "zh": "无操作后关闭灯光并进入休眠的等待时间",
    },
    "set.power.custom_ms": {
        "en": "{m} min {s} s (current)",
        "pt": "{m} min {s} s (atual)",
        "zh": "{m} 分 {s} 秒（当前）",
    },
    "set.power.custom_m": {
        "en": "{m} min (current)",
        "pt": "{m} min (atual)",
        "zh": "{m} 分钟（当前）",
    },

    "set.wireless.title": {"en": "Wireless", "pt": "Conexão sem fio", "zh": "无线连接"},
    "set.wireless.long_range": {
        "en": "Long-range mode",
        "pt": "Modo de longo alcance",
        "zh": "远距离模式",
    },
    "set.wireless.long_range_sub": {
        "en": "Extends wireless range and interference immunity (wireless receiver only)",
        "pt": "Amplia o alcance e a imunidade a interferências (exclusivo do receptor sem fio)",
        "zh": "增强无线信号距离与抗干扰能力（仅适用于无线接收器）",
    },
    "set.wireless.toast_on": {
        "en": "Long-range mode enabled.",
        "pt": "Modo de longo alcance ativado.",
        "zh": "远距离模式已开启。",
    },
    "set.wireless.toast_off": {
        "en": "Long-range mode disabled.",
        "pt": "Modo de longo alcance desativado.",
        "zh": "远距离模式已关闭。",
    },

    "set.device.title": {"en": "Device", "pt": "Dispositivo", "zh": "设备信息"},
    "set.device.model": {"en": "Model", "pt": "Modelo", "zh": "型号"},
    "set.device.conn": {"en": "Connection", "pt": "Conexão", "zh": "连接方式"},
    "set.device.usb": {
        "en": "USB cable (wired)",
        "pt": "Cabo USB (com fio)",
        "zh": "USB 数据线（有线）",
    },
    "set.device.dongle": {
        "en": "Wireless receiver",
        "pt": "Receptor sem fio",
        "zh": "无线接收器",
    },
    "set.device.bluetooth": {
        "en": "Bluetooth (read-only)",
        "pt": "Bluetooth (somente leitura)",
        "zh": "蓝牙（仅查看）",
    },
    "set.device.bluetooth_queue": {
        "en": "Bluetooth (queued sync)",
        "pt": "Bluetooth (edição em fila)",
        "zh": "蓝牙（队列同步）",
    },
    "set.device.dongle_standby": {
        "en": "wireless receiver connected (standby)",
        "pt": "receptor sem fio conectado (em espera)",
        "zh": "已插入无线接收器（待机）",
    },
    "bt.notice.title": {
        "en": "Connected via Bluetooth",
        "pt": "Conectado via Bluetooth",
        "zh": "已通过蓝牙连接",
    },
    "bt.notice.body": {
        "en": "The M719RGB-PRO V2 firmware does not support reading or writing onboard memory over Bluetooth, and plugging in the USB cable switches the mouse to wired mode regardless of the bottom switch position (BT, OFF, or 2.4G). Live BLE battery monitoring remains active in Settings.\n\nConnect once via the wireless receiver or USB cable to cache your profile. After that, you can queue edits while on Bluetooth and they will sync automatically on your next wireless or USB connection.",
        "pt": "O firmware do M719RGB-PRO V2 não permite ler nem gravar a memória interna via Bluetooth, e conectar o cabo USB assume o modo com fio automaticamente em qualquer posição da chave inferior (BT, OFF ou 2.4G), desativando o Bluetooth até você desconectar o cabo. O monitoramento de bateria BLE continua ativo em Ajustes.\n\nConecte o mouse uma vez pelo receptor sem fio ou cabo USB para carregar o perfil. Depois disso, você poderá editar em fila mesmo no Bluetooth, com gravação automática ao alternar para o receptor sem fio ou cabo USB.",
        "zh": "M719RGB-PRO V2 固件不支持通过蓝牙读写板载配置内存；且无论底部开关处于何种位置（BT、OFF 或 2.4G），插入 USB 数据线后都会立即切换为有线模式并断开蓝牙。您仍可在“设置”中实时查看 BLE 电量。\n\n通过无线接收器或 USB 连接一次即可缓存配置文件；此后即使在蓝牙模式下也可以修改配置，下次切换至无线接收器或 USB 时将自动写入鼠标。",
    },
    "bt.notice.open_settings": {
        "en": "View device and battery",
        "pt": "Ver dispositivo e bateria",
        "zh": "查看设备与电量",
    },
    "set.device.fw": {"en": "Firmware", "pt": "Firmware", "zh": "固件版本"},
    "set.device.id": {"en": "Identifier", "pt": "Identificação", "zh": "设备标识"},
    "set.device.type": {"en": "type", "pt": "tipo", "zh": "类型"},
    "set.device.batt": {"en": "Battery", "pt": "Bateria", "zh": "电池电量"},
    "set.device.brand": {"en": "Brand", "pt": "Marca", "zh": "品牌"},
    "set.device.line": {"en": "Series", "pt": "Linha", "zh": "产品系列"},
    "set.device.version": {
        "en": "Hardware version",
        "pt": "Versão do hardware",
        "zh": "硬件版本",
    },
    "set.device.details_group": {
        "en": "Device details",
        "pt": "Detalhes do dispositivo",
        "zh": "设备详细信息",
    },
    "set.device.details_group_sub": {
        "en": "Brand, model, firmware, identifier, and serial number",
        "pt": "Marca, modelo, firmware, identificação e número de série",
        "zh": "品牌、型号、固件、标识与序列号",
    },
    "set.device.conn_usb_detail": {
        "en": "USB-C cable (wired)",
        "pt": "Cabo USB-C (com fio)",
        "zh": "USB-C 数据线（有线）",
    },
    "set.device.conn_dongle_detail": {
        "en": "2.4 GHz wireless receiver",
        "pt": "Receptor sem fio 2,4 GHz",
        "zh": "2.4 GHz 无线接收器",
    },
    "set.device.conn_bt_detail": {
        "en": "Bluetooth 5.1 (read-only)",
        "pt": "Bluetooth 5.1 (somente leitura)",
        "zh": "蓝牙 5.1（仅查看）",
    },
    "set.device.conn_bt_queue_detail": {
        "en": "Bluetooth 5.1 (queued sync)",
        "pt": "Bluetooth 5.1 (edição em fila)",
        "zh": "蓝牙 5.1（队列同步）",
    },
    "set.device.dongle_standby_detail": {
        "en": "2.4 GHz receiver in standby",
        "pt": "receptor 2,4 GHz em espera",
        "zh": "2.4 GHz 接收器待机中",
    },
    "set.device.specs_group": {
        "en": "Technical specifications",
        "pt": "Especificações técnicas",
        "zh": "技术规格",
    },
    "set.device.specs_group_sub": {
        "en": "Connection modes, buttons, charging, and shortcuts",
        "pt": "Modos de conexão, botões, carregamento e atalhos",
        "zh": "连接方式、按键、充电规格与硬件快捷键",
    },
    "set.device.modes": {
        "en": "Connection modes",
        "pt": "Modos de conexão",
        "zh": "支持连接方式",
    },
    "set.device.modes_val": {
        "en": "2.4 GHz, Bluetooth 5.1, and USB-C",
        "pt": "2,4 GHz, Bluetooth 5.1 e USB-C",
        "zh": "2.4 GHz、蓝牙 5.1、USB-C",
    },
    "set.device.buttons": {
        "en": "Programmable buttons",
        "pt": "Botões programáveis",
        "zh": "可编程按键",
    },
    "set.device.charging": {
        "en": "Recommended charging",
        "pt": "Carregamento recomendado",
        "zh": "建议充电规格",
    },
    "set.device.charging_val": {
        "en": "5 V ⎓ 1 A max (no fast chargers)",
        "pt": "5 V ⎓ máx. 1 A (sem carregador rápido)",
        "zh": "5 V ⎓ 最大 1 A（请勿使用快充）",
    },
    "set.device.specs": {
        "en": "Dimensions and weight",
        "pt": "Dimensões e peso",
        "zh": "尺寸与重量",
    },
    "set.device.specs_val": {
        "en": "117 × 64 × 39 mm, 91 ± 10 g",
        "pt": "117 × 64 × 39 mm, 91 ± 10 g",
        "zh": "117 × 64 × 39 mm，91 ± 10 g",
    },
    "set.device.shortcuts": {
        "en": "Hardware shortcuts",
        "pt": "Atalhos físicos",
        "zh": "硬件快捷键",
    },
    "set.device.shortcuts_val": {
        "en": "Wheel + Forward (Hz), Wheel + Back (RGB), BT PAIR (3 s)",
        "pt": "Roda + Avançar (Hz), Roda + Voltar (RGB), BT PAIR (3 s)",
        "zh": "滚轮 + 前进键（Hz）、滚轮 + 后退键（RGB）、BT PAIR（长按 3 秒）",
    },
    "set.device.serial": {
        "en": "Serial number",
        "pt": "Número de série",
        "zh": "序列号",
    },
    "set.device.rating": {
        "en": "Electrical rating",
        "pt": "Especificação elétrica",
        "zh": "额定输入",
    },
    "set.device.certifications": {
        "en": "Certifications",
        "pt": "Certificações",
        "zh": "认证信息",
    },
    "set.device.origin": {
        "en": "Origin",
        "pt": "Origem",
        "zh": "产地",
    },
    "set.device.origin_cn": {
        "en": "Made in China",
        "pt": "Fabricado na China",
        "zh": "中国制造",
    },
    "set.device.privacy_hide": {
        "en": "Hide value",
        "pt": "Ocultar valor",
        "zh": "隐藏内容",
    },
    "set.device.privacy_show": {
        "en": "Show value",
        "pt": "Mostrar valor",
        "zh": "显示内容",
    },

    "set.sys.title": {"en": "System", "pt": "Sistema", "zh": "系统"},
    "set.sys.lang": {"en": "Language", "pt": "Idioma", "zh": "界面语言"},
    "set.sys.lang_sub": {
        "en": "Application interface language",
        "pt": "Idioma da interface do aplicativo",
        "zh": "选择应用程序界面显示语言",
    },
    "set.sys.autostart": {
        "en": "Launch at startup",
        "pt": "Iniciar com o sistema",
        "zh": "开机自动启动",
    },
    "set.sys.autostart_sub": {
        "en": "Starts Invader Control automatically when signing in",
        "pt": "Abre o Invader Control automaticamente ao entrar no sistema",
        "zh": "登录系统时自动运行 Invader Control",
    },
    "set.sys.autostart_missing": {
        "en": "Application launcher not found. Install the desktop entry before enabling.",
        "pt": "Atalho do aplicativo não encontrado. Instale o atalho no menu de aplicativos antes de ativar.",
        "zh": "未找到应用快捷方式，请先安装桌面入口后再启用。",
    },
    "set.sys.mouse": {
        "en": "System mouse settings",
        "pt": "Configurações de mouse do sistema",
        "zh": "系统鼠标设置",
    },
    "set.sys.mouse_sub": {
        "en": "Pointer speed, acceleration, and OS mouse preferences",
        "pt": "Velocidade do ponteiro, aceleração e preferências do sistema operacional",
        "zh": "指针速度、加速以及操作系统鼠标偏好设置",
    },
    "set.sys.mouse_sub_select": {
        "en": "In {de}, select “{device}”",
        "pt": "No {de}, selecione “{device}”",
        "zh": "在 {de} 中选择“{device}”",
    },
    "set.sys.mouse_sub_global": {
        "en": "Pointer speed and acceleration ({de}, applies to all mice)",
        "pt": "Velocidade e aceleração do ponteiro ({de}, aplica-se a todos os mouses)",
        "zh": "指针速度与加速（{de}，应用于所有鼠标）",
    },
    "set.sys.mouse_toast_select": {
        "en": "In {de}, select “{device}” in the device list.",
        "pt": "No {de}, selecione “{device}” na lista de dispositivos.",
        "zh": "请在 {de} 的设备列表中选择“{device}”。",
    },
    "set.sys.mouse_toast_global": {
        "en": "Opened {de} mouse settings. Changes apply to the active mouse.",
        "pt": "Configurações de mouse ({de}) abertas. Os ajustes valem para o mouse ativo.",
        "zh": "已打开 {de} 鼠标设置，调整将应用于当前鼠标。",
    },

    "set.cfg.title": {"en": "Profiles and reset", "pt": "Perfis e restauração", "zh": "配置与恢复"},
    "set.cfg.export": {
        "en": "Export configuration",
        "pt": "Exportar configuração",
        "zh": "导出配置",
    },
    "set.cfg.export_sub": {
        "en": "Saves a verified profile file (.invader.json) with SHA-256 integrity check",
        "pt": "Salva um perfil verificado (.invader.json) com verificação de integridade SHA-256",
        "zh": "导出经过 SHA-256 完整性校验的配置文件（.invader.json）",
    },
    "set.cfg.export_toast": {
        "en": "Configuration exported to {name}.",
        "pt": "Configuração exportada para {name}.",
        "zh": "配置已导出至 {name}。",
    },
    "set.cfg.import": {
        "en": "Import configuration",
        "pt": "Importar configuração",
        "zh": "导入配置",
    },
    "set.cfg.import_sub": {
        "en": "Loads and validates an exported profile (.invader.json) or legacy backup (.bin)",
        "pt": "Carrega e valida um perfil exportado (.invader.json) ou backup legado (.bin)",
        "zh": "导入并校验配置文件（.invader.json）或旧版备份（.bin）",
    },
    "set.cfg.import_invalid": {
        "en": "Invalid file: unrecognized or incompatible mouse configuration.",
        "pt": "Arquivo inválido: configuração não reconhecida ou incompatível com este dispositivo.",
        "zh": "文件无效：无法识别或与当前鼠标配置不兼容。",
    },
    "set.cfg.import_corrupt": {
        "en": "Corrupted file: integrity checksum verification (SHA-256) failed.",
        "pt": "Arquivo corrompido: falha na verificação de integridade (SHA-256).",
        "zh": "文件已损坏：SHA-256 完整性校验未通过。",
    },
    "set.cfg.import_unsupported": {
        "en": "Unsupported profile format or incompatible schema version.",
        "pt": "Formato de perfil não suportado ou versão incompatível.",
        "zh": "不支持的配置文件格式或版本不兼容。",
    },
    "set.cfg.import_toast": {
        "en": "Configuration imported and applied to the mouse.",
        "pt": "Configuração importada e aplicada ao mouse.",
        "zh": "配置已导入并同步至鼠标。",
    },
    "set.cfg.import_filter": {
        "en": "Invader Control Profiles",
        "pt": "Perfis do Invader Control",
        "zh": "Invader Control 配置文件",
    },
    "set.cfg.filter_all": {
        "en": "All files",
        "pt": "Todos os arquivos",
        "zh": "所有文件",
    },
    "set.cfg.import_confirm_title": {
        "en": "Import configuration?",
        "pt": "Importar configuração?",
        "zh": "确认导入配置？",
    },
    "set.cfg.import_confirm_btn": {
        "en": "Import and apply",
        "pt": "Importar e aplicar",
        "zh": "导入并应用",
    },
    "set.cfg.summary_file": {
        "en": "File: {name}",
        "pt": "Arquivo: {name}",
        "zh": "文件：{name}",
    },
    "set.cfg.summary_dpi": {
        "en": "DPI stages ({n}): {vals} (active: stage {cur})",
        "pt": "Níveis de DPI ({n}): {vals} (ativo: nível {cur})",
        "zh": "DPI 档位（{n} 个）：{vals}（当前：第 {cur} 档）",
    },
    "set.cfg.summary_rate": {
        "en": "Polling rate: {hz} Hz  ·  Debounce: {deb} ms",
        "pt": "Taxa de resposta: {hz} Hz  ·  Debounce: {deb} ms",
        "zh": "回报率：{hz} Hz  ·  去抖：{deb} ms",
    },
    "set.cfg.summary_macros": {
        "en": "Saved macros: {count}",
        "pt": "Macros salvos: {count}",
        "zh": "已保存宏：{count} 个",
    },
    "set.cfg.summary_exported": {
        "en": "Exported on: {dt}",
        "pt": "Exportado em: {dt}",
        "zh": "导出时间：{dt}",
    },
    "set.cfg.summary_fw": {
        "en": "Source firmware: {fw}",
        "pt": "Firmware de origem: {fw}",
        "zh": "来源固件版本：{fw}",
    },
    "set.cfg.summary_warn": {
        "en": "Current onboard button mappings, DPI stages, macros, and lighting will be overwritten.",
        "pt": "Os mapeamentos atuais, níveis de DPI, macros e iluminação no mouse serão substituídos.",
        "zh": "当前鼠标板载内存中的按键映射、DPI 档位、宏与灯光设置将被替换。",
    },
    "set.cfg.reset": {
        "en": "Restore original configuration",
        "pt": "Restaurar configuração original",
        "zh": "恢复出厂配置",
    },
    "set.cfg.reset_sub": {
        "en": "Restores the original configuration captured on initial connection",
        "pt": "Restaura a configuração original capturada na primeira conexão",
        "zh": "还原首次连接鼠标时自动备份的原始配置",
    },

    # ---- Keys / functions / media / modifiers
    "mod.rctrl": {"en": "R-Ctrl", "pt": "Ctrl dir.", "zh": "右 Ctrl"},
    "mod.rshift": {"en": "R-Shift", "pt": "Shift dir.", "zh": "右 Shift"},
    "mod.ralt": {"en": "R-Alt", "pt": "Alt dir.", "zh": "右 Alt"},
    "mod.rwin": {"en": "R-Win", "pt": "Win dir.", "zh": "右 Win"},
    "key.space": {"en": "Space", "pt": "Espaço", "zh": "空格"},

    "ev.delay": {"en": "Delay {ms} ms", "pt": "Atraso {ms} ms", "zh": "延时 {ms} ms"},
    "ev.key": {"en": "key {code}", "pt": "tecla {code}", "zh": "按键 {code}"},
    "ev.mod": {"en": "Modifier {code}", "pt": "Modificador {code}", "zh": "修饰键 {code}"},
    "ev.mouse": {"en": "Mouse {code}", "pt": "Botão do mouse {code}", "zh": "鼠标键 {code}"},
    "ev.type_val": {"en": "type {t} value {v}", "pt": "tipo {t} valor {v}", "zh": "类型 {t} 值 {v}"},

    "fn.left": {"en": "Left click", "pt": "Clique esquerdo", "zh": "单击左键"},
    "fn.right": {"en": "Right click", "pt": "Clique direito", "zh": "单击右键"},
    "fn.middle": {"en": "Middle click", "pt": "Clique do meio", "zh": "单击中键"},
    "fn.back": {"en": "Back", "pt": "Voltar", "zh": "后退"},
    "fn.forward": {"en": "Forward", "pt": "Avançar", "zh": "前进"},
    "fn.rate": {"en": "Cycle polling rate", "pt": "Alternar taxa de resposta", "zh": "循环切换回报率"},
    "fn.fire": {"en": "Rapid fire", "pt": "Disparo rápido", "zh": "火力连发"},
    "fn.combo": {"en": "Keyboard shortcut", "pt": "Atalho de teclado", "zh": "键盘快捷键"},
    "fn.disabled": {"en": "Disabled", "pt": "Desativado", "zh": "禁用"},
    "fn.scroll_v": {"en": "Vertical scroll", "pt": "Rolagem vertical", "zh": "垂直滚动"},
    "fn.scroll_h": {"en": "Horizontal scroll", "pt": "Rolagem horizontal", "zh": "水平滚动"},
    "fn.dpi": {"en": "DPI control", "pt": "Controle de DPI", "zh": "DPI 切换"},
    "fn.media": {"en": "Media control", "pt": "Controle de mídia", "zh": "多媒体控制"},
    "fn.dpi_lock": {"en": "DPI lock", "pt": "Trava de DPI", "zh": "DPI 锁定"},
    "fn.macro": {"en": "Macro", "pt": "Macro", "zh": "宏"},

    "sub.dpi_loop": {"en": "Cycle DPI", "pt": "Alternar DPI", "zh": "循环切换 DPI"},
    "sub.dpi_up": {"en": "DPI +", "pt": "DPI +", "zh": "DPI +"},
    "sub.dpi_down": {"en": "DPI −", "pt": "DPI −", "zh": "DPI −"},
    "sub.scroll_left": {"en": "Scroll left", "pt": "Rolar para a esquerda", "zh": "向左滚动"},
    "sub.scroll_right": {"en": "Scroll right", "pt": "Rolar para a direita", "zh": "向右滚动"},
    "sub.scroll_up": {"en": "Scroll up", "pt": "Rolar para cima", "zh": "向上滚动"},
    "sub.scroll_down": {"en": "Scroll down", "pt": "Rolar para baixo", "zh": "向下滚动"},

    "media.player": {"en": "Media player", "pt": "Reprodutor de mídia", "zh": "媒体播放器"},
    "media.play_pause": {"en": "Play/Pause", "pt": "Reproduzir/Pausar", "zh": "播放/暂停"},
    "media.next": {"en": "Next track", "pt": "Próxima faixa", "zh": "下一曲"},
    "media.prev": {"en": "Previous track", "pt": "Faixa anterior", "zh": "上一曲"},
    "media.stop": {"en": "Stop", "pt": "Parar", "zh": "停止"},
    "media.mute": {"en": "Mute", "pt": "Silenciar", "zh": "静音"},
    "media.vol_up": {"en": "Volume +", "pt": "Aumentar volume", "zh": "音量 +"},
    "media.vol_down": {"en": "Volume −", "pt": "Diminuir volume", "zh": "音量 −"},
    "media.email": {"en": "Email", "pt": "E-mail", "zh": "电子邮件"},
    "media.calc": {"en": "Calculator", "pt": "Calculadora", "zh": "计算器"},
    "media.computer": {"en": "This PC", "pt": "Este Computador", "zh": "此电脑"},
    "media.home": {"en": "Browser Home", "pt": "Página inicial", "zh": "浏览器主页"},
    "media.search": {"en": "Search", "pt": "Pesquisar", "zh": "搜索"},
    "media.br_fwd": {"en": "Browser: Forward", "pt": "Navegador: avançar", "zh": "浏览器：前进"},
    "media.br_back": {"en": "Browser: Back", "pt": "Navegador: voltar", "zh": "浏览器：后退"},
    "media.br_stop": {"en": "Browser: Stop", "pt": "Navegador: parar", "zh": "浏览器：停止"},
    "media.br_refresh": {"en": "Browser: Refresh", "pt": "Navegador: atualizar", "zh": "浏览器：刷新"},
    "media.br_fav": {"en": "Browser: Bookmarks", "pt": "Navegador: favoritos", "zh": "浏览器：收藏夹"},

    "desc.media_prefix": {"en": "Media: {name}", "pt": "Mídia: {name}", "zh": "多媒体：{name}"},
    "desc.media_unknown": {"en": "Media {usage}", "pt": "Mídia {usage}", "zh": "多媒体 {usage}"},
    "desc.combo_prefix": {"en": "Shortcut: {combo}", "pt": "Atalho: {combo}", "zh": "快捷键：{combo}"},
    "desc.macro_prefix": {"en": "Macro: {name}", "pt": "Macro: {name}", "zh": "宏：{name}"},
    "desc.combo_empty": {
        "en": "Keyboard shortcut (empty)",
        "pt": "Atalho de teclado (vazio)",
        "zh": "键盘快捷键（未设置）",
    },
    "desc.dpi_lock": {"en": "DPI lock ({dpi})", "pt": "Trava de DPI ({dpi})", "zh": "DPI 锁定（{dpi}）"},
    "desc.unknown": {
        "en": "Type {t} ({p1},{p2})",
        "pt": "Tipo {t} ({p1},{p2})",
        "zh": "类型 {t} ({p1},{p2})",
    },
}


def tr(key: str, **kwargs) -> str:
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(_lang) or entry.get("en") or entry.get("pt") or key
    return text.format(**kwargs) if kwargs else text


def format_duration(tens_of_seconds: int) -> str:
    """Formata um intervalo em múltiplos de 10 s no idioma ativo."""
    secs = max(0, int(tens_of_seconds)) * 10
    if secs < 60:
        return tr("dur.s", s=secs)
    m, s = divmod(secs, 60)
    return tr("dur.ms", m=m, s=s) if s else tr("dur.m", m=m)


def format_voltage(mv: int, decimals: int = 2) -> str:
    """Formata tensão em Volts com arredondamento padrão (half-up) e vírgula em pt-BR."""
    scale = 10 ** (3 - decimals)
    if scale > 1:
        rounded = int(math.floor(mv / scale + 0.5)) / (10 ** decimals)
    else:
        rounded = mv / 1000.0
    s = f"{rounded:.{decimals}f} V"
    return s.replace(".", ",") if _lang == "pt" else s


def format_percent(pct: float, decimals: int = 2) -> str:
    """Formata porcentagem com casas decimais respeitando vírgula em pt-BR."""
    s = f"{pct:.{decimals}f}%"
    return s.replace(".", ",") if _lang == "pt" else s

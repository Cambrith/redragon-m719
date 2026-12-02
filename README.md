# Redragon Invader Pro M719RGB-PRO V2 — Configurador Linux

Configurador nativo em **GTK4 + libadwaita** para o mouse sem fio **Redragon Invader Pro M719RGB-PRO V2** no Linux, desenvolvido a partir da engenharia reversa do protocolo HID proprietário.

## Hardware suportado

| Modo | VID:PID | Interface | Suporte |
|---|---|---|---|
| Receptor 2.4G | `3554:F5D5` | `hidraw` (Report ID `0x08`, vendor `0xff02`) | Completo |
| Cabo USB-C | `3554:F55E` | `hidraw` (Report ID `0x08`, vendor `0xff02`) | Completo |
| Bluetooth | — | — | Somente uso (o mouse não expõe configuração via BT) |

## Funcionalidades

- **Botões (8 programáveis):** mapa interativo sobre a foto original do mouse com numeração fiel ao manual (esquerdo, direito, roda, 3 laterais, DPI+ e DPI−), suporte a funções de mouse, teclado, combinações de até 3 teclas, teclas de mídia, disparo rápido e macros.
- **Sensor e DPI:** até 8 níveis configuráveis (100 a 16000 DPI) com cor de LED por nível, taxa de resposta (125 / 250 / 500 / 1000 Hz), modo de energia (LP / HP / Com fio), altura de corte (LOD), controle de ondulação, correção de linha, Motion Sync e luz do DPI.
- **Macros:** até 16 macros gravados diretamente na memória interna do mouse (até 70 ações por macro, gravação de teclado + inserção de cliques e atrasos).
- **Iluminação RGB:** 6 efeitos da barra lateral, brilho, velocidade, seletor de cor + paleta de 14 cores e economia ao mover.
- **Sincronização e segurança:** leitura de bateria ao vivo no cabeçalho, sincronização com os botões físicos do mouse, gravação automática silenciosa apenas dos trechos alterados, backup automático da flash original na primeira conexão e exportação/importação de perfis.

## Requisitos

- Python 3.10+
- GTK 4 (`gtk4`) e libadwaita (`libadwaita`)
- PyGObject (`python-gobject`) e PyCairo (`pycairo`)

## Instalação da regra udev

Para acessar o mouse sem precisar de `root`:

```bash
sudo cp udev/70-redragon-m719.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
```

Depois, reconecte o receptor 2.4G ou o cabo USB-C.

## Execução

```bash
python3 native/run.py
```

Para testar a interface sem o mouse conectado (modo demonstração):

```bash
RD_DEMO=1 python3 native/run.py
```

## Estrutura do projeto

```text
.
├── native/
│   ├── run.py                        # Ponto de entrada do app
│   ├── br.local.RedragonM719.desktop # Atalho de menu Linux
│   ├── redragon/
│   │   ├── app.py                    # Janela principal e eventos
│   │   ├── backend.py                # Thread HID, polling e sincronização
│   │   ├── flash.py                  # Mapa e checksums da flash (6912 B)
│   │   ├── keys.py                   # Tabelas HID, mídia e funções de botão
│   │   ├── pages.py                  # Abas: Botões, Sensor, Macros, Luz e Ajustes
│   │   ├── protocol.py               # Protocolo USB HID (pacotes de 17 B)
│   │   └── widgets.py                # Tema, MousePhoto, SyncRing e componentes
│   ├── res/                          # Recursos visuais e flash de demonstração
│   └── tools/                        # Utilitários de inspeção HID (DPI e botões)
├── udev/
│   └── 70-redragon-m719.rules        # Regra udev para /dev/hidraw*
└── docs/                             # Relatórios técnicos de hardware e protocolo
```

## Segurança e aviso

Este é um projeto independente sem vínculo com a Redragon ou Eastern Times Technology. Comandos de atualização de firmware (`0x0D`) e reset direto de hardware não são enviados pelo aplicativo; a restauração de fábrica regrava o backup local salvo na primeira conexão (`~/.local/share/redragon-m719/flash-original.bin`).

## Licença

MIT — veja [LICENSE](LICENSE).

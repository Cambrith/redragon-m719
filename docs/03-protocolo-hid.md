# 03 — Protocolo de configuração (engenharia reversa)

Obtido lendo o app original (`app/Mouse Drive Beta.exe`, .NET Framework 4.x com código C++/CLI) e a `hidusb32.dll` embutida nele (Costura.Fody), e confirmado ao vivo no mouse. Scripts em `re/`.

## Interfaces HID
| Caminho | Interfaces | Para que serve |
|---|---|---|
| Receptor `3554:F5D5` | hidraw0 (iface 0): teclado de 6 teclas. hidraw1 (iface 1): mouse (ID 1), vendor 0xff03 (ID 2, 7 B), consumer (ID 5), sistema (ID 3), **configuração vendor 0xff02 (ID 8, entrada e saída de 16 B)**, feature vendor 0xff04 (ID 6, 7 B) | usar `/dev/hidraw1` |
| Mouse por cabo `3554:F55E` | hidraw3 (iface 0): teclado + LEDs. hidraw4 (iface 1): vendor 0xff05 (ID 16, 7 B), 0xff03 (ID 2), consumer, sistema, **configuração 0xff02 (ID 8)**, feature 0xff04 (ID 6). hidraw5 (iface 2): mouse | usar `/dev/hidraw4` |

O app nativo procura por `/dev/hidraw*` com vendor 3554 e que declare o Report ID 8. O udev precisa de `TAG+="uaccess"` para o vendor 3554 (`/etc/udev/rules.d/68-redragon-m719.rules`).

## Pacote (17 bytes)
```
[0] 0x08            Report ID
[1] comando
[2] 0
[3] endereço (alto)
[4] endereço (baixo)
[5] tamanho
[6..15] dados (até 10 bytes úteis)
[16] checksum = (0x55 − soma(bytes 0..15)) & 0xFF
```
Envia-se com `write()` (17 bytes) e a resposta vem por `read()` com o mesmo comando, mesmo formato e checksum válido. Esperar ~8 ms entre comandos, como o app original. Relatórios com ID ≠ 8 são movimento e botões do mouse e devem ser ignorados.

## Comandos (enum `UsbCommandID`)
| Cmd | Nome | Uso conhecido |
|---|---|---|
| 1 | EncryptionData | sem resposta no mouse |
| 2 | PCDriverStatus | o app o liga ao abrir e desliga ao fechar (formato exato não confirmado; **não usado**) |
| 3 | DeviceOnLine | dados[0] = 1 se o mouse está acordado. O receptor responde mesmo com o mouse dormindo |
| 4 | BatteryLevel | dados: porcentagem, carregando (0/1), tensão alta, tensão baixa (mV) |
| 5 / 6 | DongleEnterPair / GetPairState | pareamento do receptor (não usado) |
| 7 | **WriteFlashData** | grava até 10 bytes em um endereço |
| 8 | **ReadFlashData** | lê até 10 bytes de um endereço |
| 9 | ClearSetting | restaura padrões (**não usado**; o app nativo regrava o backup) |
| 0xA | StatusChanged | notificação (não decodificada) |
| 0xB, 0xC | SetDeviceVidPid / DescriptorString | não usados |
| 0xD | EnterUsbUpdateMode | firmware (**nunca usar**) |
| 0xE / 0xF | GetCurrentConfig / SetCurrentConfig | perfil atual (retornou 1) |
| 0x10 | ReadCIDMID | dados: CID, MID, tipo (23, 41, 21) |
| 0x11 | EnterMTKMode | não usado |
| 0x12 | ReadVersionID | dados: versão (4, 1 = 4.01) |
| 0x14 / 0x15 | Set / Get 4KDongleRGB | LED do receptor (não decodificado) |
| 0x16 / 0x17 | Set / Get LongRangeMode | longo alcance (10 bytes, zerados = desligado) |
| 0xF0 / 0xF1 | WriteKBCIdMID / ReadKBCIdMID | teclado (sem resposta) |

Regras de uso seguro: só os comandos 3, 4, 7, 8, 0x10, 0x12 e leituras 0xE, 0x17 são usados. Comandos de firmware e de modo nunca devem ser enviados.

## Leitura e escrita da flash
- Tamanho: **0x1B00 (6912) bytes**. O app lê em blocos de 10 bytes. Leitura completa leva ~7 a 9 s.
- Escrita: blocos de 10 bytes com o comando 7 e **releitura para conferir**. O app nativo só grava os trechos que mudaram.
- O mouse sem fio dorme após ~3 min. Dormindo, só o comando 3 responde.

## Mapa da flash
Quase todo campo é um par `(valor, 0x55 − valor)`. Registros maiores têm 1 byte de checksum no fim.

| Endereço | Conteúdo |
|---|---|
| 0x00 | taxa de resposta (1 = 1000 Hz, 2 = 500, 4 = 250, 8 = 125, 16 = 2000, 32 = 4000, 64 = 8000) |
| 0x02 | quantidade de níveis de DPI ativos |
| 0x04 | nível de DPI atual (índice) |
| 0x06, 0x08 | x e y spindown |
| 0x0A | altura de corte (LOD): 1 = 1 mm, 2 = 2 mm, 3 = 0,7 mm |
| 0x0C + 4·i (8×) | nível de DPI: x, y, ex, checksum |
| 0x2C + 4·i (8×) | cor do nível: R, G, B, checksum |
| 0x4C | luz do DPI: modo (0 off, 1 fixa, 2 pulsa), brilho, velocidade, ligado (pares) |
| 0x60 + 4·i (16×) | função do botão: tipo, p1, p2, checksum |
| 0xA0 | barra de LED: modo, R, G, B, velocidade (0–9), brilho (0–9), checksum; ligado em 0xA7 |
| 0xA9 | debounce das teclas (0–20 ms) |
| 0xAB | Motion Sync |
| 0xAD | tempo para apagar a luz (unidade de 10 s) |
| 0xAF | correção de linha (angle snapping) |
| 0xB1 | controle de ondulação (ripple) |
| 0xB3 | apagar a luz ao mover |
| 0xB5 / 0xB7 | desempenho máximo ligado / tempo |
| 0xB9 | modo do sensor (0 LP, 1 HP, 0x10 cabo) |
| 0x100 + 0x20·i (16×) | atalho do botão i (combinação ou tecla de mídia) |
| 0x300 + 0x180·i (16×) | macro i |

### DPI
Com o sensor "8960", `código = DPI ÷ 100` para a faixa 100–16000 (400 = 0x04, 1600 = 0x10, 16000 = 0xA0). **A faixa 16200–24000 (passo 200, sinalizador `0x11`) não foi decodificada.** O brilho da luz do DPI é um índice de 1 a 10 convertido assim: 1→16, 2→30, 3→60, 4→90, 5→128, 6→150, 7→180, 8→210, 9→230, 10→255.

### Funções de botão (`KEY_CLASS`)
0 desativado, 1 botão do mouse (p1 = máscara: 1 esquerdo, 2 direito, 4 meio, 8 voltar, 16 avançar), 2 DPI (p1: 1 alterna, 2 +, 3 −), 3 rolagem lateral, 4 disparo rápido (p1 = repetições 0–3, p2 = intervalo 10–255), 5 atalho (usa a tabela em 0x100), 6 macro (p1 = número do macro), 7 troca de taxa, 8 luz decorativa, 9 troca de perfil, 10 travar DPI, 0x0B rolagem vertical.

### Atalho (0x20 bytes)
`[N][N entradas de 3 bytes][checksum]`, N de 2 a 6. A entrada é `[estado|tipo, v1, v2]` com estado em `0x80` (pressionar) ou `0x40` (soltar). Tipo 0 = modificador (máscara em v1), 1 = tecla HID (uso em v1), 2 = tecla de mídia (uso de 16 bits em v1 e v2). A combinação é gravada como pressionar na ordem e soltar na ordem inversa.

### Macro (0x180 bytes)
`[tamanho do nome][nome em cp1252, até 29 bytes]` … `[0x1F] = número de ações (2 a 70)`, ações de 5 bytes a partir de `0x20`: `[estado|tipo, valor baixo, valor alto, atraso alto, atraso baixo]`, depois um checksum (cobre de `0x1F` até o fim das ações). Tipos: 0 modificador, 1 tecla, 4 botão do mouse, 0xF atraso. Exemplo real: "Área de Transferência" = Win ↓ (450 ms), V ↓ (139 ms), V ↑ (8 ms), Win ↑.

## Estados e limites
- Taxa 2000, 4000 e 8000 Hz existem no software genérico, mas o **manual só lista até 1000 Hz**. O app nativo oferece apenas 125–1000.
- O app original só configura em 2.4G ou cabo, não em Bluetooth.

## Relatórios de entrada observados (teste dos botões, 2026-11-26, mouse por cabo)
- **Interface do mouse (hidraw5 no cabo), 7 bytes:** `[botões][x16][y16][roda][?]`. Máscara dos botões: `0x01` esquerdo, `0x02` direito, `0x04` meio (clique da roda), `0x08` voltar (lateral), `0x10` avançar (lateral). X e Y são inteiros de 16 bits (`ff ff` = −1). A roda vem no byte 5 (`ff` = −1 = para baixo, `01` = para cima).
- **Tecla de mídia (hidraw4, ID 5, 3 bytes):** o botão programado como atalho de mídia envia `05 27 02` ao apertar e `05 00 00` ao soltar (uso 0x0227, "atualizar" do navegador). Bate com a flash: índice 5 tem atalho do tipo 2 com 0x0227.
- **Aviso de mudança de status (hidraw4, ID 8, comando 0x0A):** `08 0a 00 00 00 0a 01 00 … chk`. O byte de dados `01` indica **DPI mudou** (campo `isDPIChanged` do `DeviceStatusChanged`). Os botões DPI+ e DPI− enviam a mesma mensagem; ela **não diz** qual nível ficou ativo.

## Mapa dos botões físicos (numeração do manual × índice na flash)
| Manual | Botão | O que envia (configuração atual) | Índice na flash (marcador do software = índice + 1) |
|---|---|---|---|
| 1 | esquerdo | botão do mouse 0x01 | 0 (marcador 1) |
| 2 | direito | botão do mouse 0x02 | 1 (marcador 2) |
| 3 | clique da roda | botão do mouse 0x04 (meio) | 2 (marcador 3) |
| 4 | lateral da frente (disparo rápido de fábrica) | mídia 0x0227 (atalho tipo 2) | **5** (marcador 6) |
| 5 | lateral do meio | avançar 0x10 | **4** (marcador 5) |
| 6 | lateral de trás | voltar 0x08 | **3** (marcador 4) |
| 7 | DPI+ (atrás da roda, **o mais próximo da roda**) | aviso de DPI (0x0A); **sobe** o nível | 9 (marcador 10), função DPI+ |
| 8 | DPI− (atrás da roda, **o mais longe da roda**) | aviso de DPI (0x0A); **desce** o nível | 10 (marcador 11), função DPI− |

Confirmado pelos relatórios: 1 a 6. Os botões 7 e 8 enviam o mesmo aviso; a distinção + e − foi **confirmada fisicamente** em 2026-11-26 (7 sobe, 8 desce o nível). **A numeração do software difere da do manual** nos botões 4, 5 e 6. As **posições dos marcadores** sobre a foto no software original não batem com os botões reais deste modelo (marcador 6 fica sobre um botão do topo, por exemplo), então não devem ser usadas como mapa.

## Aviso de status (comando 0x0A): bits do primeiro byte de dados
`0x01` DPI mudou, `0x40` nível da bateria mudou (visto com o mouse carregando no cabo). Pela estrutura `DeviceStatusChanged` do app original, a ordem dos bits é: DPI, taxa de resposta, perfil, luz do DPI, luz do logo, barra de LED e bateria. Só os bits `0x01` e `0x40` foram vistos na prática.

## DPI ao vivo (descoberto em 2026-11-26)
**O byte 0x04 da flash (índice do DPI atual) é atualizado pelo próprio mouse a cada aperto de DPI.** Depois de cada aviso (comando 0x0A, bit `0x01`), reler a flash em 0x04 mostra o nível ativo. Isso substitui a ideia de "nível ao vivo só na memória". Consequências:
- A flash **muda sozinha** quando o usuário aperta os botões de DPI; o "índice de DPI atual" na flash não é mais uma configuração fixa. O app nativo, ao gravar, só toca nos trechos que o usuário mudou, então não atrapalha isso.
- Para saber o nível ativo: ler `0x04` (valor e checksum `0x55 − valor`) e usar o nível `i` da tabela em `0x0C + 4·i`.
- Para trocar o nível ativo pelo software: gravar o par em `0x04` (testado: gravar `02 53` voltou o índice a 2 e a flash ficou idêntica ao backup).

## Modo de longo alcance (comandos 0x16 e 0x17)
- **Ler (0x17):** a resposta tem tamanho 10; o primeiro byte de dados é o modo (0 desligado, 1 ligado). Com o mouse desligado a resposta veio com 10 bytes zerados.
- **Gravar (0x16):** `[08][16][0][0][0][len = 10][modo][zeros][chk]`, com o modo (0 ou 1) no primeiro byte de dados. Formato lido na `hidusb32.dll` (`UsbServer_SetLongRangeMode`) e no app original (caixa "Long distance", que envia o estado marcado). **Ainda não testado no hardware.**
- Só existe pelo receptor 2.4G (o app original avisa "precisa estar no modo sem fio").

## Sincronização em tempo real (aviso 0x0A → trecho da flash a reler)
| Bit do aviso | Significado | Releitura |
|---|---|---|
| `0x01` | DPI mudou | `0x04–0x06` (índice do DPI atual) |
| `0x02` | taxa de resposta mudou | `0x00–0x02` |
| `0x04` | perfil/configuração mudou | flash inteira |
| `0x08` | luz do DPI mudou | `0x4C–0x54` |
| `0x10` e `0x20` | luz do logo / barra de LED | `0xA0–0xA8` |
| `0x40` | bateria mudou | comando 4 |
O app confere também a bateria e a presença do mouse a cada 2,5 s, e ao acordar o mouse relê o cabeçalho (`0x00–0x0C`, `0x4C–0x54`, `0xA0–0xA8`). **Só os bits `0x01` e `0x40` foram vistos na prática**; os demais (3+5, 3+6) estão previstos mas ainda não confirmados no hardware.

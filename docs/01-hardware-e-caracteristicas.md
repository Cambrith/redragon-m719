# 01 — Hardware e características

## Identificação (etiqueta do mouse, foto 01)
- Nome: **Redragon Invader Pro**. Modelo e HVIN: **M719RGB-PRO**. Versão: **V2**.
- Produto: "3-MODE CONNECTION WIRELESS GAMING MOUSE".
- FCC ID **TUVDS-2939C**, IC 7097B-DS2939C, Anatel **02980-24-16556** (a caixa traz o mesmo número).
- Elétrica na etiqueta do mouse: 5 V ⎓ 300 mA e 3,7 V ⎓ 38 mA. Na caixa: 5 V ⎓ 280 mA e 3,7 V ⎓ 64 mA. Não sei explicar a diferença.
- Chave inferior BT / OFF / 2.4G, botão BT PAIR. Fabricado na China.
- Nome completo usado no app nativo: **Redragon Invader Pro M719RGB-PRO V2**.

## O que foi confirmado na web
- **FCC ID TUVDS-2939C existe** (fccid.io/TUVDS2939C). Detentor: Eastern Times Technology Co., Ltd., Dongguan, China (fabricante dos Redragon). Descrição idêntica à etiqueta, código de produto DS-2939C, faixas 2402–2480 e 2405–2475 MHz, autorização de 28/04/2026. Um anexo do registro se chama "M719-WL Test Report": é o mesmo nome interno do software do Windows.
- O nome M719RGB-PRO (preto) e M719W-RGB-PRO (branco) confere com lojas brasileiras.
- **Não confirmado:** o número Anatel não foi achado no banco da Anatel (aparece em anúncios de outros mouses Redragon). O sensor real também não.

## Características (fontes: manual, caixa, mouse)
| Item | Valor | Fonte |
|---|---|---|
| Conexões | Bluetooth 5.1 ("BT 5.1 Mouse"), 2.4G (receptor) e cabo USB-C | manual, etiqueta |
| DPI máximo | 24000 | manual e caixa |
| DPI do botão | 400 / 800 / 1600 / 2400 / 3200 | manual |
| Taxa de resposta | 125 / 250 / 500 / 1000 Hz (não em Bluetooth) | manual |
| Botões programáveis | 8 | caixa |
| Iluminação | RGB, 6 padrões pelos botões 3+6 | manual |
| Suspensão | após 3 minutos parado | manual |
| Peso | 91 ± 10 g (sem cabo) | caixa |
| Dimensões | 117 × 64 × 39 mm | caixa |
| Bateria | lítio integrada, carga 5 V no máx. 1 A, sem carregador rápido | manual |
| Fabricante | Eastern Times Technology Co., Ltd, www.redragonzone.com | caixa |

## USB (lido do Linux)
| Dispositivo | ID | Detalhes |
|---|---|---|
| Receptor 2.4G | `3554:F5D5` | fabricante "CX", produto "2.4G Wireless Receiver", bcd 0x0110, 2 interfaces (hidraw0 teclado, hidraw1 mouse + configuração) |
| Mouse por cabo | `3554:F55E` | fabricante **Compx**, produto "3-mode mouse", bcd 0x0401, 3 interfaces, `bMaxPower` 494 mA |

Compx é o fabricante do chip. O número de série USB existe e não foi copiado para cá.

## Dados lidos do mouse
- Firmware **4.01** (resposta `04 01`). CID **23**, MID **41**, tipo de dispositivo **21**.
- Bateria: porcentagem, flag de carga e tensão em mV (ex.: 65%, carregando, 3955 mV).
- Perfil atual retornou 1. Modo de longo alcance: desligado.
- Sensor: o software indica o **código 8960**. O modelo real do sensor não está confirmado. As lojas citam PixArt PMW3325 com 10000 DPI, mas isso parece ser a versão anterior (V1), já que o manual e a caixa do V2 falam em 24000 DPI.

## Configuração atual do mouse (lida da flash em 2026-11-26)
- Taxa 1000 Hz, Motion Sync ligado, debounce 4 ms, LOD 1 mm, modo LP.
- 5 níveis de DPI: 1200, 2200, 3600, 6000 e 10500 (atual: 3600). Os outros 3 slots estão em 6400.
- Luz do DPI: modo 1 (fixa), brilho 16 (índice 1), velocidade 1. Barra de LED desligada (modo 6, vermelho).
- Botões: índices 0–4 = esquerdo, direito, meio, voltar, avançar; índice 5 = atalho (mídia "atualizar" do navegador); 9 = DPI+, 10 = DPI−.
- Macro 6: "Área de Transferência" (Win+V, 4 ações).

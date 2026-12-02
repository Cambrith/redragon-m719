# 04 — Testes realizados (2026-11-26)

Legenda: ✔ funcionou, ✘ falhou, ➜ pendente.

## Detecção e acesso
- ✔ Receptor `3554:F5D5` e mouse por cabo `3554:F55E` aparecem em `/sys/class/hidraw`.
- ✔ Regra udev `70-redragon-m719.rules` (criada pelo usuário) liberou o acesso com o próprio usuário, sem `sudo`.
- ✘ Com o Wine rodando, o `winedevice.exe` segura os `hidraw` e rouba as respostas do app nativo. Não usar os dois juntos.

## Leitura (somente consulta)
- ✔ Receptor: online, versão 4.01, bateria. Leitura completa da flash (6912 bytes) em 8,6 s.
- ✔ Os primeiros bytes lidos bateram com o dump do app original no Windows (`Device1_log.txt`).
- ✔ Parser da flash validado com dados reais: o macro "Área de Transferência" decodificou igual ao `MacroKey.txt` (450 ms, Win+V).
- ✔ A flash atual difere do dump antigo do Windows em só 10 bytes (0xAB5–0xABE), logo após o macro 6: sobra de gravação anterior, sem efeito.
- ✔ **Mouse por cabo (`/dev/hidraw4`)**: online, bateria 65% carregando (3955 mV), CID 23, MID 41, tipo 21, versão 4.01, perfil 1, longo alcance desligado. Flash lida em 7,0 s, **idêntica à do receptor (0 diferenças)**.
- ✔ Mouse dormindo: o receptor responde só ao comando 3 (online = 0). O app nativo detecta e espera o mouse acordar.

## Escrita
- ✔ Regravar os mesmos 8 bytes em 0x0C: 0,1 s, conferido por releitura.
- ✔ Alterar a cor do nível 8 de DPI (nível oculto, endereço 0x48: `01 02 03 4F`), reler, conferir e **restaurar**: a flash final ficou idêntica à original.
- ➜ Gravar macro, combinação de teclas e função de botão pela interface (não testado).
- ➜ Gravar DPI, taxa, luz e demais opções pela interface (mesmo caminho de escrita, mas sem teste na tela).

## Interface nativa (GTK4)
- ✔ Abre sem moldura em 1020×700, com o fundo, a faixa de abas, a foto do mouse, os botões e os interruptores originais.
- ✔ Modo demonstração (`RD_DEMO=1`) mostra a configuração real sem o mouse.
- ✔ Modo real conectou sozinho, mostrou bateria 50% e a configuração.
- ✔ Textos em português; nome do produto "Redragon Invader Pro M719RGB-PRO V2".

## Backups da flash
`~/.local/share/redragon-m719/`: `flash-original.bin` (primeira leitura, referência para restaurar) e `flash-backup-*.bin`.

## Segurança do sistema
- O `sudo-temp verify` deu **ALERT** por causa da regra polkit `/etc/polkit-1/rules.d/50-udisks-mount-nvme.rules`. Nenhum `sudo` ou `pkexec` foi usado. O usuário ainda não confirmou se criou essa regra.

## Teste dos botões (2026-11-26, mouse por cabo, só escuta)
- 1ª rodada (`native/tools/map_buttons.py` antigo): muito movimento do mouse poluiu a saída; só serviu para ver os formatos de relatório.
- 2ª rodada (movimento filtrado), em ordem de tempo: **esquerdo, direito, tecla de mídia 0x0227, avançar (lateral), voltar (lateral), meio (clique da roda), aviso de DPI, aviso de DPI**, depois a roda para baixo (15 passos) e um clique esquerdo.
- ✔ Formatos de relatório documentados em `03-protocolo-hid.md`.
- ✔ Os dois botões de DPI geram o aviso de status (comando 0x0A).
- ✔ 3ª rodada (cada botão uma vez, na ordem 1 a 8): esquerdo, direito, **meio**, **mídia 0x0227**, **avançar**, **voltar**, e no fim dois avisos de DPI. Bate com a 2ª rodada (nela o meio veio por último, ordem 1, 2, 4, 5, 6, 3, 7, 8). O usuário não usou o padrão "N vezes", então a ordem exata vale pelas duas rodas em conjunto.
- ✔ Depois dos botões de DPI, a flash continuou **idêntica à original** (0 diferenças) e o nível salvo continuou 3600 (índice 2): o nível ao vivo fica só na memória do mouse.
- (histórico) Ordem em que o usuário apertou na 2ª rodada: **não confirmada na hora**. A numeração do manual (3 = roda, 4 = disparo rápido, 5 = avançar, 6 = voltar) só pode ser ligada aos relatórios depois dessa confirmação. Hipótese: o botão 4 (disparo rápido de fábrica) está programado como mídia 0x0227 no índice 5 da flash.

## Mapa final dos botões (provável, 2026-11-26)
Ver tabela em `03-protocolo-hid.md`.

## Teste de DPI (2026-11-26)
- Uma rodada de 100 s com `dpi_probe.py`: nenhum aperto de DPI foi capturado (só um aviso de bateria, `0x40`). O usuário decidiu **não repetir**. Sem resultado sobre + e −.

## Teste de DPI, 2ª tentativa (2026-11-26)
- ✔ `dpi_probe.py` com notificações na tela capturou 10 avisos de DPI. Após cada um o índice salvo mudou: 2→3→4 (blocos de 2 apertos), depois 4→3→2→1→0 (4 apertos), depois 0→1→2→3→4 (4 apertos). Ou seja, **os dois botões movem o nível em sentidos opostos, sem dar a volta** nos extremos (de 0 para 1 e de 4 para 3 foram cadeias de subida e descida, não saltos).
- ✔ Nos três blocos o sentido foi **+, −, +**, então os blocos foram feitos com **botões diferentes alternados**. Falta o usuário dizer qual botão (7 ou 8) foi o de cada bloco para confirmar quem é + e quem é −.
- O cabo USB foi desconectado durante o teste (erro de leitura em `/dev/hidraw4`); o mouse seguiu pelo receptor. 
- O nível ativo terminou em 4 (10500 DPI). **Restaurado** para o índice 2 (3600 DPI) gravando o par em 0x04; releitura completa: **0 diferenças** da flash original.

## Teste de DPI, 3ª tentativa (2026-11-26, pelo receptor)
- ✔ O usuário narrou enquanto apertava: primeiro o botão **mais próximo da roda (7)**, depois o **de trás, mais longe da roda (8)**. A escuta registrou: 2 avisos com o índice **subindo** (2→3→4) e 4 avisos com o índice **descendo** (4→3→2→1→0). Logo **7 = DPI+ e 8 = DPI−**, como diz o manual.
- O mouse dormiu duas vezes entre os testes (sem fio, ~3 min); o script passou a esperar o mouse acordar e avisar por notificação.
- ✔ Índice restaurado para 2 (3600 DPI): releitura completa com **0 diferenças** do backup.

## Tela de botões refeita (2026-11-26)
- O usuário apontou que os números dos botões estavam desalinhados e nos lugares errados. Causa: os marcadores usavam a numeração do software (índice + 1) e as posições do software original, que não correspondem aos botões deste modelo.
- Agora a tela mostra **8 marcadores com a numeração do manual** (1 a 8), cada um sobre o botão real da foto, e cada marcador seleciona o índice certo da flash (1→0, 2→1, 3→2, 4→5, 5→4, 6→3, 7→9, 8→10). O painel inferior mostra o número e o nome do botão (por exemplo, "4 · Lateral da frente (disparo rápido)").
- ✔ Verificado em modo demonstração: o marcador 4 abre "Tecla de mídia > Navegador: atualizar", igual ao que o mouse envia.
- Posições ajustadas olhando a foto; podem precisar de ajuste fino se algum número ainda parecer fora do botão.

## Interface nova (libadwaita), 2026-11-26
Pedidos do usuário: janela maximizada com controles melhores, marcadores de botões mais limpos, tudo alinhado, mais opções (longo alcance), atualização em tempo real (botões do mouse e bateria), bateria mais moderna, salvar automático ou manual.
- ✔ **Janela maximizada** ao abrir, com minimizar, maximizar e fechar do sistema; cabeçalho com logo, abas com os ícones do original, indicador de bateria, interruptor **Auto**, botão **Salvar** e aviso de estado ("Salvando…", "Salvo ✓", "Alterações não salvas", "Atualizado pelo mouse").
- ✔ **Layout com linhas e grupos do libadwaita** (sem posições absolutas): resolve os campos que passavam da borda, como a lista "Opção" na tela de botões.
- ✔ **Tela de Botões:** marcadores redondos vermelhos com contorno branco e sombra, lista com o que cada botão faz agora, e o editor da função logo abaixo da foto.
- ✔ **Novas opções em Ajustes:** modo de longo alcance, informações do dispositivo (conexão, firmware, CID/MID, bateria com barra colorida), iniciar com o sistema, atalho para as configurações de mouse do Plasma, restaurar/exportar/importar e descartar alterações.
- ✔ **Verificado em modo demonstração** (`RD_DEMO=1`, e `RD_DEMO_SYNC=1` para simular o mouse mudando sozinho): o nível em uso passou de 3600 para 6000 e a bateria de 82% para 79% **carregando**, sem ação do usuário. Com "Auto" desligado, mudar a taxa mostrou "Alterações não salvas" com o botão Salvar ativo; ao salvar, "Salvo ✓".
- ✔ A barra de abas e o cabeçalho **não se mexem** quando o texto muda (larguras fixas), problema encontrado e corrigido durante o teste.
- ✔ Tela de espera corrigida (imagem não estica; título "Mouse dormindo" quando é o caso).
- ➜ **Pendente com o mouse acordado:** conferir a sincronização real (botões 7/8, combinações 3+5 e 3+6), a gravação pela interface e ler/gravar o modo de longo alcance.

## Sono do mouse, tela de espera e mouse 3D (2026-11-26)
- **Sono do mouse:** no app original, o "Sleep mode > tempo até o mouse dormir" grava no **mesmo campo** (`allLedOffTime`, byte `0xAD`) do "tempo até a luz apagar". Ele já existia no app nativo, escondido na aba Luz. Agora fica em **Ajustes > Energia**, com um interruptor "Manter o mouse acordado por mais tempo" (grava 240 = 40 min, o máximo da lista original; ao desligar, volta ao valor anterior ou 3 min) e o tempo escolhido. O valor atual do mouse do usuário é **2 min 30 s (150 s)**, fora da lista; a tela mostra "2 min 30 s (atual)". O manual diz que a fábrica dorme em 3 minutos. Não existe opção "nunca": o limite conhecido é 40 min. **Ainda não testei no hardware se o mouse realmente fica acordado.**
- **Tela de espera:** troquei o quadrado antigo por uma imagem 3D feita no Blender (mouse com brilho vermelho, reflexo da faixa RGB no chão).
- **Mouse 3D girável (Blender 4.5):** modelo procedural em `native/tools/blender/build_mouse.py` (proporções da caixa: 117 × 64 × 39 mm; corpo, emendas das teclas, roda, botões de DPI, três laterais, faixa RGB com arco-íris, logo e USB-C). Gera `res/mouse3d/hero.png` e os quadros girando (36 ângulos × 3 inclinações) com a posição de cada botão em cada quadro (`anchors.json`). No app, arrastar gira o mouse, e escolher um botão na lista gira até mostrá-lo. Sem os quadros, o app usa a foto como reserva.
- Comandos: `blender-4.5 -b --python build_mouse.py -- hero saida.png` e `-- turntable pasta 22` (22 = amostras; ~11 s por quadro).
- O modelo é uma **aproximação estilizada**, não a geometria exata do produto.

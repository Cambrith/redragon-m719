# 06 — Pendências

## Para fechar com testes do usuário
1. ~~Mapear os botões físicos~~ **feito** (tabela em `03-protocolo-hid.md`). Resta: confirmar fisicamente qual botão de DPI é + e qual é −, (7 = + e 8 = − já confirmado) e refazer a tela de botões com uma vista de cima baseada no desenho do manual (as posições dos marcadores do software original não servem).
2. **Testar a gravação pela interface:** trocar a função de um botão, gravar um macro, gravar uma combinação, mudar DPI e luz, e confirmar o efeito no mouse.
3. **DPI ao vivo e acima de 16000:** o nível ativo dos botões de DPI não aparece na flash nem no aviso; falta achar como ler. E decodificar decodificar 16200–24000 (passo 200, sinalizador `0x11`). Possível teste físico: medir contagens ao mover o mouse por uma distância conhecida.
4. **Modos de luz:** confirmar o que cada um dos 6 padrões da barra (e os do LED de DPI) faz, comparando com os botões 3+6.

## Para fazer no código
- Seletor de dispositivo (quando houver receptor e cabo ao mesmo tempo).
- Troca de perfil (comandos 0xE/0xF), pareamento, LED do receptor (0x14/0x15), longo alcance (0x16/0x17).
- Interface de entrada ID 16 (vendor 0xff05) do mouse por cabo: ainda não decodificada.
- Calibração de superfície e atualização de firmware: não implementar sem necessidade (risco).

## Para confirmar
- Modelo real do sensor do V2 (o software diz código 8960).
- Número Anatel 02980-24-16556 no banco da Anatel.
- Diferença de corrente entre a etiqueta (300/38 mA) e a caixa (280/64 mA).

## Segurança
- O alerta do `sudo-temp` (regra polkit `50-udisks-mount-nvme.rules`) continua sem resposta do dono.

## DPI (retomado em 2026-11-26)
- Resolvido: o nível ativo se lê em `0x04` da flash. Confirmado: 7 = + e 8 = −. Pendente: medir/decodificar DPI acima de 16000. O app nativo segue limitado a 100–16000 DPI.

## Depois da interface nova (2026-11-26)
- Testar com o mouse acordado: sincronização ao vivo real (DPI pelos botões, taxa pelo 3+5, luz pelo 3+6) e a bateria; modo de longo alcance (ler e gravar).
- Ideias ainda não feitas: troca de perfil (comandos 0xE/0xF), pareamento do receptor (0x05/0x06), LED do receptor (0x14/0x15), seletor de dispositivo quando houver receptor e cabo ao mesmo tempo, ícone de bandeja.
- `RD_DEBUG=1` imprime no terminal os avisos do mouse (útil para conferir a sincronização).

## Depois de Energia e 3D (2026-11-26)
- Confirmar no hardware que o tempo de sono escolhido (inclusive 40 min) é obedecido pelo mouse.
- Revisar o modelo 3D comparando com o produto real (formato, posições dos botões) e refinar se necessário.

## Estado ao fim da sessão (2026-11-26, limite de uso atingido)
- Pronto: mouse 3D girável integrado (108 quadros em `native/res/mouse3d/frames`), barra de controles dentro do cartão, tela de espera com imagem 3D, Ajustes > Energia.
- Falta testar: arrastar para girar e a rotação automática ao escolher botão (só vi a vista inicial); tudo com o mouse real acordado (sincronização, tempo de sono, longo alcance); o editor da função na tela de Botões ainda pode ficar parcialmente abaixo da dobra em 768 px de altura.

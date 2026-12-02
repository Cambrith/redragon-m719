# Redragon Invader Pro M719RGB-PRO V2 — documentação do projeto

Tudo o que foi descoberto, testado e decidido no projeto de portar o configurador do Windows para Linux. Atualizado em 2026-11-26.

| Arquivo | Conteúdo |
|---|---|
| [01-hardware-e-caracteristicas.md](01-hardware-e-caracteristicas.md) | Identificação, USB, características confirmadas e dúvidas |
| [02-manual-e-caixa.md](02-manual-e-caixa.md) | Resumo de cada página do manual, da caixa e da etiqueta |
| [03-protocolo-hid.md](03-protocolo-hid.md) | Protocolo de configuração (engenharia reversa), mapa da flash |
| [04-testes-realizados.md](04-testes-realizados.md) | Registro dos testes e resultados |
| [05-wine.md](05-wine.md) | Tentativa de rodar o app original no Wine |
| [06-pendencias.md](06-pendencias.md) | O que falta fazer ou confirmar |
| `fotos/` | Fotos originais (etiqueta, manual, caixa) |

O app nativo está em `../native/` (`python3 run.py`). A cópia do app original do Windows está em `../app/`. A análise (scripts e dados extraídos) está em `../re/`.

> As fotos contêm o número de série do aparelho. Não publique esta pasta sem apagar ou cortar a foto 01.

## Instalação no menu do Plasma
- Atalho: `~/.local/share/applications/br.local.RedragonM719.desktop` (cópia-fonte em `native/br.local.RedragonM719.desktop`).
- **Nome:** Redragon Invader Pro M719RGB-PRO V2. **Nome genérico:** Configurador de mouse gamer. **Categorias:** Settings; HardwareSettings.
- **Ícone:** `~/.local/share/icons/hicolor/{48,64,128,256}x…/apps/br.local.RedragonM719.png` (gerado a partir da foto do mouse do software original).
- O ID do app (`br.local.RedragonM719`) é o mesmo nome do atalho, para o Plasma agrupar a janela e mostrar o ícone.
- Abre com `python3 ~/Projetos/redragon-m719/native/run.py`. **Se a pasta do projeto for movida, o atalho para de funcionar** (o caminho está dentro dele).
- Para atualizar o menu depois de editar o atalho: `update-desktop-database ~/.local/share/applications && kbuildsycoca6`.

## Interface (resumo)
- Reescrita em GTK4 + libadwaita (`native/redragon/`): `app.py` (janela), `pages.py` (as 5 telas), `widgets.py` (tema e componentes), `backend.py` (conexão e sincronização), `protocol.py`, `flash.py`, `keys.py`.
- Abre maximizada. **Auto** (salvar sozinho) vem ligado; desligado, o botão **Salvar** grava e "Descartar alterações" volta ao que está no mouse. A preferência fica em `~/.config/redragon-m719/settings.json`.
- Sincronização em tempo real: veja `03-protocolo-hid.md`. Uma edição sua ainda não salva **vence** uma mudança vinda do mouse no mesmo byte.
- Variáveis de ambiente de teste: `RD_DEMO=1` (sem mouse), `RD_DEMO_SYNC=1` (simula mudanças do mouse), `RD_DEBUG=1` (mostra avisos no terminal).

# 05 — Tentativa de rodar o app original no Wine

**Estado: parado. O app original não rodou.** Nenhum processo do Wine está ativo. O prefixo `../prefix` tem ~582 MB e não tem .NET nem Mono instalados (não existem `Microsoft.NET` nem `mono` dentro dele). Wine 11.0 vanilla.

## Por que não roda de forma simples
- O `Mouse Drive Beta.exe` é .NET Framework 4.x **com código C++/CLI (modo misto)**. O Wine-Mono não executa esse tipo de assembly, então precisa do .NET Framework real.
- Ele carrega `hidusb32.dll` e a CRT embutidas pelo Costura.Fody.
- O app original conversa com o mouse por `HidD_*`/`WriteFile`, o que no Wine depende do serviço PlugPlay e do `winebus` (que usa os `hidraw`).

## Histórico
1. Primeiro prefixo: o `wineboot` travou. O disco estava muito ocupado após o boot (I/O no btrfs).
2. Prefixo novo, criado em segundo plano: levou ~15 min (copia de arquivos INF).
3. `winetricks vcrun2022`: o instalador x86 abortou (status 130).
4. `winetricks dotnet48`: instalou o `dotnet40` antes; o `Setup.exe` ficou sem progresso por mais de 40 minutos (prefixo parado em 581 MB). Encerrado à mão.
5. Antes disso, com o prefixo meio pronto, o app subiu como processo mas **não abriu janela**; o log mostrou `PlugPlay failed to start`.

## Observações úteis
- Comandos do Wine em primeiro plano travam no shell do agente. Rodar sempre em segundo plano (`nohup setsid`).
- O instalador do `dotnet40` não é suportado direito no Wine ("does not yet fully work").
- Enquanto o Wine roda, o `winedevice.exe` segura `/dev/hidraw*` e atrapalha o app nativo.

## Se for retomar
- Criar um prefixo **de 32 bits** limpo e instalar `dotnet48` ali (é o caminho que costuma funcionar). Tempo estimado 30–60 min, sem garantia.
- Alternativa descartada: Mono (o app é modo misto).
- A versão nativa já cobre o que o app faz, então o Wine só serviria para comparar o visual e o comportamento.

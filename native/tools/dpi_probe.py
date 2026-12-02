#!/usr/bin/env python3
"""A cada aviso de DPI do mouse (cmd 0x0A), relê a flash (so leitura) e mostra o
indice de DPI salvo e outros campos, para ver se o nivel ao vivo aparece.
Uso: python3 dpi_probe.py [segundos=100] [/dev/hidrawN]"""
import os, select, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from redragon.protocol import *
dur = float(sys.argv[1]) if len(sys.argv) > 1 else 100
m = Mouse(sys.argv[2] if len(sys.argv) > 2 else None).open()
print("conectado em", m.path, flush=True)
def note(txt):
    try:
        subprocess.Popen(["notify-send", "-t", "4000", "Teste de DPI", txt])
    except OSError:
        pass
warned = False
while not m.online():
    if not warned:
        note("O mouse está dormindo. MEXA o mouse para acordá-lo.")
        print("mouse dormindo; aguardando voce mexer...", flush=True)
        warned = True
    time.sleep(0.7)
note("Escuta iniciada! Aperte o botão 7 três vezes (5 s entre cada), espere 8 s e aperte o 8 três vezes.")
def snap():
    f = m.read_flash(0x00, 12)
    return f[4], f[5], f.hex(" ")
idx0, chk0, hx0 = snap()
print(f"inicio: indice salvo={idx0} (chk ok={chk0 == (0x55 - idx0) & 0xFF})  bytes0..11={hx0}", flush=True)
t0, n = time.time(), 0
while time.time() - t0 < dur:
    if not select.select([m.fd], [], [], 0.2)[0]:
        continue
    try:
        d = os.read(m.fd, 64)
    except BlockingIOError:
        continue
    if d[0] == 8 and len(d) >= 17 and d[1] == 0x0A:
        n += 1
        t = time.time() - t0
        time.sleep(0.5)
        try:
            idx, chk, hx = snap()
            print(f"{t:6.1f}s aviso #{n}: dados={d[5:14].hex(' ')} | indice salvo agora={idx}", flush=True)
            note(f"Aviso #{n} recebido (" + ("DPI mudou" if d[6] & 1 else f"outro: {d[6]:#04x}") + "). Anote a cor do LED.")
        except DeviceError as e:
            print(f"{t:6.1f}s aviso #{n}: sem leitura ({e})", flush=True)
print("fim.")

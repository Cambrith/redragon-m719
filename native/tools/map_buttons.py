#!/usr/bin/env python3
"""Escuta (somente leitura) as interfaces HID 3554 e mostra, em ordem de tempo,
so o que importa: botoes, roda e relatorios especiais. Movimento e ignorado.

Uso: python3 map_buttons.py [segundos=90]
Nao envia nada ao mouse. Salva o bruto em /tmp/map_buttons_raw.txt.
"""
import glob, os, select, sys, time

dur = float(sys.argv[1]) if len(sys.argv) > 1 else 90
BTN = {0x01: "ESQUERDO", 0x02: "DIREITO", 0x04: "MEIO(roda)", 0x08: "VOLTAR(lateral)", 0x10: "AVANCAR(lateral)"}

fds = {}
for sd in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
    try:
        uev = open(sd + "/device/uevent").read().upper()
        if "HID_ID=0003:00003554" not in uev:
            continue
        iface = open(sd + "/device/../bInterfaceNumber").read().strip()
        fds[os.open("/dev/" + os.path.basename(sd), os.O_RDONLY | os.O_NONBLOCK)] = (os.path.basename(sd), iface)
    except OSError:
        pass
print("escutando", ", ".join(f"{n}(if{i})" for n, i in fds.values()), f"por {dur:.0f}s. Comece a apertar!", flush=True)

raw = open("/tmp/map_buttons_raw.txt", "w")
t0, last_btn, n = time.time(), 0, 0
while time.time() - t0 < dur:
    r, _, _ = select.select(list(fds), [], [], 0.2)
    for fd in r:
        try:
            d = os.read(fd, 64)
        except BlockingIOError:
            continue
        t = time.time() - t0
        node, iface = fds[fd]
        raw.write(f"{t:7.2f} {node} {d.hex(' ')}\n")
        if node == "hidraw5" and len(d) == 7:           # mouse: [botoes, x16, y16, roda, ?]
            btn, wheel = d[0], d[5] if d[5] < 128 else d[5] - 256
            if btn != last_btn:
                pressed = [BTN[b] for b in BTN if btn & b and not last_btn & b]
                released = [BTN[b] for b in BTN if last_btn & b and not btn & b]
                if pressed:
                    n += 1
                    print(f"{t:6.1f}s  #{n}  APERTOU  {', '.join(pressed)}", flush=True)
                if released:
                    print(f"{t:6.1f}s       soltou   {', '.join(released)}", flush=True)
                last_btn = btn
            if wheel:
                n += 1
                print(f"{t:6.1f}s  #{n}  RODA {'CIMA' if wheel > 0 else 'BAIXO'} ({wheel})", flush=True)
        elif node != "hidraw5" and node != "hidraw1" or (node == "hidraw1" and d[0] not in (1,)):
            if d[0] == 0x08 and len(d) >= 17 and d[1] == 0x0A:
                n += 1
                print(f"{t:6.1f}s  #{n}  AVISO DO MOUSE (status mudou) dados={d[5:12].hex(' ')}", flush=True)
            elif d[0] == 0x05:
                n += 1
                print(f"{t:6.1f}s  #{n}  MIDIA (consumer) uso={d[1] | d[2] << 8:#06x}", flush=True)
            elif d[0] in (0x10, 0x02, 0x03):
                print(f"{t:6.1f}s       outro rel. ID {d[0]}: {d.hex(' ')}", flush=True)
            elif node in ("hidraw0", "hidraw3"):
                if any(d):
                    n += 1
                    print(f"{t:6.1f}s  #{n}  TECLADO ({node}): {d.hex(' ')}", flush=True)
print("fim.")

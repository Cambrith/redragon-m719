import os, time, sys
from redragon.protocol import Mouse
from redragon.flash import *
bk=os.path.expanduser("~/.local/share/redragon-m719"); os.makedirs(bk,exist_ok=True)
with Mouse() as m:
    print("dispositivo", m.path, hex(m.pid or 0))
    print("online", m.online(), "versao", m.version(), "bateria", m.battery())
    t=time.time(); raw=m.read_all_flash(lambda p: print(f"\r{p*100:3.0f}%",end="",flush=True)); print(f"\nlido {len(raw)} bytes em {time.time()-t:.1f}s")
    open(f"{bk}/flash-backup-{time.strftime('%Y%m%d-%H%M%S')}.bin","wb").write(raw)
    open(f"{bk}/flash-original.bin","wb").write(raw) if not os.path.exists(f"{bk}/flash-original.bin") else None
f=Flash(raw)
print({k:f.get(k) for k in CONFIG_FIELDS})
for i in range(N_DPI): s=f.dpi_stage(i); print(i,s.dpi,s.ex,s.color)
print("dpi_led",f.dpi_led()); print("led_bar",f.led_bar())
for i in range(N_KEYS): k=f.key(i); print("key",i,k)
for i in range(N_KEYS):
    sc=f.shortcut(i)
    if sc.events: print("shortcut",i,sc.events)
    mc=f.macro(i)
    if mc.events: print("macro",i,mc.name,[(e.state,e.type,e.value,e.delay) for e in mc.events])

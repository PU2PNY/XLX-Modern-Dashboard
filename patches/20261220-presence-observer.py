#!/usr/bin/env python3
"""Passive display-only presence. Never sends packets or changes XLXD."""
import ipaddress
import json
import os
import re
import selectors
import subprocess
import time
from pathlib import Path

PORTS={30001:'D-STAR/DExtra',20001:'D-STAR/DPlus',30051:'D-STAR/DCS',
       62030:'DMR',8880:'DMR',42000:'C4FM/YSF',12345:'Icom G3',
       12346:'Icom G3',40000:'Icom G3',21110:'IMRS',10002:'XLX Interlink'}
OUT=Path('/run/xlx026-panel-presence/last.json')
LINE=re.compile(r'^(\d+\.\d+)\s+.*?\bIP\s+(\S+) > (\S+)\.(\d+): UDP, length \d+')
MAX_ENDPOINTS=4096

def parse(line):
    m=LINE.match(line)
    if not m: return None
    port=int(m[4])
    if port not in PORTS: return None
    ip=m[2].rsplit('.',1)[0]
    try: ip=str(ipaddress.IPv4Address(ip))
    except ValueError: return None
    return PORTS[port]+'|'+ip,float(m[1])

def main():
    started=time.time()
    received={}
    dest=str(ipaddress.IPv4Address(os.environ['XLX_PRESENCE_SERVER']))
    filt='ip and udp and dst host '+dest+' and ('+' or '.join('dst port '+str(p) for p in PORTS)+')'
    proc=subprocess.Popen(['/usr/bin/tcpdump','-p','-i','any','-Q','in','-nn','-tt','-l','-s','64',filt],
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0)
    sel=selectors.DefaultSelector()
    sel.register(proc.stdout,selectors.EVENT_READ)
    buf=b''
    last_write=0.0
    try:
        while True:
            if proc.poll() is not None: raise RuntimeError('passive capture stopped')
            for key,_ in sel.select(.25):
                chunk=os.read(key.fd,65536)
                if not chunk: raise RuntimeError('passive capture EOF')
                buf+=chunk
                *lines,buf=buf.split(b'\n')
                if len(buf)>4096: buf=b''
                for raw in lines:
                    event=parse(raw.decode('ascii','replace'))
                    if event:
                        endpoint,at=event
                        now=time.time()
                        if at<=now+2 and at>=now-30:
                            if len(received)>=MAX_ENDPOINTS and endpoint not in received:
                                continue
                            received[endpoint]=max(at,received.get(endpoint,0))
            now=time.time()
            if now-last_write>=.5:
                # Keep timestamps in memory/tmpfs only; no packet payloads are stored.
                # A one-hour retention avoids an old silent endpoint reverting to online.
                received={k:v for k,v in received.items() if now-v<3600}
                tmp=OUT.with_suffix('.tmp')
                tmp.write_text(json.dumps({'started_at':started,'updated_at':now,'seen':received},separators=(',',':')))
                os.chmod(tmp,0o640)
                os.replace(tmp,OUT)
                last_write=now
    finally:
        proc.terminate()
        try: proc.wait(timeout=2)
        except subprocess.TimeoutExpired: proc.kill()

if __name__=='__main__': main()

"""Gera os efeitos sonoros no ElevenLabs (sound-generation). A chave é injetada pelo ambiente (nunca no repositório).
Uso: python sfx_eleven.py <pasta-sfx> <lista.json>   (lista: [{"nome", "texto", "dur"}]); arquivos já gerados são pulados."""
import json
import sys
import time
import urllib.request
from pathlib import Path

out = Path(sys.argv[1])
for it in json.loads(Path(sys.argv[2]).read_text()):
    f = out / f"{it['nome']}.mp3"
    if f.exists() and f.stat().st_size > 1000:
        continue
    body = json.dumps({"text": it["texto"], "duration_seconds": it["dur"], "prompt_influence": it.get("inf", 0.45)}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", body,
                                 {"Content-Type": "application/json", "Accept": "audio/mpeg"})
    for k in range(4):
        try:
            f.write_bytes(urllib.request.urlopen(req, timeout=120).read())
            print("ok", it["nome"])
            break
        except Exception as e:  # noqa: BLE001
            print("tentativa", k, it["nome"], e)
            time.sleep(3 * (k + 1))

"""Voz da calibração: ElevenLabs eleven_v3, voz Luciano, pt, velocidade normal (a chave é injetada pelo proxy, nunca no código).
Saída: voice_pt.mp3 e voice_pt_alinhamento.json (tempos por caractere) ao lado deste script."""
import base64, json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
texto = open(os.path.join(HERE, "..", "voice_pt.txt"), encoding="utf-8").read().replace("— ", "").strip()
body = json.dumps({"text": texto, "model_id": "eleven_v3", "language_code": "pt"}).encode()
req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/FOhTvAmqIK234DPck9zT/with-timestamps?output_format=mp3_44100_128",
                             body, {"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
r = json.loads(urllib.request.urlopen(req, timeout=300).read())
open(os.path.join(HERE, "voice_pt.mp3"), "wb").write(base64.b64decode(r["audio_base64"]))
json.dump(r.get("normalized_alignment") or r.get("alignment"), open(os.path.join(HERE, "voice_pt_alinhamento.json"), "w"), ensure_ascii=False)
print("ok")

# Amostras de voz para o vídeo dos bastões (estilo contador de histórias). ElevenLabs eleven_v3, pt. Chave pelo proxy.
import json, sys, urllib.request
TXT = ("Em 1834, um funcionário teve uma ideia simples: queimar uns bastões velhos de madeira. "
       "Parecia inofensivo. Só que naquela mesma noite, o Parlamento inteiro estava pegando fogo.")
VOZES = {"nick": "2SkYIfyzuRTrp5E5AUcL", "viajante": "urHXVUOxm0ZDI0ypEYDd", "zeus": "1uHvkX3FWSXAsmP9RhiK",
         "wesley": "WFSxKvz27RguNRD3Phoq", "eduardo": "H2bV051FngNxkuTNROyc", "luciano": "FOhTvAmqIK234DPck9zT", "caio": "V5oJ127WWIhqttTL85mI"}
for nome, vid in VOZES.items():
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
        data=json.dumps({"text": TXT, "model_id": "eleven_v3", "language_code": "pt"}).encode(),
        headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
    try:
        open(f"amostra_{nome}.mp3", "wb").write(urllib.request.urlopen(req, timeout=120).read()); print(nome, "ok")
    except urllib.error.HTTPError as e: print(nome, "ERRO", e.code, e.read()[:200])

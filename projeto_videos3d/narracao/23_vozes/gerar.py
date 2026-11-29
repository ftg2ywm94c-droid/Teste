# Narração do 23 com a voz Luciano (ElevenLabs eleven_v3, pt). Texto do bloco "## Narração" do roteiro. Chave pelo proxy.
import json, re, sys, urllib.request, os
HERE = os.path.dirname(os.path.abspath(__file__))
md = open(os.path.join(HERE, '..', '..', 'roteiros', '23_bastoes.md')).read()
txt = md.split('## Narração', 1)[1].strip()
txt = txt.replace('1290', 'mil duzentos e noventa').replace('1826', 'mil oitocentos e vinte e seis').replace('1834', 'mil oitocentos e trinta e quatro')
out = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'N1.mp3')
req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/FOhTvAmqIK234DPck9zT?output_format=mp3_44100_128",
    data=json.dumps({"text": txt, "model_id": "eleven_v3", "language_code": "pt"}).encode(),
    headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
open(out, 'wb').write(urllib.request.urlopen(req, timeout=300).read()); print('ok', out, len(txt.split()), 'palavras')

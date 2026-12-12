# Narração do 28 (Chernobyl) com a voz Luciano (ElevenLabs eleven_v3, pt). Texto do bloco "## Narração" do roteiro. Chave pelo proxy.
import json, sys, urllib.request, os
HERE = os.path.dirname(os.path.abspath(__file__))
md = open(os.path.join(HERE, '..', '..', 'roteiros', '28_chernobyl.md')).read()
txt = md.split('## Narração', 1)[1].split('\n', 1)[1].split('\n## ', 1)[0].strip()
txt = txt.replace('1986', 'mil novecentos e oitenta e seis').replace('2005', 'dois mil e cinco').replace('2019', 'dois mil e dezenove')
out = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'N1.mp3')
req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/FOhTvAmqIK234DPck9zT?output_format=mp3_44100_128",
    data=json.dumps({"text": txt, "model_id": "eleven_v3", "language_code": "pt"}).encode(),
    headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
open(out, 'wb').write(urllib.request.urlopen(req, timeout=300).read()); print('ok', out, len(txt.split()), 'palavras')

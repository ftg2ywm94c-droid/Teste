"""Efeitos do ElevenLabs. Não gera de novo o que já existe. A chave é injetada pelo ambiente."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(
 quarto=("Aquarium air pump bubbling steadily, close, continuous small bubbles, no voices, no music",8),
 surpresa=("Cartoon surprise pop, one short bright bouncy pop, dry, no music",0.6),
 carimbo=("Rubber stamp slammed on a wooden desk, one loud punchy smack, close, dry, no music",0.6),
 pcdesliga=("Old computer powering down, short descending electric hum and a click, no music",1.0),
 fumaca=("Cartoon magic smoke poof, one soft airy burst, no voices, no music",0.8),
 arremesso=("Object thrown through the air, fast soft whoosh rising, no impact, no music",0.8),
 engole=("Magic portal swallowing a box, deep short gulp whoosh with warm glowing shimmer, no music",1.0),
 digita=("Fast keyboard typing on a soft keyboard, short burst, close, no music",1.0),
 voapouso=("Cartoon pop out whoosh then a soft landing thump on a carpet, no music",0.9),
 casas=("Two big wooden toy houses landing on a wooden floor, two heavy soft thuds, no music",0.9),
 camera=("Vintage film movie camera starting to roll, mechanical ratchet click and whirring reel, no music",1.3),
 placa=("Small wooden sign dropped on a carpet, one short wooden clack, no music",0.5),
 tada=("Small group of people cheering a short happy wordless hooray, indoors, no music",1.5),
 ruanoite=("Dark empty street at night, low wind and two slow footsteps on wet asphalt, suspense, no music",1.2),
 abelha=("Giant bee buzzing very close, loud aggressive wing buzz, no music",1.2),
 baleia=("Whale breaching from the ocean, huge water splash and low whale call, no music",1.4),
 armadura=("Suit of armor turning its helmet, heavy metal plates creaking and one clank, stone hall, no music",1.2),
 risco=("Thick marker drawing one fast long line on paper, squeaky felt tip stroke, close, dry, no music",0.7),
 estalo=("Light cartoon bubble pop, one tiny clean pop, dry, no music",0.5),
 sino=("One warm small notification bell ding, clean, medium ring, no music",1.3))
def g(k):
    if os.path.exists(k+'.mp3'): return k,'já existe'
    t,d=S[k]
    r=subprocess.run(['curl','-sS','--retry','4','--retry-delay','3','--retry-all-errors','-f','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6)),'-o',k+'.tmp'],capture_output=True,text=True)
    if r.returncode: return k,'ERRO '+r.stderr[-120:]
    os.rename(k+'.tmp',k+'.mp3'); return k,'ok'
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,S): print(*x)

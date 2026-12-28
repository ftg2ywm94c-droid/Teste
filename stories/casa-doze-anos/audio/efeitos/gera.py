"""Efeitos do ElevenLabs. Não gera de novo o que já existe. A chave é injetada pelo ambiente."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(
 chave=("Big metal key with a tag jingling once as it is handed over, close, dry, no music",0.8),
 chaves=("Many metal keys raised and jingling together, a dozen people, close, dry, no music",1.5),
 espanto=("Small group of people gasping in surprise together indoors, short, no music",1.2),
 rio=("Calm river water flowing under a wooden bridge, gentle lapping, daytime birds far away, no music",8),
 martelo=("Hammer hitting a wooden plank, three quick solid knocks outdoors, close, dry, no music",1.3),
 carro=("Vintage convertible car arriving and braking to a stop, engine purr, short soft tire squeak, no music",2.5),
 lancha=("Small vintage motorboat approaching slowly and idling down, soft outboard putter with water lapping, no music",2.5),
 barco=("Small wooden boat knocking gently against a dock with water lapping, close, no music",2),
 buzina1=("Vintage truck horn, two short honks, outdoors, no music",1.5),
 buzina2=("Several old trucks honking impatiently in a queue, different horn pitches, outdoors, no music",2.5),
 caminhoes=("Convoy of heavy old trucks rolling slowly over a wooden bridge, engines rumble and planks creak, then air brakes stop, no music",4.5),
 fecha=("Wooden house door slamming shut and lock clicking, close, dry, no music",1),
 cadeado=("Old brass door lock rattling, key fails to turn, metallic clicks, close, dry, no music",1),
 livro=("Large heavy old book opened, cover creak and thick page turn, close, dry, no music",1.2),
 tabuas=("Wooden planks dropping into place one after another quickly, a dozen wooden clacks, dry, no music",2),
 grito=("Angry crowd of twelve people shouting all at once in outrage, wordless, outdoors, short, no music",2.5),
 lacre=("Wide adhesive tape ripped and slapped onto a wooden door, close, dry, no music",0.9),
 mala=("Leather suitcase set down on a wooden floor, soft thud with buckle clink, close, dry, no music",0.8),
 sininho=("Small shop door bell ring, single, close, dry, no music",1.2),
 passos=("Slow footsteps of one tired person walking on a wooden shop floor, five steps, close, dry, no music",2.2))
def g(k):
    if os.path.exists(k+'.mp3'): return k,'já existe'
    t,d=S[k]
    r=subprocess.run(['curl','-sS','--retry','4','--retry-delay','3','--retry-all-errors','-f','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6)),'-o',k+'.tmp'],capture_output=True,text=True)
    if r.returncode: return k,'ERRO '+r.stderr[-120:]
    os.rename(k+'.tmp',k+'.mp3'); return k,'ok'
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,S): print(*x)

"""Efeitos do ElevenLabs. Não gera de novo o que já existe. A chave é injetada pelo ambiente."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(
 ruasol=("Quiet sunny small town street ambience, a few birds chirping, light breeze, no voices, no traffic, no music",10),
 chuvaforte=("Steady heavy rain on a street and on canvas awnings, outdoors, continuous, no thunder, no music",14),
 chuvamar=("Heavy rain falling on deep flood water, continuous wide outdoor, no thunder, no music",6),
 trovoada=("One distant thunder rumble, soft low roll, no rain, no music",3),
 guardaabre=("Umbrella popping open, one fast fabric whump with a small metal click, close, dry, no music",0.7),
 guardafecha=("Umbrella closing, fabric folding and small metal click, close, dry, no music",0.7),
 portadesce=("Metal rolling shop shutter pulled down fast, rattling slats and final clunk on wood, no music",1.3),
 portasobe=("Metal rolling shop shutter pushed up fast, rattling slats, stop, no music",1.2),
 risadas=("Small crowd of men and women laughing out loud, natural happy laughter, outdoors, no words, no music",2.6),
 moedamao=("One metal coin dropped into a hand, single bright clink, close, dry, no music",0.6),
 moedas=("Ten coins stacked quickly one on another in a hand, fast bright clinks, close, dry, no music",0.9),
 papelmao=("Small paper ticket handed over, one crisp short rustle, close, dry, no music",0.5),
 papelabre=("Folded paper unfolded, two crisp folds, close, dry, no music",0.8),
 troca=("Cartoon quick change, fast cloth whoosh ending in a soft pop, no music",0.7),
 carrochega=("1930s car rolling in on wet street and stopping, short engine purr and soft brake squeak, no horn, no music",1.5),
 brilho=("Single tiny bright sparkle ting, glassy, short, cartoon tooth gleam, no music",0.8),
 jornal=("Newspaper page lowered and folded, crisp rustle, close, dry, no music",0.9),
 varrida=("Fast soft air whoosh, camera swing, clean, no impact, no music",0.7),
 agua=("Flood water rising and flowing through a street, gurgling, no voices, no music",4),
 remo=("Wooden rowing boat oar dipping in water, two slow strokes, close, no music",2.5),
 vazio=("Hand knocking on an empty wooden shelf, two hollow knocks, close, dry, no music",0.8),
 fabricapara=("Old factory machine winding down and stopping, slowing mechanical chug ending in a last clank, no music",2.6),
 alegria=("Small group of townspeople cheering a short happy wordless hooray, outdoors, no music",1.8),
 carroca=("Wooden hand cart with big wheels rolling on stone pavement, creaking axle, no horse, no music",3.5),
 porao=("Several closed umbrellas dropped into a wooden barrel, clatter of wood handles, indoors, close, no music",0.9),
 passosagua=("Man wading quickly through knee deep water, splashing steps, no music",2.3),
 goteja=("Water dripping from soaked clothes on wood, several drops, close, no music",1.5),
 golpe=("One soft low comic thud, short, dry, no music",0.6),
 fecho=("One warm small shop bell ding, clean, medium ring, no music",1.3))
def g(k):
    if os.path.exists(k+'.mp3'): return k,'já existe'
    t,d=S[k]
    r=subprocess.run(['curl','-sS','--retry','4','--retry-delay','3','--retry-all-errors','-f','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6)),'-o',k+'.tmp'],capture_output=True,text=True)
    if r.returncode: return k,'ERRO '+r.stderr[-120:]
    os.rename(k+'.tmp',k+'.mp3'); return k,'ok'
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,S): print(*x)

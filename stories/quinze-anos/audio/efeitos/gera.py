"""Efeitos do ElevenLabs. Não gera de novo o que já existe. A chave é injetada pelo ambiente."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(
 escritorio=("1930s office room tone, a few distant typewriters clacking softly, paper rustle, no voices, no music",9),
 carimbo=("Rubber stamp pressed firmly on paper on a wooden desk, one dry thump, close, no music",0.6),
 porta=("Old wooden office door opening, handle click and short hinge creak, no music",1.2),
 pasta=("Cardboard folder full of papers slapped into someone's hands, one close dry slap with paper rustle, no music",0.7),
 cadeiramadeira=("Wooden chair dragged briefly on tile floor and a person sitting down, creak, close, dry, no music",1.1),
 mesacai=("Heavy wooden desk set down on a tile floor, one solid low thud with a small rattle, no music",1.0),
 cracha=("Small metal badge clip snapping onto fabric, one bright click, close, dry, no music",0.5),
 velas=("Small group of office coworkers cheering a short wordless hooray with a few claps, indoors, no music",1.8),
 carrinho=("Metal coffee trolley rolling on tile floor, small wheels, cups rattling softly, no music",2.5),
 conserta=("Typewriter being repaired with a screwdriver, small metallic ratchet clicks then carriage return bell ding, close, no music",1.4),
 papel=("Single sheet of paper picked up from the floor, quick crisp rustle, close, dry, no music",0.6),
 resmunga=("Angry man grumbling wordlessly, short comic mumble, no real words, indoors, no music",1.2),
 gaveta=("Metal filing cabinet drawer pulled open, rolling rails and clunk stop, close, dry, no music",0.9),
 gavetas=("Many metal filing cabinet drawers pulled open quickly one after another, clunks, close, no music",1.6),
 chavevelha=("Large old iron key pulled from a pocket, soft cloth and one heavy metallic jingle, close, dry, no music",0.9),
 chuvadentro=("Steady rain heard from inside an old building, soft on windows, no thunder, no music",9),
 chuvafora=("Steady rain on a stone sidewalk, outdoors, puddles dripping, no thunder, no music",5),
 relogio=("Old wall clock ticking slowly in a silent small room, no music",3.5))
def g(k):
    if os.path.exists(k+'.mp3'): return k,'já existe'
    t,d=S[k]
    r=subprocess.run(['curl','-sS','--retry','4','--retry-delay','3','--retry-all-errors','-f','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6)),'-o',k+'.tmp'],capture_output=True,text=True)
    if r.returncode: return k,'ERRO '+r.stderr[-120:]
    os.rename(k+'.tmp',k+'.mp3'); return k,'ok'
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,S): print(*x)

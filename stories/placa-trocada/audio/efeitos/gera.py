"""Efeitos do ElevenLabs. Não gera de novo o que já existe. A chave é injetada pelo ambiente."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(
 batida=("Someone knocking on a wooden door, knock knock knock, three loud hollow wooden knocks, interior close mic, half a second of silence before",2.5),
 porta=("Old wooden house door unlatching and creaking open slowly, close, dry, no music",1.5),
 portao=("Metal roll-up garage door rolling up quickly, rattling slats, stops with a clunk, close, dry, no music",2),
 motor=("Car driving at constant high speed, continuous smooth engine drone at high rpm with road and wind rush, seamless, classic car, no gear change, no music",7),
 flash=("Vintage speed camera flash: sharp shutter click and flash bulb pop, single, dry, no music",0.8),
 caixa=("Small metal mailbox lid squeaks and opens with a clank, close, dry, no music",1),
 papeis=("Many paper envelopes pouring out of a sack and landing in a big pile on a wooden porch, rustling, dry, no music",3),
 envelopes=("Paper letters dropping one after another onto a stone floor, light paper flaps, dry, no music",2.5),
 maco=("Thick stack of papers slapped down, single thud with paper rustle, close, dry, no music",0.8),
 placa=("Metal car license plate clanking and snapping into place on a bumper, two metallic clicks, close, dry, no music",1),
 passos=("Sneaky footsteps of one person walking on a concrete driveway at night, five steps, close, dry, no music",1.8),
 grilos=("Quiet suburban night ambience with crickets, soft, no wind, no music",5),
 tv=("Old CRT television switching on: click, static burst and electric hum, dry, no music",1.5),
 caneta=("Thick marker pen writing a quick signature on a metal plate, squeaky scribble, close, dry, no music",1.5),
 nota=("Single paper banknote slapped on a wooden counter, crisp, close, dry, no music",0.6),
 registradora=("Antique cash register: key press, bell ding and drawer opening, single, close, dry, no music",1.2))
def g(k):
    if os.path.exists(k+'.mp3'): return k,'já existe'
    t,d=S[k]
    r=subprocess.run(['curl','-sS','--retry','4','--retry-delay','3','--retry-all-errors','-f','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6)),'-o',k+'.tmp'],capture_output=True,text=True)
    if r.returncode: return k,'ERRO '+r.stderr[-120:]
    os.rename(k+'.tmp',k+'.mp3'); return k,'ok'
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,S): print(*x)

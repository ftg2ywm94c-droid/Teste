"""Efeitos do ElevenLabs. Não gera de novo o que já existe. A chave é injetada pelo ambiente."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(
 rua=("Quiet small town street ambience on a sunny morning, birds and very distant traffic, no voices, no music",8),
 moeda=("Single metal coin dropped into a palm full of coins, one bright clink, close, dry, no music",0.7),
 vassoura=("Straw broom sweeping a stone sidewalk, three steady strokes, close, dry, no music",2.2),
 latido=("Small friendly dog barking twice happily, close, outdoors, no music",1.2),
 cadeira=("Wooden folding chair set down on stone ground, one light wooden knock, close, dry, no music",0.7),
 cabine=("Small wooden booth dropped into place on a sidewalk, solid wooden thud with rattle, no music",1.0),
 cancela=("Mechanical parking barrier arm swinging and stopping with a clunk, motor hum, no music",1.8),
 respira=("Small crowd of people gasping softly and holding their breath, wordless, outdoors, short, no music",1.3),
 vento=("Lonely light wind blowing a paper along an empty sidewalk, soft rustle, no music",4),
 buzinaco=("Traffic jam of many vintage cars honking impatiently at once, different horn pitches, outdoors, no music",4),
 telefone=("Old rotary bell telephone ringing once, indoors, close, dry, no music",1.4),
 gancho=("Old telephone handset picked up from its cradle, click, close, dry, no music",0.6),
 mar=("Gentle ocean waves on a crowded beach, distant wordless happy crowd, seagull far away, no music",9),
 abre=("Wooden folding chair unfolded and set down in sand, wooden creak and clack, close, dry, no music",0.9),
 finca=("Wooden sign post stuck firmly into sand with one thud, close, dry, no music",0.7),
 escreve=("Pencil writing a short receipt on paper then paper torn off a small pad, close, dry, no music",1.4))
def g(k):
    if os.path.exists(k+'.mp3'): return k,'já existe'
    t,d=S[k]
    r=subprocess.run(['curl','-sS','--retry','4','--retry-delay','3','--retry-all-errors','-f','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6)),'-o',k+'.tmp'],capture_output=True,text=True)
    if r.returncode: return k,'ERRO '+r.stderr[-120:]
    os.rename(k+'.tmp',k+'.mp3'); return k,'ok'
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,S): print(*x)

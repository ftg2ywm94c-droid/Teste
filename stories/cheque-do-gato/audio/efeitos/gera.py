"""Efeitos do ElevenLabs. Não gera de novo o que já existe. A chave é injetada pelo ambiente."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(
 talheres=("Cutlery and plates clinking at a busy small restaurant lunch, soft chatter far away, no music",4),
 caneta=("Fountain pen scribbling quickly on paper on a table, close, dry, no music",3.5),
 chequepuxa=("Single sheet of paper slid across a tablecloth and picked up, close, dry, no music",0.9),
 moldurapend=("Wooden picture frame hung on a nail on a wood wall, one small knock and settle, close, dry, no music",0.7),
 trovao=("Huge thunder crack followed by a deep rolling rumble, storm, no music",4.5),
 chuva=("Heavy steady rain falling on a stone street and rooftops, no thunder, no music",10),
 telhado=("Wooden roof creaking then ripped off a building by strong wind, planks cracking and big whoosh, no music",2.8),
 vidro=("Picture frame smashed, glass shattering and wood pieces falling on stone, close, no music",1.4),
 corrida=("One person running fast on a wet stone sidewalk with splashing footsteps, close, no music",3),
 multidao=("Restless crowd queue murmuring angrily in the rain, wordless, outdoors, no music",7),
 carro=("Vintage convertible car arriving on a wet road and braking to a stop, engine purr, no music",2.5),
 partida=("Vintage car accelerating away, engine fading into the distance, no music",2.5),
 talao=("Small paper chequebook pulled from a pocket and flipped open, close, dry, no music",0.9))
def g(k):
    if os.path.exists(k+'.mp3'): return k,'já existe'
    t,d=S[k]
    r=subprocess.run(['curl','-sS','--retry','4','--retry-delay','3','--retry-all-errors','-f','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6)),'-o',k+'.tmp'],capture_output=True,text=True)
    if r.returncode: return k,'ERRO '+r.stderr[-120:]
    os.rename(k+'.tmp',k+'.mp3'); return k,'ok'
with ThreadPoolExecutor(3) as p:
    for x in p.map(g,S): print(*x)

"""Voz fixa do E se? (Luciano, multilingual_v2, velocidade 1.0) com tempos por palavra. Não gera de novo se já existe. Chave injetada pelo ambiente."""
import json,base64,subprocess,os,sys
if os.path.exists('audio/voice.mp3'): sys.exit('voz já existe')
t=' '.join(open('script.txt').read().split())
r=subprocess.run(['curl','-sS','-f','-X','POST','https://api.elevenlabs.io/v1/text-to-speech/FOhTvAmqIK234DPck9zT/with-timestamps?output_format=mp3_44100_128','-H','xi-api-key: dummy','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,model_id='eleven_multilingual_v2',voice_settings=dict(speed=1.0)))],capture_output=True,text=True)
if r.returncode: sys.exit(r.stderr)
j=json.loads(r.stdout); open('audio/voice.mp3','wb').write(base64.b64decode(j['audio_base64'])); a=j['alignment']
W=[];c=None
for ch,s,e in zip(a['characters'],a['character_start_times_seconds'],a['character_end_times_seconds']):
    if ch.isspace(): c=None; continue
    if c is None: c=dict(w='',s=s,e=e); W.append(c)
    c['w']+=ch; c['e']=e
json.dump(W,open('audio/words.json','w'),ensure_ascii=False,indent=0)

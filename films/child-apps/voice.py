# Speaks script.json and works out the timeline.  python voice.py -> voice.wav, timeline.json
import json,os,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=json.load(open('script.json')); v=S['voice']
np.savez('voices.npz',**{v:np.fromfile(f'{v}.bin',np.float32).reshape(-1,1,256)})
PACE=S.get('pace',1)   # the whole film is written at pace 1 and played this much faster
k=Kokoro('model.onnx','voices.npz'); SR=24000; t=0; parts=[]; out=[]
for s in S['scenes']:
    sc={'id':s['id'],'title':s.get('title'),'start':round(t,3),'lines':[]}; t+=s['lead']
    for l in s['lines']:
        if isinstance(l,dict): text,gap=l['text'],l.get('gap',.3); t=sc['start']+l['bar']*S['bar']+.06   # starts on that bar of the scene
        else: text,gap=(l if isinstance(l,list) else (l,0.3))
        a,_=k.create(text,voice=v,speed=S['speed'],lang='en-us')
        i=np.where(np.abs(a)>0.008)[0]; a=a[max(0,i[0]-400):i[-1]+1800].copy(); a[-900:]*=np.linspace(1,0,900)
        d=len(a)/SR
        parts.append((t,a)); sc['lines'].append({'text':text,'t':round(t,3),'d':round(d,3)}); t+=d+gap
    said=sc['lines'][-1]; said=said['t']+said['d']; t=sc['start']+s['bars']*S['bar']; assert said<t-.3,(s['id'],said,t); sc['end']=round(t,3); out.append(sc)
m=np.zeros(int((t+.1)*SR),np.float32)
for at,a in parts: i=int(at*SR); m[i:i+len(a)]+=a
sf.write('voice1.wav',m,SR); subprocess.run(['ffmpeg','-v','error','-y','-i','voice1.wav','-af',f'atempo={PACE}','voice.wav'],check=True);  # faster, same pitch: clearer than asking the voice to hurry
json.dump({'dur':round(t,3),'pace':PACE,'scenes':out},open('timeline.json','w'),indent=1)
for s in out: print(s['id'],s['start'],s['end'],[(l['t'],l['d']) for l in s['lines']])

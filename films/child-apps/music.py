# Mixes the score (score.py), the app sounds and the voice.  python music.py -> mix.wav
import json,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000; TL=json.load(open('timeline.json')); CUTS=json.load(open('cuts.json')); PACE=TL.get('pace',1); D=TL['dur']/PACE; N=int(D*SR); rng=np.random.default_rng(4); AT={s['id']:s['start'] for s in TL['scenes']}; LN={s['id']:[l['t'] for l in s['lines']] for s in TL['scenes']}
hz=lambda m:440*2**((m-69)/12); F=lambda k,f,x:sosfilt(butter(2,f,k,fs=SR,output='sos'),x,axis=0); rms=lambda x:np.sqrt((x**2).mean()); db=lambda x:10**(x/20)
def add(b,t,x,g=1,p=0):
    i=int(t/PACE*SR)
    if i>=N or i<0: return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*np.cos((p+1)*np.pi/4)*1.2; b[i:i+len(x),1]+=x*g*np.sin((p+1)*np.pi/4)*1.2
# --- the orchestra: (level in dB, place from left to right, how much hall, how far it steps back for the voice)
MIX=dict(guitar=(-5,-.35,.15,3),steel=(-8,.4,.15,3),pizz=(-6,-.2,.3,3),spic=(-9,-.15,.25,3),strings=(-4,-.1,.5,5),slow=(-7,0,.5,3),cello=(-2,.25,.4,5),bass=(-4,0,.05,2),horn=(0,-.3,.6,6),flute=(-1,.25,.45,6),picc=(-5,.35,.45,6),fiddle=(-3,-.3,.35,6),clar=(-2,.2,.4,6),oboe=(-3,.25,.45,6),bassoon=(-3,.15,.3,4),mar=(-4,.25,.25,4),xyl=(-8,.35,.3,4),glock=(-13,.3,.4,5),cel=(-10,-.3,.45,4),harp=(-5,-.4,.4,3),piano=(-5,0,.35,4),trpt=(-8,.2,.5,6),brass=(-9,.1,.5,5),timp=(-6,0,.5,3),taiko=(-5,0,.5,2),choir=(-9,0,.6,3),drums=(-7,0,.2,3))
v,_=sf.read('voice.wav'); v=resample_poly(v,2,1)[:N]; v=np.pad(v,(0,N-len(v))); v=F('hp',75,v); v=v+.18*F('hp',3000,v); vr=rms(v[np.abs(v)>.01])
L=np.zeros(N)
for s in TL['scenes']:
    for l in s['lines']: L[int((l['t']/PACE-.12)*SR):int(((l['t']+l['d'])/PACE+.15)*SR)]=1
k=np.hanning(int(.45*SR)); L=np.clip(fftconvolve(L,k/k.sum(),'same'),0,1)
ir=rng.normal(size=(int(2.0*SR),2))*np.exp(-np.arange(int(2.0*SR))/SR*3.6)[:,None]; ir=F('lp',5200,F('hp',220,ir)); ir=np.vstack([np.zeros((int(.022*SR),2)),ir]); ir/=np.sqrt((ir**2).sum(0))
hall=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
mus=np.zeros((N,2)); send=np.zeros((N,2))
for name,(lv,pan,wet,duck) in MIX.items():
    f=f'stems/{name}.wav'
    if not os.path.exists(f): continue
    x,_=sf.read(f); x=x[:N]; x=np.pad(x,((0,N-len(x)),(0,0))); e=np.abs(x).max(1); act=e>np.percentile(e[e>1e-4],30); x=x*db(lv)*.1/rms(x[act])
    if name not in('bass','timp','taiko','drums'): x=F('hp',110,x)
    x=x*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414*db(-duck*L)[:,None]; mus+=x; send+=x*wet
mus+=.9*hall(send); mus=mus-.28*F('bp',[1400,3800],mus)*L[:,None]      # a little room for the words
mus*=db(-5.5*L)[:,None]; mus*=vr*.50/rms(mus); pk=vr*2.6; mus=pk*np.tanh(mus/pk)
# --- app sounds, in the key of the music (D)
fx=np.zeros((N,2)); env=lambda n,a,d:np.minimum(1,np.arange(n)/SR/a)*np.exp(-np.arange(n)/SR/d)
def bell(m,d=.9): n=int(d*2.5*SR); t=np.arange(n)/SR; f=hz(m); return env(n,.002,d*.45)*(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*9)+.12*np.sin(4*np.pi*f*t))
def mar(m): n=int(.7*SR); t=np.arange(n)/SR; f=hz(m); return env(n,.002,.16)*(np.sin(2*np.pi*f*t)+.3*np.sin(8*np.pi*f*t)*np.exp(-t*30))
n=int(.09*SR); tt=np.arange(n)/SR; popx=np.sin(2*np.pi*(420*tt+2600*tt**2))*env(n,.002,.03); tapx=np.sin(2*np.pi*(900-3000*tt)*tt)*env(n,.001,.018)
nw=int(.5*SR); w=F('bp',[500,2800],rng.normal(size=nw))*np.hanning(nw)
def buzz(f): n=int(.16*SR); t=np.arange(n)/SR; return np.sign(np.sin(2*np.pi*f*t))*env(n,.003,.07)*.5
SCEN={s['id']:s for s in TL['scenes']}; D5=[74,78,81,78,74,76,79]
for c in CUTS:
    ev=json.load(open(f"clips/{c['clip']}.json"))['ev']; sp=c.get('speed',1); tn=cnt=0; a=AT[c['scene']]+c['at']; z=min(AT[c['scene']]+c['end'],SCEN[c['scene']]['end'])
    for k,at in ev:
        T=a+(at-c['from'])/sp; tn+=k=='note'; cnt+=k=='count'
        if at<c['from'] or T>=z-.05 or at>c.get('hold',99): continue
        if k=='note': add(fx,T,bell(D5[tn-1],.5),.16); add(fx,T,mar(D5[tn-1]-12),.3)
        elif k=='count': add(fx,T,mar(74+[0,2,4,7][(cnt-1)%4]),.25)
        elif k in('right','reveal'): add(fx,T,tapx,.15); [add(fx,T+.08+j*.1,bell(m,.5),.10) for j,m in enumerate([81,86])]
        elif k=='open': [add(fx,T+.1+j*.08,bell(m,.7),.11,j*.1) for j,m in enumerate([74,78,81,86,90])]
        elif k=='miss': add(fx,T,tapx,.15); add(fx,T+.1,mar(69),.16); add(fx,T+.26,mar(66),.14)
        elif k not in('recount','draw'): add(fx,T,tapx,.22)
for s in TL['scenes'][1:]: add(fx,s['start']-.12,w,.10); add(fx,s['start']+.1,popx,.3)
for k in range(5): add(fx,.18+k*.34,popx,.45,-.3+k*.15); add(fx,.2+k*.34,buzz([392,330,440,294,494][k]),.09,-.3+k*.15); add(fx,.27+k*.34,buzz([494,415,554,370,622][k]),.07,-.3+k*.15)   # the ads
o=LN['open']; e=AT['end']; add(fx,o[1]-.3,w,.22); add(fx,o[1]+.1,mar(62),.2); add(fx,o[1]+1.0,mar(61),.2); add(fx,o[2]-.2,w,.2)
for k in range(10): add(fx,o[3]-.02+k*.085,mar(74+[0,2,4,7,9,12,14,16,19,24][k]),.10,-.4+k*.09)
for s,at in(('s1',5.1),('s1',7.1),('s2',5.09),('s3',1.88),('s4',7.5),('s5',13.76),('s6',5.1),('s7',2.02)): add(fx,AT[s]+at,popx,.35)
for k in range(8): add(fx,AT['s5']+9.66+k*.42,popx,.16)
add(fx,AT['s5']+14.66,mar(66),.12); [add(fx,AT['s5']+16.66+j*.1,bell(m,.5),.09) for j,m in enumerate([81,86])]
for k in range(6): add(fx,AT['s6']+8.45+k*.17,mar(69+2*k),.13)
for k in range(1,6): add(fx,AT['s7']+3.95+k*.5,mar([0,74,76,78,81,86][k]),.16)
add(fx,LN['end'][0]+.1,w,.3); add(fx,LN['end'][1]+.65,w,.2)
for k in range(10): add(fx,LN['end'][2]+k*.06,popx,.1,-.5+k*.1)
add(fx,LN['end'][4]-.1,popx,.4)
for k in range(14): add(fx,LN['end'][3]-.55+k*.11,tapx,.14)
fx=fx+.18*hall(fx)
mix=v[:,None]+mus+fx*vr*3.0*(1-.35*L)[:,None]; q=int(1.2*SR); mix[-q:]*=np.linspace(1,0,q)[:,None]**1.5
m2=mus; print('voice over music, dB:',round(20*np.log10(vr/rms(m2[L>.9])),1),'| per scene between words:',{s['id']:round(20*np.log10(rms(m2[int(s['start']/PACE*SR):int(s['end']/PACE*SR)])/vr),1) for s in TL['scenes']})
sf.write('mus.wav',mus/np.abs(mus).max()*.8,SR); sf.write('mix0.wav',mix/np.abs(mix).max()*.9,SR)

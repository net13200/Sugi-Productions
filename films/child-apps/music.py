# Music, app sounds and the mix.  python music.py -> mix.wav
import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000; TL=json.load(open('timeline.json')); CUTS=json.load(open('cuts.json')); D=TL['dur']; N=int(D*SR); rng=np.random.default_rng(4)
hz=lambda m:440*2**((m-69)/12)
def add(b,t,x,g=1,p=0):
    i=int(t*SR)
    if i>=N or i<0: return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*np.cos((p+1)*np.pi/4)*1.2; b[i:i+len(x),1]+=x*g*np.sin((p+1)*np.pi/4)*1.2
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def pluck(m,d=1.1):            # nylon-string ukulele (Karplus-Strong)
    f=hz(m); P=int(SR/f-.5); n=int(d*SR); x=rng.uniform(-1,1,P); x=(x+np.roll(x,1)+np.roll(x,2))/3; out=np.empty(n); 
    for k in range(0,n,P): out[k:k+P]=x[:min(P,n-k)]; x=.996*(.5*x+.5*np.roll(x,1))
    return out*np.minimum(1,np.arange(n)/60)*np.minimum(1,(n-np.arange(n))/3000)
def bell(m,d=.9): n=int(d*2.5*SR); t=np.arange(n)/SR; f=hz(m); return env(n,.002,d*.45)*(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*9)+.12*np.sin(2*np.pi*2*f*t))
def mar(m): n=int(.7*SR); t=np.arange(n)/SR; f=hz(m); return env(n,.002,.16)*(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*4*f*t)*np.exp(-t*30))
def bass(m): n=int(.9*SR); t=np.arange(n)/SR; f=hz(m); return env(n,.008,.35)*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))
def shake(d=.05): n=int(.12*SR); return sosfilt(butter(2,6000,'hp',fs=SR,output='sos'),rng.normal(size=n))*env(n,.01,d)
def pad(ch,d): n=int(d*SR); t=np.arange(n)/SR; e=np.minimum(1,t/.8)*np.minimum(1,(d-t)/.8); return sum(np.sin(2*np.pi*hz(m)*t*(1+q))*(.5) for m in ch for q in(-.0015,.0015))*e/len(ch)
C={'C':(48,[60,64,67,72]),'G':(43,[59,62,67,71]),'Am':(45,[60,64,69,72]),'F':(41,[60,65,69,72]),'Dm':(50,[62,65,69,74])}
A=['C','G','Am','F','C','G','F','G']; B=['F','C','Dm','G','F','C','G','G']
mel=[[76,0,79,0,81,79,76,0],[74,0,79,0,74,71,0,0],[72,0,76,0,81,0,79,76],[77,0,76,0,72,0,0,0],[76,79,84,0,79,0,76,0],[74,0,71,0,79,0,0,0],[77,0,81,0,84,81,77,0],[79,0,0,0,74,0,0,0]]
bt=60/104; bar=4*bt; mus=np.zeros((N,2)); endt=TL['scenes'][-1]['lines'][-1]['t']+1.5
nb=int(endt/bar)
for b in range(nb):
    t=b*bar; sec=(b//8)%4; ch=(B if sec==2 else A)[b%8]; lo,no=C[ch]
    for e,k in enumerate([0,2,1,3,0,2,3,1]): add(mus,t+e*bt/2+(.012 if e%2 else 0),pluck(no[k]),.30 if e%4==0 else .22,-.35)
    add(mus,t,bass(lo),.34); add(mus,t+bt*2.5,bass(lo+(7 if ch!='G' else 12)),.22)
    add(mus,t,pad([m-12 for m in no[:3]],bar+.8),.10)
    if b>=4:
        for e in range(8): add(mus,t+e*bt/2,shake(.02 if e%2==0 else .035),.05 if e%2==0 else .09,.4)
    if sec!=3 and b>=2:
        for e,m in enumerate(mel[b%8]):
            if m: 
                if sec==2: m={'F':77,'C':76,'Dm':74,'G':74}[ch]+[0,0,3 if ch in('Dm',) else 4,0,7,0,0,0][e] if e in(0,2,4) else 0
                if m: add(mus,t+e*bt/2,(mar(m) if sec!=1 else bell(m,.5)),.15 if sec!=1 else .07,.3)
t=nb*bar                                                # last chord under the logo
for k,m in enumerate([48,55,60,64,67,72,76,84]): add(mus,t+k*.07,pluck(m,3.0),.3,-.3+k*.08)
for k,m in enumerate([72,76,79,84,88]): add(mus,109.35+k*.09,bell(m,1.5),.10,.3)
add(mus,t,pad([48,55,60,64],min(5,D-t)),.16)
# app sounds
fx=np.zeros((N,2)); n=int(.09*SR); tt=np.arange(n)/SR
popx=np.sin(2*np.pi*(420*tt+2600*tt**2))*env(n,.002,.03); tapx=np.sin(2*np.pi*(900-3000*tt)*tt)*env(n,.001,.018)
nw=int(.5*SR); w=sosfilt(butter(2,[500,2800],'bp',fs=SR,output='sos'),rng.normal(size=nw))*np.hanning(nw)
CDE=[72,76,79,76,72,74,77]; cnt=0; tn=0
for c in CUTS:
    ev=json.load(open(f"clips/{c['clip']}.json"))['ev']; sp=c.get('speed',1); tn=0; cnt=0
    for k,at in ev:
        T=c['at']+(at-c['from'])/sp
        if k=='note': tn+=1
        if k=='count': cnt+=1
        if at<c['from'] or T>=c['end']-.05 or at>c.get('hold',99): continue
        if k=='note': add(fx,T,pluck(CDE[tn-1],1),.5); add(fx,T,bell(CDE[tn-1],.3),.10)
        elif k=='count': add(fx,T,mar(72+[0,2,4,5][(cnt-1)%4]),.25)
        elif k in('right','reveal'): add(fx,T,tapx,.15); [add(fx,T+.08+j*.1,bell(m,.5),.10) for j,m in enumerate([79,86])]
        elif k=='open': [add(fx,T+.1+j*.08,bell(m,.7),.11,j*.1) for j,m in enumerate([72,76,79,84,88])]
        elif k=='miss': add(fx,T,tapx,.15); add(fx,T+.1,mar(64),.16); add(fx,T+.26,mar(62),.14)
        elif k!='recount' and k!='draw': add(fx,T,tapx,.22)
for k in range(4): add(fx,31.35+1.3+k*.75,mar(67+2*k),0)
for s in TL['scenes'][1:]: add(fx,s['start']-.12,w,.10); add(fx,s['start']+.1,popx,.3)
for k in range(10): add(fx,8.85+k*.085,mar(72+[0,2,4,7,9,12,14,16,19,24][k]),.12,-.4+k*.09)
for at in(17.3,19.3,28.0,40.3,57.0,77.0,87.0,95.4): add(fx,at,popx,.35)
for k in range(8): add(fx,72.9+k*.42,popx,.16)
add(fx,77.9,mar(64),.12); [add(fx,79.9+j*.1,bell(m,.5),.09) for j,m in enumerate([79,86])]
for k in range(6): add(fx,90.35+k*.17,mar(67+2*k),.13)
for k in range(1,6): add(fx,97.35+k*.5,mar([0,72,74,76,79,84][k]),.16)
# a small bright room
ir=rng.normal(size=(int(1.1*SR),2))*np.exp(-np.arange(int(1.1*SR))/SR*6)[:,None]; ir/=np.sqrt((ir**2).sum(0))
room=lambda x,g:x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
mus=room(sosfilt(butter(2,70,'hp',fs=SR,output='sos'),mus,axis=0),.22); fx=room(fx,.18)
v,_=sf.read('voice.wav'); v=resample_poly(v,2,1)[:N]; v=np.pad(v,(0,N-len(v))); v=sosfilt(butter(2,75,'hp',fs=SR,output='sos'),v)
v=v+.18*sosfilt(butter(2,3000,'hp',fs=SR,output='sos'),v)
L=np.zeros(N)
for s in TL['scenes']:
    for l in s['lines']: L[int((l['t']-.12)*SR):int((l['t']+l['d']+.15)*SR)]=1
k=np.hanning(int(.5*SR)); L=fftconvolve(L,k/k.sum(),'same')
rms=lambda x:np.sqrt((x**2).mean()); act=np.abs(v)>.01; vr=rms(v[act]); 
mus*=vr*.42/rms(mus); mix=v[:,None]*1.0+mus*(1-.60*L)[:,None]+fx*vr*3.2*(1-.35*L)[:,None]
mix[-int(1.0*SR):]*=np.linspace(1,0,int(1.0*SR))[:,None]**1.5
print('voice/music dB under speech',20*np.log10(vr/rms((mus*(1-.6*L)[:,None])[L>.9]))); sf.write('mix0.wav',mix/np.abs(mix).max()*.9,SR)

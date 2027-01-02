# The score: one theme that sets out, wanders through the seven steps and comes home.  Writes stems/NAME.wav
# Instruments: FluidR3 GM samples (MIT licence) played by FluidSynth (apt install fluidsynth fluid-soundfont-gm).
import json,os,random,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import mido
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; TL=json.load(open('timeline.json')); B=60/128; BAR=4*B; random.seed(5)
AT={s['id']:s['start'] for s in TL['scenes']}; LEN={s['id']:round((s['end']-s['start'])/BAR) for s in TL['scenes']}
NN=dict(zip('C C# D Eb E F F# G G# A Bb B'.split(),range(12))); P=lambda s:NN[s[:-1]]+12*(int(s[-1])+1)
GM=dict(guitar=24,steel=25,pizz=45,spic=48,strings=48,slow=49,cello=42,bass=32,horn=60,flute=73,picc=72,fiddle=40,clar=71,oboe=68,bassoon=70,mar=12,xyl=13,glock=9,cel=8,harp=46,piano=0,trpt=56,brass=61,timp=47,taiko=116,choir=52)
ev={k:[] for k in [*GM,'drums']}
CH={'D':'D3 A3 D4 F#4 A4','G':'G2 D3 B3 D4 G4','Bm':'B2 F#3 B3 D4 F#4','A':'A2 E3 A3 C#4 E4','C':'C3 G3 C4 E4 G4','Em':'E2 B2 G3 B3 E4','F#m':'F#2 C#3 A3 C#4 F#4','F#':'F#2 C#3 F#3 A#3 C#4'.replace('A#','Bb'),'D/F#':'F#2 D3 A3 D4 F#4','E':'E2 B2 G#3 B3 E4'}
V=lambda c:[P(x) for x in CH[c].split()]
def note(k,p,t,d,v): p=P(p) if isinstance(p,str) else p; t=max(0,t+random.gauss(0,.005)); ev[k]+=[(t,1,p,int(max(1,min(127,v+random.gauss(0,4))))),(t+d,0,p,0)]
def line(k,mel,t,v,up=0,leg=1.02):
    for p,d in zip(mel.split()[::2],mel.split()[1::2]):
        d=float(d)
        if p!='-': note(k,P(p)+up,t,d*B*leg,v+(5 if d>=1.5 else 0))
        t+=d*B
def each(sc,chords,f,first=0):          # f(chord, start of the bar, number of the bar)
    for i,c in enumerate(chords.split()):
        if c!='-': f(c,AT[sc]+(first+i)*BAR,i)
def hold(k,v,idx=(1,2,3,4),oct=0): return lambda c,t,i:[note(k,V(c)[j]+oct,t,BAR*1.04,v) for j in idx]
def pick(v,pat=(0,2,3,4,2,3,4,3),k='guitar'): return lambda c,t,i:[note(k,V(c)[j],t+e*B/2,.9,v+(12 if e in(0,3,6) else 0)) for e,j in enumerate(pat)]
def strum(v,k='steel'):                # D . d u . u d u
    def f(c,t,i):
        for e,a in ((0,1),(1,.55),(1.5,.7),(2.5,.75),(3,.9),(3.5,.6)):
            n=V(c) if e in(0,3) else V(c)[2:]; n=n if e in(0,1,3) else n[::-1]
            for q,p in enumerate(n): note(k,p,t+e*B+q*.011,.5,v*a)
    return f
def gallop(v,k='spic',up=0): return lambda c,t,i:[note(k,V(c)[0 if e%4!=2 else 1]+12+up,t+e*B/2,.13,v*(1,.6,.75,.6)[e%4]) for e in range(8)]
def low(v,k='bass'): return lambda c,t,i:[note(k,V(c)[0]-(12 if V(c)[0]>=45 else 0),t,B*1.4,v),note(k,V(c)[1]-12,t+1.5*B,B*.45,v-16),note(k,V(c)[0]-(12 if V(c)[0]>=45 else 0),t+2*B,B*1.3,v-6),note(k,V(c)[1]-12,t+3.5*B,B*.45,v-12)]
DR=dict(kick=36,snare=38,tamb=54,shk=70,wood=76,woodl=77,bongo=60,bongl=61,conga=63,congl=64,cym=49,ride=51,tri=81,tomh=48,tomm=45,toml=41,clap=39,splash=55)
def drums(pat,v): return lambda c,t,i:[note('drums',DR[n],t+e*B,.2,v*a) for n,hits in pat.items() for e,a in hits]
TRAIL=dict(shk=[(x/2,.75 if x%2 else .45) for x in range(8)],conga=[(1.5,.6),(3,.55),(3.5,.75)],congl=[(0,.9),(2.5,.7)])
RIDE=dict(shk=[(x/2,.7 if x%2 else .5) for x in range(8)],tamb=[(1,.55),(3,.65)],conga=[(.5,.45),(1.5,.7),(3,.6),(3.5,.8)],congl=[(0,1),(2,.8),(2.5,.7)],kick=[(0,.8),(2,.6)])
PLAY=dict(wood=[(0,.6),(1.5,.55),(3,.6)],woodl=[(1,.45),(2.5,.5)],tri=[(2,.4)],shk=[(x/2,.5) for x in range(8)])
def many(*f): return lambda c,t,i:[g(c,t,i) for g in f]
def swell(t0,bars,v,k='drums'):        # a cymbal that grows into the next scene
    n=int(bars*16)
    for e in range(n): note('drums',49 if e%4==0 else 59,t0+e*BAR/16,.3,8+v*(e/n)**2)
def boom(t,v): note('taiko','D2',t,2,v); note('timp','D2',t,1.5,v); note('drums',49,t,2.5,v*.72)
def up(k,ps,t,v,st=.25): [note(k,p,t+i*st*B,.8,v+i*2) for i,p in enumerate(ps.split())]

# The theme: it sets out with a climb, looks around from the top, and goes on.
T1='D5 1.5 E5 .5 F#5 1 A5 1 B5 1.5 A5 .5 G5 1 D5 1 F#5 1.5 G5 .5 F#5 1 D5 1 E5 3 - 1'          # D G Bm A
T2='D5 1.5 E5 .5 F#5 1 A5 1 B5 1.5 C#6 .5 D6 2 C6 1.5 B5 .5 A5 1 G5 1 A5 3 - 1'                # D G C A
if __name__=='__main__':
    t=AT['open']                        # a sneaky little march for the ads, then the sky opens
    each('open','Bm Bm F#',lambda c,t,i:[note('pizz',V(c)[j],t+e*B,.25,v) for e,j,v in ((0,0,84),(1,3,62),(1,2,58),(2,1,76),(3,3,62),(3,2,58))])
    line('bassoon','B2 .5 - .5 D3 .5 C#3 .5 B2 .5 - .5 F#2 1 B2 .5 - .5 D3 .5 E3 .5 F#3 .5 G3 .5 F#3 1 Bb2 .5 - .5 C#3 .5 E3 .5 F#3 1 - 1',t,88,leg=.7)
    line('xyl','- 1.5 F#5 .25 G5 .25 F#5 1 - 1 - 1.5 B5 .25 Bb5 .25 B5 1 - 1',t,58,leg=.5)
    each('open','Bm Bm',drums(dict(wood=[(0,.6),(2,.6)],woodl=[(1,.5),(3,.5)]),70))
    each('open','G A',many(hold('slow',58),pick(54,k='harp')),3); up('harp','D4 E4 F#4 A4 B4 D5 E5 F#5 A5 B5',t+3*BAR-.9,56)
    line('flute','B4 1 D5 1 G5 2 A5 1 E5 1 C#5 1 E5 1',t+3*BAR,72); swell(t+4*BAR,1,62); each('open','- A',gallop(58),3)
    t5=t+5*BAR; boom(t5,104); each('open','D G',many(hold('strings',66),strum(66),low(88),gallop(58),drums(RIDE,82)),5)
    line('horn',' '.join(T1.split()[:16]),t5,104,-12); line('glock',' '.join(T1.split()[:16]),t5,46,12); up('picc','D6 E6 F#6 A6',t5+1.75*BAR,52)
    # 1: setting out, flute and guitar
    t=AT['s1']; C='D G Bm A G A'; each('s1',C,many(pick(68),low(78),drums(TRAIL,70))); each('s1','- - D G G A'.replace('- - D G','- - Bm A'),hold('slow',40,(2,3,4)))
    line('flute',T1+' B4 1 D5 1 G5 1.5 F#5 .5 E5 2 C#5 1 E5 1',t,84); line('pizz','- 8 - 2 D4 1 F#4 1 - 2 C#4 1 E4 1 G4 .5 B4 .5 D5 1 - 2 A4 .5 C#5 .5 E5 1 - 2',t,66,leg=.4)
    # 2: gentle, clarinet over the harp
    t=AT['s2']; C='G D Em Bm G D C A'; each('s2',C,many(pick(60,(0,1,2,3,4,3,2,1),'harp'),hold('slow',50,(1,2,3))))
    each('s2',C,lambda c,t,i:note('cello',V(c)[0],t,BAR*1.02,64)); each('s2','- - - - G D C A',many(drums(dict(shk=TRAIL['shk'],tri=[(0,.4)]),56),low(60)))
    line('clar','B4 1.5 D5 .5 G5 2 F#5 2 A4 2 G4 1 B4 1 E5 1.5 D5 .5 D5 3 - 1 B4 1.5 D5 .5 G5 1 B5 1 A5 2 F#5 2 G5 1.5 E5 .5 C5 2 E5 3 - 1',t,82)
    line('cel','- 7 A5 .5 D6 .5 - 7 F#5 .5 B5 .5 - 7 F#5 .5 A5 .5 - 6 C#6 .5 E6 .5 A6 1',t,50)
    # 3: play, marimba and piccolo
    t=AT['s3']; C='Bm G D/F# A G A'; each('s3',C,many(pick(70,(0,3,2,4,1,3,2,4),'mar'),low(80,'pizz'),low(56),drums(PLAY,78)))
    line('picc','B4 1 D5 1 F#5 1.5 E5 .5 D5 1 G5 1 B5 2 A5 .5 G5 .5 F#5 1 D5 1 F#5 1 E5 1 F#5 1 E5 2 G5 .5 A5 .5 B5 .5 C#6 .5 D6 2 C#6 1 B5 1 A5 2',t,76,0,.8)
    line('bassoon','- 4 - 2 B2 .5 D3 .5 G3 1 - 4 - 2 A2 .5 C#3 .5 E3 1 - 2 G3 .5 F#3 .5 E3 1',t,76,leg=.6); line('xyl','- 16 G5 .5 A5 .5 B5 .5 C#6 .5 D6 2',t,44,leg=.4)
    # 4: together, a fiddle and a flute in thirds
    t=AT['s4']; C='D G Bm A D C A'; each('s4',C,many(strum(58),low(80),drums(RIDE,66)))
    M=T1+' D5 1.5 E5 .5 F#5 1 A5 1 G5 1.5 E5 .5 C5 1 G5 1 E5 3 - 1'; line('fiddle',M,t,78); line('flute','F#5 1.5 G5 .5 A5 1 D6 1 D6 1.5 C#6 .5 B5 1 B5 1 D6 1.5 E6 .5 D6 1 B5 1 C#6 3 - 1 F#5 1.5 G5 .5 A5 1 D6 1 E6 1.5 C6 .5 G5 1 C6 1 C#6 3 - 1',t,66)
    # 5: the voice: everything makes room, then walks on
    t=AT['s5']; C='Bm G D A Bm G D/F# G C A'; each('s5',C,many(hold('slow',52,(1,2,3,4)),pick(46,(0,2,3,4,3,2,3,2),'piano')))
    line('cello','F#3 3 E3 1 D3 4 F#3 3 D3 1 E3 4 F#3 1.5 G3 .5 A3 1 B3 1 G3 3 D3 1 A3 3 F#3 1 B3 2 D4 2 C4 2 G3 2 A3 4',t,82)
    line('oboe','- 16 D5 1.5 E5 .5 F#5 2 B4 1.5 D5 .5 G5 2 F#5 2 D5 2 G5 1.5 A5 .5 B5 2 C6 1.5 B5 .5 A5 1 G5 1 A5 3 - 1',t,68)
    each('s5','Bm G D/F# G C A',many(low(66),drums(TRAIL,58)),4); line('cel','- 14 E5 .5 A5 .5 C#6 1',t,46)
    # 6: the climb: every bar one step higher
    t=AT['s6']; C='Em F#m G A Bm C'
    for i,c in enumerate(C.split()):
        a=t+i*BAR; x=i*5; gallop(40+x*1.5)(c,a,i); hold('strings',32+x*1.3)(c,a,i); low(74+i*2)(c,a,i); drums(RIDE,58+i*5)(c,a,i); note('timp',V(c)[0] if V(c)[0]<50 else V(c)[0]-12,a,.9,64+x); note('timp',V(c)[0] if V(c)[0]<50 else V(c)[0]-12,a+3*B,.5,50+x)
    line('horn','- 2 E4 1 G4 1 C#4 1.5 F#4 .5 A4 2 D4 1.5 G4 .5 B4 2 E4 1.5 A4 .5 C#5 2 F#4 1.5 B4 .5 D5 2 G4 1.5 C5 .5 E5 1 G5 1',t,80); swell(t+5*BAR,1,70)
    # 7: the whole theme, everybody
    t=AT['s7']; boom(t,106); C='D G C A D'; each('s7',C,many(hold('strings',70),strum(66),low(92),gallop(62),drums(RIDE,82),hold('brass',44,(1,2,3))))
    M=T2+' D5 1 F#5 1 A5 2'; line('horn',M,t,104,-12); line('strings',M,t,86); line('trpt',M,t,62); line('glock',M,t,42,12); line('strings','- 18 G4 1 A4 1',t,60)
    # the end: the theme alone, a question; and home
    t=AT['end']; each('end','G D Em C A',many(hold('slow',46,(1,2,3)),pick(54,(0,1,2,3,4,3,2,3),'harp')))
    line('piano','B4 1.5 D5 .5 G5 2 F#5 2 D5 2 G4 1 B4 1 E5 1.5 F#5 .5 G5 1.5 E5 .5 C5 1 E5 1 C#5 1 E5 1 A5 2',t,80); line('flute','- 12 G5 1.5 E5 .5 C5 1 E5 1 C#5 1 E5 1 A5 2',t,56); swell(t+4*BAR,1,76); each('end','A',gallop(66),4)
    t5=t+5*BAR; boom(t5,112); 
    for k,ps,v,d in (('strings','D3 A3 D4 F#4 A4 D5',84,1.95),('brass','D3 A3 D4 F#4',66,1.9),('bass','D2',90,1.8),('choir','D4 F#4 A4 D5',54,1.95),('steel','D3 A3 D4 F#4 A4',66,4)):
        for j,p in enumerate(ps.split()): note(k,p,t5+j*.012,d,v)
    line('horn','D4 1.5 E4 .5 F#4 1 A4 1 D5 5',t5,106); up('harp','D4 F#4 A4 D5 F#5 A5 D6 F#6',t5+.1,58); line('glock','- 4 A5 .5 D6 .5 F#6 .5 A6 2',t5,48)
    a=t5+BAR; hold('slow',54)('G',a,0); hold('slow',58)('D',a+BAR,0); note('bass','G1',a,1.8,70); pick(56,(0,1,2,3,4,3,2,3),'harp')('G',a,0)      # under "follow"
    for j,p in enumerate('D2 D3 A3 D4 F#4 A4 D5 F#5'.split()): note('harp',p,a+BAR+j*.07,4,58); note('slow',p,a+BAR,3.4,46) if 0<j<7 else None
    line('glock','F#5 .5 A5 .5 D6 2',a+BAR+.6,42); note('timp','D2',a+BAR,2,60)
    os.makedirs('stems',exist_ok=True)
    def render(k):
        if not ev[k]: return
        mid=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); mid.tracks.append(tr); ch=9 if k=='drums' else 0; tr.append(mido.MetaMessage('set_tempo',tempo=500000))
        if ch==0: tr.append(mido.Message('program_change',program=GM[k],channel=0))
        now=0
        for t,on,p,v in sorted(ev[k]): x=int(t/TL.get('pace',1)*1920); tr.append(mido.Message('note_on' if on else 'note_off',note=p,velocity=v,channel=ch,time=max(0,x-now))); now=max(now,x)
        mid.save(f'stems/{k}.mid'); subprocess.run(['fluidsynth','-niq','-R','0','-C','0','-g','.5','-r','48000','-F',f'stems/{k}.wav',SF,f'stems/{k}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    with ThreadPoolExecutor(4) as ex: list(ex.map(render,ev))
    print('stems',sum(bool(x) for x in ev.values()),'notes',sum(len(x) for x in ev.values())//2)

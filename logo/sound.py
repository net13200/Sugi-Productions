"""The sound of the logo: a music box and a flute, harmony that opens up, one bell for each stroke of the mark, and home.
Orchestra: FluidR3 GM samples (MIT licence) played by FluidSynth; pages, wind, fairy dust and the soft low note are synthesised."""
import random, subprocess, wave
import mido, numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
SR = 44100
NN = dict(zip(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'], range(12)))
m = lambda s: NN[s[:-1]] + 12 * (int(s[-1]) + 1)
CH = {'str': (48, 50, 100), 'slow': (49, 74, 96), 'bass': (43, 74, 88), 'horn': (60, 44, 104), 'choir': (52, 64, 108), 'ooh': (53, 58, 96), 'flute': (73, 78, 104), 'harp': (46, 36, 116), 'cel': (8, 92, 110), 'box': (10, 84, 84), 'glock': (9, 88, 74), 'timp': (47, 60, 96), 'tub': (14, 46, 66), 'oboe': (68, 52, 76), 'cello': (42, 70, 96)}

def make(P, flips, work):
    """In three: a bar is 3 beats of 0.45 s, and the moments of the picture fall on the beats."""
    random.seed(7); rng = np.random.default_rng(7); L = P['length']; n = int((L + 4) * SR); ev = []; T, S, G, H = P['pull_back'], P['strokes'], P['stroke_gap'], P['hit']; names = list(CH)
    B = (H - T) / 9; I = T - 6 * B  # one beat; the start of the music, two bars before the pull back
    ch = lambda k: (lambda i: i if i < 9 else i + 1)(names.index(k))
    def note(k, p, t, d, v): ev.extend([(t, 1, 'note_on', ch(k), m(p) if isinstance(p, str) else p, int(np.clip(v, 1, 127))), (t + d, 0, 'note_off', ch(k), m(p) if isinstance(p, str) else p, 0)])
    def chord(k, ps, t, d, v):
        for p in ps.split(): note(k, p, t + random.uniform(0, .015), d, v)
    def swell(k, t0, t1, a, b):
        for i in range(31): ev.append((t0 + (t1 - t0) * i / 30, -1, 'cc', ch(k), 11, int(a + (b - a) * (i / 30) ** 1.3)))
    def line(k, mel, t, v, up=0):  # 'note beats note beats ...'
        for p, d in zip(mel.split()[::2], mel.split()[1::2]): note(k, m(p) + up, t, float(d) * B * 1.04, v); t += float(d) * B
    def ripple(k, ps, t, v, step=.5, d=1.8):
        for i, p in enumerate(ps.split()): note(k, p, t + i * step * B, d, v + random.gauss(0, 4) + (6 if i % 2 == 0 else 0))
    def gliss(ps, t0, t1, lo, hi, v0, v1):  # the harp runs up
        run = [p for p in range(m(lo), m(hi) + 1) if p % 12 in {NN[x] for x in ps.split()}]
        for i, p in enumerate(run): u = i / len(run); note('harp', p, t0 + (t1 - t0) * u ** .85, 1.6, v0 + (v1 - v0) * u)
    # the book opens: a music box over hushed strings, D and then G with its raised fourth (C#), the colour of wonder
    for k, a, b in (('slow', 50, 92), ('ooh', 40, 84), ('bass', 50, 80), ('flute', 84, 110)): swell(k, I, T, a, b)
    chord('slow', 'D4 A4 E5', I, 3 * B, 66); chord('slow', 'D4 B4 C#5', I + 3 * B, 3 * B, 72); chord('ooh', 'A4 D5', I + B, 2 * B, 60); chord('ooh', 'B4 D5', I + 3 * B, 3 * B, 66); note('bass', 'D2', I, 3 * B, 60); note('bass', 'G2', I + 3 * B, 3 * B, 66)
    ripple('cel', 'D5 A5 E6 F#6 E6 A5', I, 74); ripple('cel', 'G5 B5 F#6 C#7 B6 F#6', I + 3 * B, 80); ripple('box', 'D6 - - F#6 - -'.replace('- ', '').replace(' -', ''), I, 56, 3); ripple('harp', 'D3 A3 D4', I, 66, 1); ripple('harp', 'G3 D4 B4', I + 3 * B, 72, 1)
    line('flute', 'A4 1 D5 1.5 E5 .5 F#5 2 A5 1', I, 82)
    gliss('Bb C D E F A', T - 1.4 * B, T - .02, 'Bb3', 'D7', 38, 92)
    # the letters: the harmony opens into B flat and C, while the tune climbs D F G A
    for k, a, b in (('str', 88, 118), ('slow', 84, 116), ('choir', 72, 116), ('horn', 82, 116), ('bass', 90, 116), ('cello', 90, 116), ('oboe', 80, 100)): swell(k, T, H, a, b)
    for t, d, lo, pad, arp, v in ((T, 3, 'Bb1 F2', 'F3 D4 F4 A4', 'Bb3 F4 A4 D5 E5 A5', 82), (T + 3 * B, 3, 'C2 G2', 'G3 E4 G4 D5', 'C4 G4 D5 E5 G5 D6', 88), (T + 6 * B, 2, 'A1 E2', 'A3 D4 E4 G4', 'A3 E4 G4 D5', 92), (T + 8 * B, .96, 'A1 E2', 'A3 C#4 E4 G4', 'E5 C#6', 96)):
        chord('bass', lo.split()[0], t, d * B, v); chord('slow', lo + ' ' + pad, t, d * B, v); chord('choir', ' '.join(pad.split()[1:]), t, d * B, v - 4); ripple('harp', arp, t, v - 2); ripple('cel', arp, t + .25 * B, v - 24); note('timp', m(lo.split()[0]) + 12, t, 1.2, v - 22)
        ripple('cello', ' '.join([lo.split()[0].replace('1', '2') if '1' in lo.split()[0] else 'C3'] * max(1, int(d * 2))), t, v - 22, .5, .2)
    tune = 'D5 2 F5 1 G5 2 E5 1 A5 2 C#6 .9'
    line('str', tune, T, 100); line('horn', tune, T, 92, -12); line('choir', tune, T, 76); line('oboe', tune, T, 62)
    # one bell for each stroke of the mark, always climbing
    for i, p in enumerate('G5 A5 B5 D6 E6 G6 A6'.split()): t = S + i * G; v = 88 + i * 3; note('cel', p, t, 2, v); note('harp', p, t, 2, v); note('glock', p, t, 2, v - 30); note('box', p, t, 2, v - 20)
    gliss('D E F# A B', H - 1.3 * B, H - .02, 'A3', 'F#7', 46, 104)
    for i in range(16): note('timp', 'A2', H - 1.2 * B + i * 1.2 * B / 16, .1, 22 + 52 * (i / 16) ** 1.5)
    # the name: D, a breath of G over it, and home
    for k in ('str', 'slow', 'choir', 'horn', 'bass', 'cello', 'oboe'): swell(k, H, H + .02, 120, 120); swell(k, H + 1.2 * B, L, 114, 46)
    E = L - H; chord('bass', 'D1 D2', H, E, 98); chord('slow', 'D2 A2 D3 A3', H, E, 98); chord('str', 'F#4 A4 D5 F#5', H, 3 * B, 100); chord('choir', 'D4 F#4 A4 D5 F#5', H, 3 * B, 104); chord('horn', 'D3 A3 D4 F#4', H, 3 * B, 92)
    chord('str', 'G4 B4 D5 G5', H + 3 * B, 1.5 * B, 84); chord('choir', 'D4 G4 B4 D5', H + 3 * B, 1.5 * B, 88); chord('str', 'F#4 A4 D5 A5', H + 4.5 * B, E - 4.5 * B, 80); chord('choir', 'D4 F#4 A4 E5', H + 4.5 * B, E - 4.5 * B, 84)
    line('str', 'D6 4.5', H, 96); line('horn', 'D5 3', H, 90); line('choir', 'D6 3', H, 78)  # the tune arrives
    note('timp', 'D2', H, 2, 100); note('timp', 'D3', H, 2, 84); note('tub', 'D5', H, 3, 74); note('glock', 'D6', H, 3, 70); note('glock', 'F#6', H, 3, 60)
    line('flute', 'F#5 2 E5 .5 F#5 .5 G5 1 F#5 .5 A5 3', H, 84, 0); ripple('harp', 'D3 A3 D4 F#4 A4 D5 G3 D4 B4', H, 88); ripple('cel', 'F#6 E6 A5 D6 F#6 A6 B6 A6 G6 F#6 A6 D7', H + .5 * B, 72)
    mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); tk = lambda t: int(round(t * 1920)); last = 0
    for k, (pr, pan, vol) in CH.items(): tr.append(mido.Message('program_change', channel=ch(k), program=pr)); [tr.append(mido.Message('control_change', channel=ch(k), control=c, value=v)) for c, v in ((7, vol), (10, pan))]
    tr.append(mido.Message('program_change', channel=9, program=48)); ev += [(H, 1, 'note_on', 9, 49, 78), (T, 1, 'note_on', 9, 49, 44)]
    for end, top in ((T, 30), (H, 46)):  # soft cymbal swells
        for i in range(24): ev.append((end - 1.1 + i * 1.08 / 24, 1, 'note_on', 9, 59 if i % 2 else 51, int(6 + top * (i / 24) ** 2)))
    for t, _, k, c, p, v in sorted(ev, key=lambda e: (tk(e[0]), e[1])): q = tk(t); tr.append(mido.Message('control_change', channel=c, control=p, value=v, time=q - last) if k == 'cc' else mido.Message(k, channel=c, note=p, velocity=v, time=q - last)); last = q
    mid.save(work / 'score.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '0.4', '-o', 'synth.polyphony=1024', '-r', str(SR), '-F', work / 'score.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', work / 'score.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(str(work / 'score.wav')); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32768.; mix = np.zeros((2, n)); k = min(n, x.shape[1]); mix[:, :k] = x[:, :k]
    fx = np.zeros((2, n)); band = lambda s, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), s)
    def put(s, t, pan, v): i = int(t * SR); s = s[:n - i]; fx[0, i:i + len(s)] += s * v * np.cos(pan * np.pi / 2); fx[1, i:i + len(s)] += s * v * np.sin(pan * np.pi / 2)
    for i, f in enumerate(flips):  # a page: air, then the slap of paper landing
        d = f['d'] + .12; u = np.arange(int(d * SR)) / SR / d; s = band(rng.normal(size=len(u)), 900 * rng.uniform(.8, 1.3), 5200 * rng.uniform(.8, 1.2)); s *= np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** 2 * (1 + .6 * np.sin(2 * np.pi * (26 + 8 * u) * u * d + i)) * .35
        q = np.arange(int(.07 * SR)) / SR; slap = band(rng.normal(size=len(q)), 500, 3800) * np.exp(-q * 75) * .9; a = int(.72 * f['d'] * SR); s[a:a + len(slap)] += slap[:len(s) - a]
        put(s, f['t'], .5 + .3 * np.sin(i * 2.1), .2 * (1 if f['t'] < T else max(.18, 1 - .75 * (f['t'] - T))))
    def wind(t0, t1, f0, f1, v):  # rushing air, rising in pitch
        N = int((t1 - t0) * SR); u = np.arange(N) / N; z = rng.normal(size=N); out = np.zeros(N)
        for j in range(8): c = f0 * (f1 / f0) ** (j / 7); out += band(z, c * .8, c * 1.25) * np.exp(-((u * 7 - j) / 1.1) ** 2)
        put(out * u ** 1.3 * np.minimum(1, (1 - u) * 14), t0, .5, v)
    wind(T - 1.1, T + .35, 250, 2200, .13); wind(H - 1.5, H + .1, 400, 5200, .13)
    for t, v in ((T, .16), (H, .30)): q = np.arange(int(1.8 * SR)) / SR; put(np.sin(2 * np.pi * (36.7 * q + 22 * (1 - np.exp(-q * 9)) / 9)) * np.exp(-q * 2.2) * np.minimum(1, q * 60), t, .5, v)
    for t0, t1, c, v in ((T - .2, T + 2.2, 26, .020), (S, H, 22, .018), (H - .1, H + 2.6, 46, .026)):  # fairy dust: tiny bells falling from high up
        for i in range(c):
            u = i / c; f = 440 * 2 ** ((rng.choice([86, 88, 90, 93, 95, 98, 100, 102]) + (12 if u < .4 else 0) - 69) / 12); q = np.arange(int(.9 * SR)) / SR
            put((np.sin(2 * np.pi * f * q) + .3 * np.sin(2 * np.pi * f * 2.76 * q) * np.exp(-q * 14)) * np.exp(-q * 6) * np.minimum(1, q * 900), t0 + (t1 - t0) * u ** 1.3 + rng.uniform(0, .05), rng.uniform(.1, .9), v * rng.uniform(.4, 1) * (1 - .5 * u))
    dry = mix * 1.0 + fx; q = np.arange(int(3.4 * SR)) / SR; ir = np.stack([sosfilt(butter(1, 5200, fs=SR, output='sos'), rng.normal(size=len(q))) * np.exp(-q * 2.0) * np.minimum(1, q * 45) for _ in 'lr']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    y = dry + .46 * np.stack([fftconvolve(dry[c], ir[c])[:n] for c in (0, 1)]); y = y[:, :int(L * SR)]; y = sosfilt(butter(2, 28, 'high', fs=SR, output='sos'), y); y *= .9 / np.percentile(np.abs(y), 99.8); y = np.tanh(y * .95) / np.tanh(1.15); y *= .93 / np.abs(y).max()
    u = np.arange(y.shape[1]) / SR; y *= np.clip((L - u) / 1.5, 0, 1) ** 1.3 * np.clip(u / .02, 0, 1)
    o = wave.open(str(work / 'sound.wav'), 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y.T * 32767).astype('<i2').tobytes()); o.close()
    lev = lambda a, b: 20 * np.log10(np.sqrt((y[:, int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9); print('loudness', ' '.join(f'{a:.1f}s:{lev(a, a + .5):.0f}dB' for a in np.arange(0, L - .4, .5)))

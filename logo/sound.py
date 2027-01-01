"""The sound of the logo: pages, a rising orchestra, one note for each stroke of the mark, and the final chord.
Orchestra: FluidR3 GM samples (MIT licence) played by FluidSynth; pages, wind and boom are synthesised."""
import random, subprocess, wave
import mido, numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
SR = 44100
NN = dict(zip(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'], range(12)))
m = lambda s: NN[s[:-1]] + 12 * (int(s[-1]) + 1)
CH = {'str': (48, 50, 100), 'trem': (44, 74, 90), 'cello': (48, 84, 96), 'bass': (43, 78, 100), 'horn': (60, 44, 112), 'brass': (61, 70, 98), 'trpt': (56, 80, 80), 'choir': (52, 64, 100), 'timp': (47, 60, 112), 'harp': (46, 36, 112), 'glock': (9, 88, 84), 'cel': (8, 92, 100), 'taiko': (116, 64, 112), 'tub': (14, 46, 90)}

def make(P, flips, work):
    random.seed(7); rng = np.random.default_rng(7); L = P['length']; n = int((L + 4) * SR); ev = []; T, S, G, H = P['pull_back'], P['strokes'], P['stroke_gap'], P['hit']; names = list(CH)
    ch = lambda k: (lambda i: i if i < 9 else i + 1)(names.index(k))
    def note(k, p, t, d, v): ev.extend([(t, 1, 'note_on', ch(k), m(p) if isinstance(p, str) else p, int(np.clip(v, 1, 127))), (t + d, 0, 'note_off', ch(k), m(p) if isinstance(p, str) else p, 0)])
    def chord(k, ps, t, d, v):
        for p in ps.split(): note(k, p, t + random.uniform(0, .008), d, v)
    def swell(k, t0, t1, a, b):
        for i in range(31): ev.append((t0 + (t1 - t0) * i / 30, -1, 'cc', ch(k), 11, int(a + (b - a) * (i / 30) ** 1.5)))
    M = (T + S) / 2
    for k in ('str', 'trem', 'cello', 'bass', 'horn', 'choir', 'brass'): swell(k, 0, .01, 50, 50)
    # the book: a low open fifth and a few bell notes
    swell('cello', .1, T, 45, 105); chord('cello', 'D3 A3', .15, T - .1, 76); note('bass', 'D2', .15, T - .1, 70); note('harp', 'D4', .2, 2, 74); note('cel', 'A5', .2, 2, 60); note('harp', 'A4', .5, 2, 66); note('cel', 'D6', .85, 2, 54)
    swell('trem', .9, T, 25, 100); chord('trem', 'D4 F4 A4', .9, T - .9, 74)
    # the pull back: Bb, G minor, A
    for t, d, lo, hi, v in ((T, M - T, 'Bb1 Bb2', 'F3 Bb3 D4 F4', 88), (M, S - M, 'G1 G2', 'G3 Bb3 D4 G4', 94), (S, H - S - .04, 'A1 A2', 'A3 C#4 E4 A4', 102)):
        chord('bass', lo, t, d, v); chord('cello', lo + ' ' + hi.split()[0], t, d, v); chord('str', hi, t, d, v); chord('choir', hi, t, d, v - 14); note('timp', m(lo.split()[1]), t, 1, v + 6); note('taiko', 43, t, 1, v + 8)
    for k in ('cello', 'bass', 'str'): swell(k, T, H, 92, 127)
    swell('choir', T, H, 60, 118); swell('horn', T, H, 90, 122)
    for p, t, d in (('D4', T + .05, .5), ('F4', T + .5, .36), ('G4', M, .5), ('Bb4', M + .5, .36), ('A4', S, .62), ('C#5', S + .62, .5)): note('horn', p, t, d, 98); note('str', m(p) + 12, t, d, 84)
    step = .2; t = T + step
    while t < S: note('cello', m('D3') if t < M else m('G2') + 12, t, .12, 78); note('taiko', 50, t, .5, 50 + 30 * (t - T) / (S - T)); t += step / 1
    for i in range(20): note('timp', 'A2', S + .35 + i * (H - S - .4) / 20, .12, 40 + 78 * (i / 20) ** 1.5)
    # one note for each stroke
    for i, p in enumerate('D5 E5 F#5 A5 B5 D6 F#6'.split()): t = S + i * G + .04; v = 88 + i * 4; note('harp', p, t, 2, v); note('cel', p, t, 2, v); note('glock', p, t, 2, v - 22)
    # the name
    chord('bass', 'D1 D2', H, 1.9, 116); chord('cello', 'D2 A2 D3', H, 1.9, 112); chord('str', 'F#4 A4 D5 F#5', H, 1.9, 112); chord('brass', 'D3 A3 D4 F#4', H, 1.5, 112); chord('horn', 'D4 A4', H, 1.8, 112); chord('choir', 'D4 F#4 A4 D5', H, 1.9, 104); chord('trpt', 'D5 A5', H, 1.2, 84)
    note('timp', 'D2', H, 2, 126); note('timp', 'D3', H, 2, 110); note('taiko', 38, H, 2, 124); note('tub', 'D5', H, 3, 90); note('glock', 'D6', H, 3, 84)
    for i, p in enumerate('A5 D6 F#6 A6'.split()): note('cel', p, H + .55 + i * .11, 2, 66 - 4 * i); note('harp', p, H + .55 + i * .11, 2, 70 - 4 * i)
    for k in ('str', 'cello', 'bass', 'brass', 'horn', 'choir'): swell(k, H, H + .02, 127, 127); swell(k, H + .5, L, 122, 62)
    mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); tk = lambda t: int(round(t * 1920)); last = 0
    for k, (pr, pan, vol) in CH.items(): tr.append(mido.Message('program_change', channel=ch(k), program=pr)); [tr.append(mido.Message('control_change', channel=ch(k), control=c, value=v)) for c, v in ((7, vol), (10, pan))]
    tr.append(mido.Message('program_change', channel=9, program=48)); ev += [(H, 1, 'note_on', 9, 49, 112), (H, 1, 'note_on', 9, 36, 110), (T, 1, 'note_on', 9, 49, 62)]
    for i in range(24): ev.append((S + .1 + i * (H - S - .12) / 24, 1, 'note_on', 9, 59 if i % 2 else 51, int(10 + 60 * (i / 24) ** 2)))
    for t, _, k, c, p, v in sorted(ev, key=lambda e: (tk(e[0]), e[1])): q = tk(t); tr.append(mido.Message('control_change', channel=c, control=p, value=v, time=q - last) if k == 'cc' else mido.Message(k, channel=c, note=p, velocity=v, time=q - last)); last = q
    mid.save(work / 'score.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '0.4', '-o', 'synth.polyphony=1024', '-r', str(SR), '-F', work / 'score.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', work / 'score.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(str(work / 'score.wav')); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32768.; mix = np.zeros((2, n)); k = min(n, x.shape[1]); mix[:, :k] = x[:, :k]
    fx = np.zeros((2, n)); band = lambda s, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), s)
    def put(s, t, pan, v): i = int(t * SR); s = s[:n - i]; fx[0, i:i + len(s)] += s * v * np.cos(pan * np.pi / 2); fx[1, i:i + len(s)] += s * v * np.sin(pan * np.pi / 2)
    for i, f in enumerate(flips):  # a page: air, then the slap of paper landing
        d = f['d'] + .12; u = np.arange(int(d * SR)) / SR / d; s = band(rng.normal(size=len(u)), 900 * rng.uniform(.8, 1.3), 5200 * rng.uniform(.8, 1.2)); s *= np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** 2 * (1 + .6 * np.sin(2 * np.pi * (26 + 8 * u) * u * d + i)) * .35
        q = np.arange(int(.07 * SR)) / SR; slap = band(rng.normal(size=len(q)), 500, 3800) * np.exp(-q * 75) * .9; a = int(.72 * f['d'] * SR); s[a:a + len(slap)] += slap[:len(s) - a]
        put(s, f['t'], .5 + .3 * np.sin(i * 2.1), .34 * (1 if f['t'] < T else max(.18, 1 - .75 * (f['t'] - T))))
    def wind(t0, t1, f0, f1, v):  # rushing air, rising in pitch
        N = int((t1 - t0) * SR); u = np.arange(N) / N; z = rng.normal(size=N); out = np.zeros(N)
        for j in range(8): c = f0 * (f1 / f0) ** (j / 7); out += band(z, c * .8, c * 1.25) * np.exp(-((u * 7 - j) / 1.1) ** 2)
        put(out * u ** 1.3 * np.minimum(1, (1 - u) * 14), t0, .5, v)
    wind(T - .7, T + .25, 250, 2600, .30); wind(S + .1, H, 400, 6500, .30)
    for t, v in ((T, .38), (H, .62)): q = np.arange(int(1.6 * SR)) / SR; put(np.sin(2 * np.pi * (38 * q + 42 * (1 - np.exp(-q * 9)) / 9)) * np.exp(-q * 2.6) * np.minimum(1, q * 400), t, .5, v)
    dry = mix * 1.0 + fx; q = np.arange(int(2.2 * SR)) / SR; ir = np.stack([sosfilt(butter(1, 5200, fs=SR, output='sos'), rng.normal(size=len(q))) * np.exp(-q * 3.1) * np.minimum(1, q * 60) for _ in 'lr']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    y = dry + .30 * np.stack([fftconvolve(dry[c], ir[c])[:n] for c in (0, 1)]); y = y[:, :int(L * SR)]; y = sosfilt(butter(2, 28, 'high', fs=SR, output='sos'), y); y *= .9 / np.percentile(np.abs(y), 99.8); y = np.tanh(y * .95) / np.tanh(1.15); y *= .93 / np.abs(y).max()
    u = np.arange(y.shape[1]) / SR; y *= np.clip((L - u) / .9, 0, 1) ** 1.3 * np.clip(u / .02, 0, 1)
    o = wave.open(str(work / 'sound.wav'), 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y.T * 32767).astype('<i2').tobytes()); o.close()
    lev = lambda a, b: 20 * np.log10(np.sqrt((y[:, int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9); print('loudness', ' '.join(f'{a:.1f}s:{lev(a, a + .5):.0f}dB' for a in np.arange(0, L - .4, .5)))

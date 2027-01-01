"""The sound of the logo: a page being drawn, a far horn, a pulse that sets out, one bell for each stroke of the mark, and the whole orchestra.
Orchestra: FluidR3 GM samples (MIT licence) played by FluidSynth; pages, wind, fairy dust and the soft low note are synthesised."""
import random, subprocess, wave
import mido, numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
SR = 44100
NN = dict(zip(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'], range(12)))
m = lambda s: NN[s[:-1]] + 12 * (int(s[-1]) + 1)
CH = {'piano': (0, 60, 108), 'str': (48, 50, 104), 'slow': (49, 74, 96), 'spic': (48, 40, 96), 'bass': (43, 74, 100), 'horn': (60, 46, 112), 'choir': (52, 64, 108), 'brass': (61, 72, 98), 'trpt': (56, 80, 84), 'harp': (46, 36, 108), 'cel': (8, 92, 96), 'glock': (9, 88, 76), 'timp': (47, 60, 108), 'tub': (14, 46, 78), 'cello': (42, 70, 104), 'taiko': (116, 64, 108), 'flute': (73, 84, 96)}

def make(P, flips, work):
    """Setting out on a journey. In four, 0.5 s a beat, and the moments of the picture fall on the bars: a lone horn call (0.5),
    the pulse starts to walk (2.5), the land opens (4.5), the climb (8.5), and the whole orchestra takes up the call (10.5)."""
    random.seed(7); rng = np.random.default_rng(7); L = P['length']; n = int((L + 4) * SR); ev = []; T, S, G, H = P['pull_back'], P['strokes'], P['stroke_gap'], P['hit']; names = list(CH); B = .5; I = T - 8 * B
    assert abs(H - T - 12 * B) < 1e-6 and abs(H - S - 4 * B) < 1e-6, 'the score expects three bars of 2 s from pull_back to hit, and one from strokes to hit'
    ch = lambda k: (lambda i: i if i < 9 else i + 1)(names.index(k))  # past 15: a second set of channels
    def note(k, p, t, d, v): ev.extend([(t, 1, 'note_on', ch(k), m(p) if isinstance(p, str) else p, int(np.clip(v, 1, 127))), (t + d, 0, 'note_off', ch(k), m(p) if isinstance(p, str) else p, 0)])
    def chord(k, ps, t, beats, v):
        for p in ps.split(): note(k, p, t + random.uniform(0, .012), beats * B * 1.03, v)
    def swell(ks, t0, t1, a, b):
        for k in ks.split():
            for i in range(41): ev.append((t0 + (t1 - t0) * i / 40, -1, 'cc', ch(k), 11, int(a + (b - a) * (i / 40) ** 1.4)))
    def line(k, mel, t, v, up=0):  # 'note beats note beats ...'
        for p, d in zip(mel.split()[::2], mel.split()[1::2]): note(k, m(p) + up, t, float(d) * B * 1.05, v); t += float(d) * B
    def run(k, ps, t, v, step=.5, d=1.6):
        for i, p in enumerate(ps.split()): note(k, p, t + i * step * B, d, v + random.gauss(0, 3) + (7 if i % 4 == 0 else 0))
    def gallop(root, fifth, t, beats, v0, v1):  # the walking pulse in the low strings
        N = int(beats * 4)
        for i in range(N):
            a = (1, .55, .7, .55)[i % 4]; v = v0 + (v1 - v0) * i / N; note('spic', m(root) + 12 * (i % 4 == 2), t + i * B / 4, .1, v * a + 8)
            if i % 2 == 0: note('cello', m(root) if i % 8 < 4 else m(fifth), t + i * B / 4, .2, v * (1 if i % 4 == 0 else .75))
    def drums(pattern, t, v):
        for at, p, a in pattern: note('taiko', p, t + at * B, 1, v * a)
    # 1. the pencil: piano, a breath of strings, and the call, far away: D E A
    swell('slow', 0, T, 78, 108); swell('horn', I, T, 92, 108); swell('bass spic cello', I, T, 70, 104); swell('choir', I, T, 30, 96)
    chord('slow', 'D3 A3 D4 E4', I, 4, 62); run('piano', 'D3 A3 D4 E4 F#4 E4 D4 A3', I, 72); note('piano', 'D2', I, 3, 76); line('horn', 'D4 1.5 E4 .5 A4 2', I, 88)
    # 2. the pages begin to turn: the pulse starts to walk, the call is answered higher
    chord('slow', 'B2 F#3 D4 F#4', I + 4 * B, 2, 74); chord('slow', 'G2 D3 B3 D4', I + 6 * B, 2, 82); chord('choir', 'B3 D4 F#4', I + 4 * B, 2, 66); chord('choir', 'B3 D4 G4', I + 6 * B, 2, 74); note('bass', 'B1', I + 4 * B, 1, 76); note('bass', 'G1', I + 6 * B, 1, 84)
    line('horn', 'D4 1.5 E4 .5 B4 1 A4 1', I + 4 * B, 88); line('flute', 'D5 1.5 E5 .5 B5 1 A5 1', I + 4 * B, 70); run('piano', 'B3 D4 F#4 B4 G3 D4 G4 B4', I + 4 * B, 66); gallop('B2', 'F#3', I + 4 * B, 2, 44, 62); gallop('G2', 'D3', I + 6 * B, 2, 62, 84)
    drums([(0, 41, .7), (2, 41, .8), (3, 45, .8), (3.5, 45, .95)], I + 4 * B, 84)
    for i in range(12): note('timp', 'D3', T - .75 + i * .75 / 12, .1, 24 + 60 * (i / 12) ** 1.5)
    # 3. the camera pulls back and the land opens: G, D over F#, B minor, E minor, A; horns and strings carry the call onwards
    swell('str slow choir horn bass spic cello brass trpt', T, H, 92, 124)
    for t, beats, lo, root, fifth, pad, v in ((T, 4, 'G1 G2', 'G2', 'D3', 'G3 B3 D4 G4', 88), (T + 4 * B, 2, 'F#1 F#2', 'F#2', 'A2', 'A3 D4 F#4 A4', 92), (T + 6 * B, 2, 'B1 B2', 'B2', 'F#3', 'B3 D4 F#4 B4', 96), (S, 2, 'E1 E2', 'E2', 'B2', 'G3 B3 E4 G4', 98), (S + 2 * B, 1.9, 'A1 A2', 'A2', 'E3', 'A3 C#4 E4 A4', 104)):
        chord('bass', lo, t, beats, v); chord('slow', pad, t, beats, v); chord('choir', pad, t, beats, v - 8); chord('horn', ' '.join(pad.split()[:2]), t, beats, v - 22); gallop(root, fifth, t, beats, v - 14, v); note('timp', root, t, 1.4, v)
    tune = 'D5 1.5 E5 .5 B5 1.5 A5 .5 F#5 1.5 A5 .5 D6 1.5 C#6 .5 B5 1.5 G5 .5 A5 1 B5 .5 C#6 .45'
    line('str', tune, T, 108); line('horn', tune, T, 104, -12); line('choir', tune, T, 74); line('trpt', 'B4 1 E5 1 E5 1 E5 .5 E5 .45', S, 82)
    for b in range(3): drums([(0, 38, 1), (1.5, 45, .66), (2, 41, .86), (3, 45, .74), (3.5, 47, .84)], T + b * 4 * B, 92 + 11 * b)
    drums([(i / 4, 45 + i // 4, .55 + .45 * i / 8) for i in range(8)], H - 2 * B, 118)
    run('harp', 'G3 D4 G4 B4 D5 G5 B5 D6 F#3 D4 A4 D5 B3 F#4 B4 D5', T, 82)
    # 4. the climb: one bell for each stroke of the mark
    for i, p in enumerate('E5 G5 B5 D6 C#6 E6 A6'.split()): t = S + i * G; v = 86 + i * 4; note('cel', p, t, 2, v); note('harp', p, t, 2, v); note('glock', p, t, 2, v - 22); note('piano', p, t, 2, v - 18)
    for i in range(22): note('timp', 'A2', H - 1.1 + i * 1.08 / 22, .1, 34 + 84 * (i / 22) ** 1.5)
    # 5. the name: everyone takes up the call, then B minor, G, A, and home
    swell('str slow choir horn bass spic cello brass trpt', H, H + .02, 127, 127); swell('str slow choir horn bass brass trpt', H + 6 * B, L, 127, 74)
    for t, beats, lo, pad, v in ((H, 2, 'D1 D2', 'D3 A3 D4 F#4', 116), (H + 2 * B, 2, 'B1 B2', 'D3 B3 D4 F#4', 108), (H + 4 * B, 1, 'G1 G2', 'D3 B3 D4 G4', 110), (H + 5 * B, 1, 'A1 A2', 'E3 A3 C#4 E4', 112), (H + 6 * B, 3.2, 'D1 D2', 'D3 A3 D4 F#4 A4', 118)):
        chord('bass', lo, t, beats, v); chord('slow', lo.split()[1] + ' ' + pad, t, beats, v - 4); chord('brass', pad, t, beats, v - 12); chord('choir', ' '.join(pad.split()[1:]) + ' ' + pad.split()[1].replace('3', '4'), t, beats, v - 4); note('timp', lo.split()[1], t, 1.6, v)
    theme = 'D5 1.5 E5 .5 A5 1 F#5 1 B5 .75 A5 .25 B5 .5 C#6 .5 D6 3.2'
    line('str', theme, H, 120); line('str', theme, H, 92, 12); line('horn', theme, H, 120, -12); line('trpt', theme, H, 86); line('choir', theme, H, 96)
    gallop('D3', 'A3', H, 2, 100, 92); gallop('B2', 'F#3', H + 2 * B, 2, 92, 92); gallop('G2', 'D3', H + 4 * B, 1, 96, 104); gallop('A2', 'E3', H + 5 * B, 1, 104, 112)
    drums([(0, 36, 1), (1.5, 45, .6), (2, 38, .85), (3, 45, .66), (3.5, 47, .74), (4, 38, .92), (4.75, 45, .7), (5, 41, .95), (5.25, 45, .7), (5.5, 47, .85), (5.75, 48, .9), (6, 36, 1)], H, 122)
    for t in (H, H + 6 * B): note('tub', 'D5', t, 3, 88); note('glock', 'D6', t, 3, 76); note('glock', 'A6', t, 3, 60)
    run('harp', 'D4 F#4 A4 D5 F#5 A5 D6 F#6', H, 86, .25); run('cel', 'D6 F#6 A6 D7 A6 F#6 D6 A6', H + 6 * B, 78, .25); run('harp', 'D3 A3 D4 F#4 A4 D5 F#5 A5', H + 6 * B, 88, .25)
    ev += [(H, 1, 'note_on', 9, 49, 112), (H, 1, 'note_on', 9, 36, 104), (T, 1, 'note_on', 9, 49, 74), (H + 6 * B, 1, 'note_on', 9, 49, 98)]; tk = lambda t: int(round(t * 1920)); mix = np.zeros((2, n))
    for end, top in ((T, 38), (H, 72), (H + 6 * B, 40)):  # cymbal swells
        for i in range(24): ev.append((end - 1.1 + i * 1.08 / 24, 1, 'note_on', 9, 59 if i % 2 else 51, int(6 + top * (i / 24) ** 2)))
    for part in (0, 1):  # a synth has 16 channels, the orchestra needs more: play it in two halves
        mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); last = 0
        for k, (pr, pan, vol) in CH.items():
            if ch(k) // 16 == part: c = ch(k) % 16; tr.append(mido.Message('program_change', channel=c, program=pr)); [tr.append(mido.Message('control_change', channel=c, control=q, value=v)) for q, v in ((7, vol), (10, pan))]
        if not part: tr.append(mido.Message('program_change', channel=9, program=48))
        for t, _, k, c, p, v in sorted((e for e in ev if e[3] // 16 == part), key=lambda e: (tk(e[0]), e[1])): q = tk(t); c %= 16; tr.append(mido.Message('control_change', channel=c, control=p, value=v, time=q - last) if k == 'cc' else mido.Message(k, channel=c, note=p, velocity=v, time=q - last)); last = q
        mid.save(work / 'score.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '0.35', '-o', 'synth.polyphony=1024', '-r', str(SR), '-F', work / 'score.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', work / 'score.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        w = wave.open(str(work / 'score.wav')); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32768.; k = min(n, x.shape[1]); mix[:, :k] += x[:, :k]
    fx = np.zeros((2, n)); band = lambda s, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), s)
    def put(s, t, pan, v): i = int(t * SR); s = s[:n - i]; fx[0, i:i + len(s)] += s * v * np.cos(pan * np.pi / 2); fx[1, i:i + len(s)] += s * v * np.sin(pan * np.pi / 2)
    for i, f in enumerate(flips):  # a page: air, then the slap of paper landing
        d = f['d'] + .12; u = np.arange(int(d * SR)) / SR / d; s = band(rng.normal(size=len(u)), 900 * rng.uniform(.8, 1.3), 5200 * rng.uniform(.8, 1.2)); s *= np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** 2 * (1 + .6 * np.sin(2 * np.pi * (26 + 8 * u) * u * d + i)) * .35
        q = np.arange(int(.07 * SR)) / SR; slap = band(rng.normal(size=len(q)), 500, 3800) * np.exp(-q * 75) * .9; a = int(.72 * f['d'] * SR); s[a:a + len(slap)] += slap[:len(s) - a]
        put(s, f['t'], .5 + .3 * np.sin(i * 2.1), .2 * (1 if f['t'] < T else max(.18, 1 - .75 * (f['t'] - T))))
    for i in range(7):  # the pencil: one scratch for each stroke
        a, b = P['pencil']; t = a + (b - a) * i / 7.6; q = np.arange(int((b - a) / 7.6 * .85 * SR)) / SR; u = q / q[-1]; put(band(rng.normal(size=len(q)), 1800, 6500) * np.sin(np.pi * u) ** .6 * (.55 + .45 * np.sin(2 * np.pi * 31 * q + 5 * u)), t, .42 + .03 * i, .055)
    def wind(t0, t1, f0, f1, v):  # rushing air, rising in pitch
        N = int((t1 - t0) * SR); u = np.arange(N) / N; z = rng.normal(size=N); out = np.zeros(N)
        for j in range(8): c = f0 * (f1 / f0) ** (j / 7); out += band(z, c * .8, c * 1.25) * np.exp(-((u * 7 - j) / 1.1) ** 2)
        put(out * u ** 1.3 * np.minimum(1, (1 - u) * 14), t0, .5, v)
    wind(T - 1.3, T + .35, 250, 2400, .16); wind(H - 1.9, H + .1, 300, 6000, .20)
    for t, v in ((T, .26), (H, .46), (H + 6 * B, .34)): q = np.arange(int(1.8 * SR)) / SR; put(np.sin(2 * np.pi * (36.7 * q + 22 * (1 - np.exp(-q * 9)) / 9)) * np.exp(-q * 2.2) * np.minimum(1, q * 60), t, .5, v)
    for t0, t1, c, v in ((S, H, 16, .012), (H + 2.9, H + 4.2, 26, .016)):  # fairy dust: tiny bells falling from high up
        for i in range(c):
            u = i / c; f = 440 * 2 ** ((rng.choice([86, 88, 90, 93, 95, 98, 100, 102]) + (12 if u < .4 else 0) - 69) / 12); q = np.arange(int(.9 * SR)) / SR
            put((np.sin(2 * np.pi * f * q) + .3 * np.sin(2 * np.pi * f * 2.76 * q) * np.exp(-q * 14)) * np.exp(-q * 6) * np.minimum(1, q * 900), t0 + (t1 - t0) * u ** 1.3 + rng.uniform(0, .05), rng.uniform(.1, .9), v * rng.uniform(.4, 1) * (1 - .5 * u))
    dry = mix * 1.0 + fx; q = np.arange(int(3.0 * SR)) / SR; ir = np.stack([sosfilt(butter(1, 5200, fs=SR, output='sos'), rng.normal(size=len(q))) * np.exp(-q * 2.0) * np.minimum(1, q * 45) for _ in 'lr']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    y = dry + .40 * np.stack([fftconvolve(dry[c], ir[c])[:n] for c in (0, 1)]); y = y[:, :int(L * SR)]; y = sosfilt(butter(2, 28, 'high', fs=SR, output='sos'), y); y *= .9 / np.percentile(np.abs(y), 99.8); y = np.tanh(y * .95) / np.tanh(1.15); y *= .93 / np.abs(y).max()
    u = np.arange(y.shape[1]) / SR; y *= np.clip((L - u) / 1.1, 0, 1) ** 1.3 * np.clip(u / .02, 0, 1)
    o = wave.open(str(work / 'sound.wav'), 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y.T * 32767).astype('<i2').tobytes()); o.close()
    lev = lambda a, b: 20 * np.log10(np.sqrt((y[:, int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9); print('loudness', ' '.join(f'{a:.1f}s:{lev(a, a + .5):.0f}dB' for a in np.arange(0, L - .4, .5)))

"""All of the game's music and sound effects, made from scratch with numpy. usage: python3 make_audio.py <assets folder>"""
import numpy as np, sys, os, subprocess, wave
SR = 44100; OUT = sys.argv[1]; rng = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
N = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}; N.update({"Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10})
def note(s): return N[s[:-1]] + 12 * (int(s[-1]) + 1)
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4) ** .5, len(x))
def bp(x, a, b):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9; return np.fft.irfft(X / (1 + (a / f) ** 4) ** .5 / (1 + (f / b) ** 4) ** .5, len(x))
def piano(m, d, v=.6):
    f = hz(m); t = T(min(d + 1.6, 6)); y = 0
    for k in range(1, 13):
        fk = f * k * (1 + .00035 * k * k) ** .5
        if fk > 12000: break
        y = y + np.sin(2 * np.pi * fk * t + k) * (1 / k ** 1.35) * np.exp(-t * (.7 + .33 * k + f / 900)) * (.6 + .4 * v if k > 3 else 1)
    y *= np.minimum(1, t / .004) * np.where(t > d, np.exp(-(t - d) * 5), 1); th = lp(rng.normal(0, 1, len(t)), 700) * np.exp(-t * 60) * .25
    return (y + th) * v * .42
def musicbox(m, d, v=.5):
    f = hz(m); t = T(3.2); y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 2.1), (2.0, .28, 3.2), (5.4, .2, 7), (8.9, .08, 14))); return y * np.minimum(1, t / .0015) * v * .4
def strings(m, d, v=.4):
    t = T(d + 1.4); f = hz(m); y = 0
    for det in (-.0035, -.0012, .001, .0038):
        vib = 1 + .0025 * np.sin(2 * np.pi * (4.7 + det * 80) * t + det * 900) * np.minimum(1, t / 1.); ph = 2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR
        for k in range(1, 9): y = y + np.sin(k * ph + det * 1e4 * k) / k ** 1.5 * (1 if k < 5 else .6)
    e = np.minimum(1, t / .7) ** 1.5 * np.where(t > d, np.exp(-(t - d) * 2.6), 1); return lp(y, 2600) * e * v * .1
def cello(m, d, v=.5):
    t = T(d + .5); f = hz(m); vib = 1 + .004 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .25) * 2, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR; y = sum(np.sin(k * ph) * a for k, a in enumerate((1, .7, .55, .35, .28, .16, .1, .07), 1)); y += bp(rng.normal(0, 1, len(t)), 900, 3500) * .06
    return lp(y, 2200) * np.minimum(1, t / .12) * np.where(t > d, np.exp(-(t - d) * 9), 1) * v * .16
def bell(m, d=5, v=.6):
    f = hz(m); t = T(d); y = sum(a * np.sin(2 * np.pi * f * r * t * (1 + s) + p) * np.exp(-t * q) for r, a, q, p in ((.5, .55, .55, 0), (1, 1, .8, 1), (1.19, .55, 1.1, 2), (1.5, .3, 1.5, 0), (2, .7, 1.6, 1), (2.52, .22, 2.6, 3), (3.01, .2, 3.4, 1), (4.1, .12, 5, 2), (5.4, .07, 8, 0)) for s in (0, .0011)); y += bp(rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t * 50) * .5; return y * np.minimum(1, t / .002) * v * .2
def harp(m, d, v=.5):
    f = hz(m); t = T(2.6); y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.9 * np.exp(-t * (1.6 + .8 * k)) for k in range(1, 8)); return y * np.minimum(1, t / .003) * v * .5
def verb(x, d=2.8, mix=.3, bright=4500):
    n = int(d * SR); t = np.arange(n) / SR; out = []
    for ch in range(2):
        ir = lp(rng.normal(0, 1, n), bright) * np.exp(-t * 6.2 / d) * np.minimum(1, t / .012); ir /= np.sqrt((ir ** 2).sum()); L = len(x[ch]) + n; F = 1 << int(np.ceil(np.log2(L))); w = np.fft.irfft(np.fft.rfft(x[ch], F) * np.fft.rfft(ir, F), F)[:L]; w[:len(x[ch])] = w[:len(x[ch])] * mix + x[ch]; w[len(x[ch]):] *= mix; out.append(w)
    return np.array(out)
class Song:
    def __init__(s, bpm, beats): s.b = 60 / bpm; s.n = int(beats * s.b * SR); s.x = np.zeros((2, s.n + 9 * SR))
    def add(s, y, beat, pan=0., g=1.):
        i = int((beat * s.b + rng.normal(0, .006)) * SR); i = max(0, i); s.x[0, i:i + len(y)] += y * g * np.cos((pan + 1) * np.pi / 4) * 1.41; s.x[1, i:i + len(y)] += y * g * np.sin((pan + 1) * np.pi / 4) * 1.41
    def play(s, ins, line, start=0, pan=0., v=.5, g=1., tr=0):
        """line: 'E4:2 G4:1 -:1 ...' in beats; C4+E4 for chords"""
        t = start
        for w in line.split():
            p, d = w.split(":"); d = float(d)
            if p != "-":
                for q in p.split("+"): s.add(ins(note(q) + tr, d * s.b, v * rng.uniform(.88, 1.08)), t, pan, g)
            t += d
        return t
    def done(s, mix=.32, d=3., loop=True):
        x = verb(s.x, d, mix)
        if loop: tail = x[:, s.n:]; x = x[:, :s.n].copy(); k = min(tail.shape[1], s.n); x[:, :k] += tail[:, :k]      # the ringing-out carries over the loop
        return x
def write(name, x, peak=.8, q=5):
    x = np.atleast_2d(x); x = np.vstack([x, x]) if len(x) == 1 else x; x = x - x.mean(1, keepdims=True); x = np.tanh(x / np.abs(x).max() * 1.15) / np.tanh(1.15) * peak
    p = "/tmp/_a.wav"; w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype("<i2").tobytes()); w.close()
    o = os.path.join(OUT, name + ".ogg"); os.makedirs(os.path.dirname(o), exist_ok=True); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-c:a", "libvorbis", "-q:a", str(q), o], check=True)

def arp(s, ins, chords, start, per=6, step=.5, v=.32, pan=-.3, pat=None):
    for i, c in enumerate(chords):
        ns = [note(x) for x in c.split("+")]
        pt = pat or [0, 1, 2, 3, 2, 1]
        for j in range(int(per / step)): s.add(ins(ns[pt[j % len(pt)] % len(ns)], step * s.b * 1.8, v * rng.uniform(.8, 1.05)), start + i * per + j * step, pan + .1 * (j % 3))
def pad(s, chords, start, per, v=.32):
    for i, c in enumerate(chords):
        for k, n in enumerate(c.split("+")): s.add(strings(note(n), per * s.b, v), start + i * per, (-.5, .5, -.2, .3)[k % 4])


def vibes(m, d, v=.5):
    f = hz(m); t = T(3.); y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 1.5), (4, .22, 4.5), (10, .06, 12))); return y * (1 + .22 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / .003) * np.where(t > d + .3, np.exp(-(t - d - .3) * 4), 1) * v * .34
def bass(m, d, v=.5):
    f = hz(m); t = T(min(d + .3, 1.6)); y = sum(np.sin(2 * np.pi * f * k * t * (1 + .004 * np.exp(-t * 30))) / k ** 1.25 * np.exp(-t * (1.8 + .9 * k)) for k in range(1, 9)); y += lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 70) * .3; return y * np.minimum(1, t / .004) * np.where(t > d, np.exp(-(t - d) * 18), 1) * v * .5
def clarinet(m, d, v=.5):
    t = T(d + .25); f = hz(m); vib = 1 + .0032 * np.sin(2 * np.pi * 4.9 * t) * np.clip((t - .3) * 2, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR; y = sum(np.sin(k * ph) * a for k, a in ((1, 1), (2, .06), (3, .42), (4, .05), (5, .2), (7, .1), (9, .05))); y += bp(rng.normal(0, 1, len(t)), 1500, 5000) * .015
    return lp(y, 3000) * np.minimum(1, t / .05) * np.where(t > d, np.exp(-(t - d) * 16), 1) * v * .17
def horn(m, d, v=.5):   # muted trumpet
    t = T(d + .25); f = hz(m) * (1 - .012 * np.exp(-t_ * 26) if (t_ := t) is not None else 1); vib = 1 + .005 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .22) * 2.5, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR; y = sum(np.sin(k * ph) * a for k, a in enumerate((.6, .85, 1, .8, .6, .45, .3, .2, .12), 1))
    return bp(y, 500, 3300) * np.minimum(1, t / .035) * np.where(t > d, np.exp(-(t - d) * 15), 1) * v * .11
def brush(s, start, beats, swing=True, g=.05, three=False):
    n = 3 if three else 4
    for b in range(int(beats)):
        q = np.arange(int(.34 * SR)) / SR; y = bp(rng.normal(0, 1, len(q)), 2500, 9000) * np.minimum(1, q / .05) * np.exp(-q * 9); s.add(y * (1.25 if b % n else .8), start + b, .25, g)
        if b % 2 == 1 and swing and not three: z = bp(rng.normal(0, 1, 2600), 5000, 12000) * np.exp(-np.arange(2600) / 420); s.add(z, start + b, .4, g * .9); s.add(z * .6, start + b + .66, .4, g * .8)
def comp(s, ins, chords, start, per, hits, v=.3, pan=-.25, d=.6):
    for i, c in enumerate(chords):
        for h_, q in hits:
            for n_ in c.split("+"): s.add(ins(note(n_), d * q * s.b, v * rng.uniform(.8, 1.05)), start + i * per + h_, pan)
def line(s, roots, start, per, three=False):
    """a walking bass: root, chord tones, and a step into the next bar"""
    R = [note(r) for r in roots.split()]
    for i, r in enumerate(R):
        nx = R[(i + 1) % len(R)]
        for b, n_ in enumerate((r, r + 7, r + 12) if three else (r, r + 4 if i % 3 else r + 7, r + 7, nx + (1 if nx < r else -1))): s.add(bass(n_, s.b * .92, .62 if b == 0 else .46), start + i * per + b, -.05)

def guitar(m, d, v=.5):
    """a plucked nylon string (Karplus-Strong)"""
    f = hz(m); n = int(SR * min(d + 1.5, 4)); p = int(SR / f); buf = lp(rng.normal(0, 1, p * 4), 3500)[:p]; y = np.zeros(n); y[:p] = buf
    for i in range(p, n): y[i] = .4985 * (y[i - p] + y[i - p + 1]) if i - p + 1 < n else 0
    return lp(y, 4200) * v * .5
def fiddle(m, d, v=.5):
    t = T(d + .35); f = hz(m); vib = 1 + .006 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .18) * 3, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 12)) + bp(rng.normal(0, 1, len(t)), 2000, 6000) * .05
    return bp(y, 260, 5200) * np.minimum(1, t / .06) * np.where(t > d, np.exp(-(t - d) * 12), 1) * v * .12
def strum(s, chords, start, per, pat=((0, 1.), (1, .6), (1.5, .5), (2, .8), (3, .6)), v=.22):
    for i, c in enumerate(chords):
        ns = [note(x) for x in c.split("+")]
        for o, g in pat:
            for k, n_ in enumerate(ns): s.add(guitar(n_, per * s.b * .5, v * g * rng.uniform(.85, 1.05)), start + i * per + o + k * .012, -.3 + .1 * k)

WALTZ = "B4:2 D5:1 G5:3 F#5:2 E5:1 D5:3 C5:2 E5:1 A5:3 G5:2 F#5:1 E5:3 D5:2 B4:1 G4:2 A4:1 B4:2 C5:1 D5:1 E5:1 F#5:1 G5:6"
WALTZ_B = "E5:2 G5:1 B5:3 A5:2 G5:1 E5:3 D5:2 F#5:1 A5:3 G5:2 F#5:1 D5:3 C5:2 E5:1 G5:2 F#5:1 E5:2 D5:1 C5:2 B4:1 A4:3 D5:3"
WA = "G2+D3+G3+B3 G2+D3+G3+B3 C3+G3+C4+E4 C3+G3+C4+E4 A2+E3+A3+C4 D3+A3+D4+F#4 G2+D3+G3+B3 D3+A3+C4+F#4".split()
WB = "E3+B3+E4+G4 E3+B3+E4+G4 D3+A3+D4+F#4 D3+A3+D4+F#4 C3+G3+C4+E4 A2+E3+A3+C4 D3+A3+C4+F#4 D3+A3+C4+F#4".split()
def waltz_bass(s, chords, start):
    for i, c in enumerate(chords): r = note(c.split("+")[0]); s.add(bass(r, s.b * .9, .6), start + i * 6); s.add(bass(r + 7, s.b * .9, .45), start + i * 6 + 3)
def waltz_comp(s, chords, start, ins=guitar, v=.18):
    for i, c in enumerate(chords):
        ns = [note(x) for x in c.split("+")[1:]]
        for bar in (0, 3):
            for beat in (1, 2): [s.add(ins(n_, s.b * .8, v * rng.uniform(.85, 1.05)), start + i * 6 + bar + beat + k * .01, -.25 + .15 * k) for k, n_ in enumerate(ns)]
def menu():        # "Maple Lane", a harvest waltz, G major
    s = Song(116, 48 * 4); k = 0
    for c in (WA, WA, WB, WA): waltz_bass(s, c, k); waltz_comp(s, c, k); k += 48
    s.play(fiddle, WALTZ, 0, .15, .55); s.play(harp, WALTZ, 48, .3, .4, 1, 12); s.play(fiddle, WALTZ, 48, .1, .5); s.play(clarinet, WALTZ_B, 96, .2, .5); s.play(fiddle, WALTZ, 144, .1, .58); s.play(clarinet, WALTZ, 144, .35, .25, 1, -12)
    pad(s, WB, 96, 6, .18); pad(s, WA, 144, 6, .16); brush(s, 48, 144, three=True, g=.04); return s.done(.24, 2.4)
def hunt():        # "Pick Your Own", an easy folk shuffle, D major
    s = Song(100, 32 * 4); A = "D3+A3+D4+F#4 G2+D3+G3+B3 D3+A3+D4+F#4 A2+E3+A3+C#4 D3+A3+D4+F#4 G2+D3+G3+B3 A2+E3+A3+C#4 D3+A3+D4+F#4".split(); B = "G2+D3+G3+B3 D3+A3+D4+F#4 E3+B3+E4+G4 A2+E3+A3+C#4 B2+F#3+B3+D4 G2+D3+G3+B3 E3+B3+E4+G4 A2+E3+A3+C#4".split()
    for k, c in enumerate((A, A, B, A)):
        strum(s, c, k * 32, 4)
        for i, q in enumerate(c): r = note(q.split("+")[0]); s.add(bass(r, s.b * .8, .55), k * 32 + i * 4); s.add(bass(r + 7, s.b * .8, .42), k * 32 + i * 4 + 2)
    m = "F#4:1 A4:1 D5:1.5 C#5:.5 B4:1 A4:1 F#4:2 G4:1 B4:1 D5:1.5 B4:.5 A4:4 F#4:1 A4:1 D5:1 F#5:1 E5:1.5 D5:.5 C#5:2 B4:1 C#5:1 E5:1 C#5:1 D5:4"
    mb = "B4:1 D5:1 G5:2 F#5:1 D5:1 A4:2 B4:1 E5:1 G5:1.5 F#5:.5 E5:4 D5:1 F#5:1 B5:2 A5:1 G5:1 E5:2 G5:1 F#5:1 E5:1 C#5:1 D5:4"
    s.play(fiddle, m, 0, .2, .5); s.play(harp, m, 32, .3, .38, 1, 12); s.play(clarinet, mb, 64, .15, .5); s.play(fiddle, m, 96, .2, .55); s.play(harp, mb, 96, .35, .25, 1, 12); brush(s, 0, 128, True, .05); return s.done(.24, 2.)
def mystery():     # "The Back Field", A minor, wind in the corn
    s = Song(64, 24 * 4); ch = "A2+E3+A3+C4 F2+C3+A3+C4 D3+A3+D4+F4 E2+B2+G#3+D4 A2+E3+A3+C4 C3+G3+C4+E4 D3+A3+D4+F4 E2+B2+G#3+D4".split()
    for r in range(3): pad(s, ch, r * 32, 4, .28); arp(s, harp, ch, r * 32, 4, 1, .2, -.3, [0, 2, 3, 2])
    for i in range(16): t = T(6); y = bp(rng.normal(0, 1, len(t)), 300, 1600) * np.sin(np.pi * t / 6) ** 2 * .03; s.add(y, i * 6, rng.uniform(-.6, .6))
    s.play(clarinet, "E4:3 C4:1 A3:4 D4:2 C4:1 B3:1 G#3:4 C4:3 B3:1 E4:4 D4:3 C4:1 B3:4", 0, .15, .5); s.play(cello, "A2:4 C3:3 B2:1 A2:4 B2:4 C3:4 E3:3 D3:1 D3:4 E3:4", 32, -.15, .55); s.play(fiddle, "-:2 A4:1 C5:1 E5:4 -:2 C5:1 A4:1 B4:4 -:2 G4:1 C5:1 E5:4 -:2 F5:1 E5:1 D5:4", 64, .2, .38)
    return s.done(.34, 3.)
def puzzle():      # "Sorting Day", light and curious, C major
    s = Song(102, 32 * 4); ch = "C3+G3+E4 A2+E3+C4 F2+C3+A3 G2+D3+B3".split(); c2 = "F2+C3+A3 G2+D3+B3 E2+B2+G3 A2+E3+C4".split(); k = 0
    for c in (ch, ch, c2, ch, ch, c2, c2, ch): arp(s, harp, c, k, 4, .5, .28, -.25, [0, 1, 2, 1, 0, 2, 1, 2]); [s.add(bass(note(q.split("+")[0]), s.b * .8, .38), k + i * 4 + b, 0) for i, q in enumerate(c) for b in (0, 2.5)]; k += 16
    s.play(vibes, "-:1 E5:.5 G5:.5 E5:1 C5:1 -:1 C5:.5 E5:.5 A5:2 -:1 A4:.5 C5:.5 F5:1 E5:1 D5:4", 16, .3, .34); s.play(clarinet, "A4:1 C5:1 F5:1.5 E5:.5 D5:2 B4:2 G4:1 B4:1 E5:1.5 D5:.5 C5:4", 32, .15, .42); s.play(fiddle, "E5:1 G5:1 C6:1.5 B5:.5 A5:2 E5:2 F5:1 A5:1 G5:1.5 F5:.5 E5:4", 80, .1, .36)
    for i in range(128): s.add(bp(rng.normal(0, 1, 900), 3000, 9000) * np.exp(-np.arange(900) / 130) * (.06 if i % 2 else .03), i, .45)
    return s.done(.24, 2.)
def story():       # "Amos's Coat", slow piano, F major
    s = Song(63, 24 * 4); ch = "F3+A3+C4+E4 D3+A3+C4+F4 Bb2+F3+A3+D4 C3+G3+Bb3+E4 A2+E3+G3+C4 D3+A3+C4+F4 G2+D3+F3+Bb3 C3+G3+Bb3+E4".split()
    for r in range(3): arp(s, piano, ch, r * 32, 4, 1, .25, -.2, [0, 2, 3, 1]); pad(s, ch, r * 32, 4, .15 + .08 * (r == 1))
    s.play(piano, "-:1 A4:1 C5:1 E5:1 F5:3 E5:1 D5:2 A4:2 G4:4 -:1 G4:1 C5:1 E5:1 F5:2 A4:2 Bb4:2 D5:1 F5:1 E5:4", 0, .15, .44); s.play(cello, "A3:3 G3:1 F3:4 D4:3 C4:1 G3:4 C4:4 A3:3 F3:1 Bb3:4 G3:4", 32, -.1, .5); s.play(fiddle, "C5:4 A4:3 C5:1 D5:4 C5:4 E5:3 D5:1 A4:4 Bb4:2 C5:2 G4:4", 64, .2, .36)
    return s.done(.32, 3.)
def finale():      # "Same Time Next Fall": the waltz again, with the whole Lane playing
    s = Song(112, 48 * 4); k = 0
    for i, c in enumerate((WA, WA, WB, WA)): waltz_bass(s, c, k); waltz_comp(s, c, k, guitar, .2); pad(s, c, k, 6, .16 + .08 * i); k += 48
    s.play(piano, WALTZ, 0, .1, .5); s.play(fiddle, WALTZ, 48, .1, .58); s.play(clarinet, WALTZ, 48, .3, .3, 1, -12); s.play(fiddle, WALTZ_B, 96, .1, .6); s.play(harp, WALTZ_B, 96, .3, .35, 1, 12)
    s.play(fiddle, WALTZ, 144, .1, .64); s.play(strings, WALTZ, 144, -.1, .5, 1, 12); s.play(clarinet, WALTZ, 144, .3, .34); brush(s, 48, 144, three=True, g=.05)
    for b, n_ in ((144, "G3"), (156, "D4"), (168, "G3"), (180, "D4")): s.add(bell(note(n_), 6, .36), b, -.4)
    return s.done(.32, 3.2)
for f in (menu, hunt, mystery, puzzle, story, finale): write("music/" + f.__name__, f(), .72, 4)

# ------------------------------------------------------------------ effects
def pad0(y, d): return np.concatenate([y, np.zeros(max(0, int(d * SR) - len(y)))])
def nz(d, a, b, dec): t = T(d); return bp(rng.normal(0, 1, len(t)), a, b) * np.exp(-t * dec)
def mix(*p):
    n = max(int(o * SR) + len(y) for o, y in p); x = np.zeros(n)
    for o, y in p: i = int(o * SR); x[i:i + len(y)] += y
    return x
def rv(y, m=.25, d=1.4): return verb(np.vstack([y, y]), d, m)
def fx(n, y, p=.6): write("sfx/" + n, y, p, 4)

fx("hover", nz(.05, 2500, 7000, 120), .1); fx("click", mix((0, nz(.05, 900, 4000, 110)), (.0, np.sin(2 * np.pi * 360 * T(.08)) * np.exp(-T(.08) * 60) * .4)), .4); fx("tick", nz(.05, 1500, 6000, 140), .3)
fx("find", rv(mix(*[(i * .065, vibes(note(n), .5, .6)) for i, n in enumerate(("F5", "A5", "C6", "F6"))]), .3), .5); fx("miss", mix((0, nz(.16, 300, 1600, 38)), (.0, np.sin(2 * np.pi * 130 * T(.2)) * np.exp(-T(.2) * 22) * .6)), .35)
fx("no", mix((0, cello(note("D3"), .12, .8)), (.13, cello(note("C#3"), .2, .8))), .4); fx("hint", rv(mix(*[(i * .05, harp(note(n), 1, .5)) for i, n in enumerate(("C5", "F5", "A5", "C6", "F6", "A6"))]), .4), .45)
fx("win", rv(mix(*[(o, horn(note(n), q, .7)) for o, n, q in ((0, "C5", .13), (.15, "F5", .13), (.3, "A5", .13), (.46, "C6", .8), (.46, "A5", .8), (.46, "F5", .8))], *[(.46 + i * .06, vibes(note(n), 1, .4)) for i, n in enumerate(("F5", "A5", "C6", "F6"))]), .3, 2.), .6)
fx("leaves", rv(mix((0, nz(.12, 200, 3000, 34) * 2.2), *[(rng.uniform(.04, .9), nz(.05, 3500, 9000, 90) * rng.uniform(.1, .5)) for _ in range(60)]), .2), .45); fx("chime", rv(mix((0, bell(note("A5"), 2.5, .5)), (.14, bell(note("D6"), 2.8, .5))), .3), .4)
fx("pickup", nz(.07, 700, 3000, 60), .3); fx("place", mix((0, nz(.07, 300, 2200, 55)), (0, np.sin(2 * np.pi * 210 * T(.12)) * np.exp(-T(.12) * 40) * .7)), .4); fx("page", bp(rng.normal(0, 1, int(.36 * SR)), 1400, 7000) * np.hanning(int(.36 * SR)) * (1 + .7 * np.sin(2 * np.pi * 17 * T(.36))), .22)
fx("mirror", mix((0, nz(.05, 1600, 7000, 100)), (.03, (np.sin(2 * np.pi * 1870 * T(.3)) + .5 * np.sin(2 * np.pi * 3120 * T(.3))) * np.exp(-T(.3) * 22) * .22)), .32); fx("glass", rv(mix((0, sum(a * np.sin(2 * np.pi * f * T(.9)) * np.exp(-T(.9) * q) for f, a, q in ((2093, .6, 7), (3520, .4, 10), (5274, .25, 15))))), .3), .32)
fx("switch", mix((0, nz(.03, 1200, 6000, 190)), (.035, nz(.03, 800, 4000, 170) * .7), (.03, np.sin(2 * np.pi * 120 * T(.18)) * np.exp(-T(.18) * 20) * .25)), .42); fx("roll", bp(rng.normal(0, 1, int(.34 * SR)), 120, 900) * np.hanning(int(.34 * SR)) * (1 + .5 * np.sin(2 * np.pi * 23 * T(.34))), .4)
fx("step", mix((0, nz(.08, 250, 1500, 60)), (.13, nz(.08, 300, 1900, 60) * .8), (0, vibes(note("C5"), .2, .3)), (.13, vibes(note("F5"), .3, .3))), .4); fx("iron", rv(mix((0, nz(.05, 500, 4000, 70)), (0, sum(a * np.sin(2 * np.pi * f * T(.7)) * np.exp(-T(.7) * q) for f, a, q in ((410, .6, 9), (1130, .35, 13), (2270, .2, 20))))), .15), .42)

# a rustle of leaves (replaces the old confetti) and cider being poured
fx("leaves", rv(mix(*[(rng.uniform(0, .7), nz(.18, 1500, 7000, 14) * rng.uniform(.2, .6)) for _ in range(26)]), .15), .4)
fx("pour", rv(mix((0, bp(rng.normal(0, 1, int(.9 * SR)), 300, 2400) * np.hanning(int(.9 * SR)) * (1 + .6 * np.sin(2 * np.pi * 9 * T(.9)))), *[(rng.uniform(.05, .8), np.sin(2 * np.pi * rng.uniform(600, 1400) * T(.06)) * np.exp(-T(.06) * 60) * .25) for _ in range(18)]), .2), .45)

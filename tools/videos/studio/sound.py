"""Musique (MIDI + FluidR3) et bruitages."""
import numpy as np, mido, subprocess, os, random, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'snd'); os.makedirs(W, exist_ok=True); SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'


def midi(name, bpm, notes, progs, tail=1.5):
    """notes : (canal, début en temps, durée, note, vélocité)"""
    f = f'{W}/{name}.wav'
    if not os.path.exists(f):
        m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))); ev = []
        for ch, (pg, vol, pan) in progs.items(): tr.append(mido.Message('program_change', channel=ch, program=pg)); tr.append(mido.Message('control_change', channel=ch, control=7, value=vol)); tr.append(mido.Message('control_change', channel=ch, control=10, value=pan))
        for ch, t, d, n, v in notes: ev += [(int(t * 480), 1, ch, n, v), (int((t + d) * 480), 0, ch, n, 0)]
        ev.sort(); last = 0
        for t, on, ch, n, v in ev: tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=int(n), velocity=int(v), time=t - last)); last = t
        m.save(f + '.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.6', '-r', str(SR), '-F', f, SF, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    a, _ = sf.read(f, dtype='float32', always_2d=True); return a


ST = {  # bpm, gamme, accords (degrés), mélodie, accompagnement, basse, batterie
    'playful': (116, 60, 'maj', [0, 5, 3, 4, 0, 5, 1, 4], (71, 74, 50), (45, 82, 80), (58, 78, 60), 'wood'),
    'sneaky': (98, 57, 'min', [0, 0, 5, 4, 0, 3, 5, 4], (70, 78, 74), (45, 84, 48), (32, 92, 60), 'finger'),
    'tense': (126, 50, 'min', [0, 5, 0, 4, 0, 5, 3, 4], (60, 58, 70), (44, 82, 50), (43, 86, 60), 'tom'),
    'happy': (124, 55, 'maj', [0, 4, 5, 3, 0, 4, 3, 4], (78, 62, 76), (24, 92, 46), (32, 88, 60), 'clap'),
    'epic': (112, 53, 'maj', [0, 5, 3, 4, 0, 2, 3, 4], (56, 74, 70), (48, 80, 44), (58, 86, 60), 'march'),
    'dreamy': (84, 60, 'maj', [0, 3, 5, 3, 0, 2, 3, 4], (10, 82, 78), (46, 88, 44), (89, 72, 60), None),
    'sad': (72, 57, 'min', [0, 3, 5, 4, 0, 3, 4, 0], (42, 84, 60), (0, 72, 50), (43, 70, 60), None),
    'jazzy': (128, 55, 'maj', [0, 5, 1, 4, 2, 5, 1, 4], (66, 66, 78), (0, 78, 46), (32, 98, 60), 'swing')}
SC = {'maj': [0, 2, 4, 5, 7, 9, 11], 'min': [0, 2, 3, 5, 7, 8, 10]}


def music(style):
    bpm, root, mode, ch, mel, acc, bas, dr = ST[style]; sc = SC[mode]; r = random.Random(style); N = []; deg = lambda d: root + sc[d % 7] + 12 * (d // 7)
    mot = [[(q, r.choice((0, 2, 4, 2, 7)) + r.choice((0, 0, 1, -1))) for q in pat] for pat in ([0, 1, 1.5, 2, 3], [0, .5, 1, 2, 2.5, 3], [0, 1.5, 2, 3.5], [.5, 1, 1.5, 2.5, 3])]
    sw = (lambda t: t + (.16 if t % 1 == .5 else 0)) if dr == 'swing' else (lambda t: t)
    for bar in range(32):
        d = ch[bar % 8]; b = bar * 4; sec = (bar // 8)
        for i, q in enumerate((0, 2) if dr not in ('swing',) else (0, 1, 2, 3)):
            n = deg(d + ([0, 4] if dr != 'swing' else [0, 2, 4, 5])[i]) - (24 if root > 54 else 12); N.append((2, b + q, .9 if dr else 1.9, n, 92))
        if dr == 'swing': [N.append((1, b + sw(q), .4, deg(d + k), 62)) for q in (1, 2.5) for k in (2, 4, 6)]
        elif style in ('dreamy',): [N.append((1, b + q * .5, 1, deg(d + [0, 2, 4, 7, 9, 7, 4, 2][q]), 66)) for q in range(8)]
        elif style in ('sad',): [N.append((1, b + q, 1.8, deg(d + k), 58)) for q in (0, 2) for k in (0, 2, 4)]
        elif style == 'tense': [N.append((1, b + q * .5, .45, deg(d + (0, 2)[q % 2]), 70 + (q % 4 == 0) * 22)) for q in range(8)]
        elif style == 'epic': [N.append((1, b, 3.9, deg(d + k), 70)) for k in (0, 2, 4)]
        else: [N.append((1, b + q + (0 if style != 'happy' else 0), .3, deg(d + k), 76)) for q in ((1, 3) if style != 'happy' else (0, 1, 1.5, 2.5, 3)) for k in (0, 2, 4)]
        if sec != 2 or style in ('epic', 'dreamy'):
            m = mot[(bar % 4) if bar % 4 != 2 else 0]
            if bar % 8 < 7 and not (style in ('tense', 'sneaky', 'sad') and bar % 2 == 1): [N.append((0, b + sw(q), .45 if dr else .95, deg(d + k + (0 if sec != 3 else 2)) + (12 if root < 58 else 0), 74 + r.randint(-6, 8))) for q, k in m]
        D = lambda t, n, v: N.append((9, b + t, .2, n, v))
        if dr == 'wood': [D(q, 76 if q % 2 else 77, 58) for q in (1, 2.5, 3)]; [D(q, 70, 42) for q in np.arange(0, 4, .5)]; D(0, 36, 62)
        if dr == 'finger': D(1, 37, 58); D(3, 37, 58); [D(q, 42, 34) for q in range(4)]
        if dr == 'tom': [D(q, n, v) for q, n, v in ((0, 41, 92), (1.5, 41, 60), (2, 45, 78), (3, 43, 70), (3.5, 41, 60))]; [D(q, 42, 40) for q in np.arange(0, 4, .5)]
        if dr == 'clap': D(1, 39, 62); D(3, 39, 62); D(0, 36, 80); D(2, 36, 74); [D(q, 70, 46) for q in np.arange(0, 4, .5)]
        if dr == 'march': [D(q, 38, v) for q, v in ((0, 80), (1, 50), (1.5, 44), (2, 74), (3, 50), (3.5, 60))]; D(0, 36, 90); D(2, 36, 70)
        if dr == 'swing': [D(q, 51, v) for q, v in ((0, 52), (1, 62), (1.66, 44), (2, 52), (3, 62), (3.66, 44))]; D(1, 44, 50); D(3, 44, 50)
    pr = {0: mel, 1: acc, 2: bas, 9: (0, 78, 64)}; a = midi('mus_' + style, bpm, N, pr); L = int(32 * 4 * 60 / bpm * SR); a = a[:L + SR].copy(); a[:SR] += 0; loop = a[:L]; loop[:SR] += a[L:L + SR][:SR] if len(a) >= L + SR else 0
    return loop / (np.sqrt((loop ** 2).mean()) + 1e-6) * .1


def T(d): return np.arange(int(d * SR)) / SR
def nz(d): return np.random.RandomState(3).randn(int(d * SR)).astype(np.float32)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def sweep(f0, f1, d, p=1): t = T(d); f = f0 + (f1 - f0) * (t / d) ** p; return np.sin(2 * np.pi * np.cumsum(f) / SR)
def ex(d, k): return np.exp(-T(d) * k)
def seq(name, bpm, notes, prog): return midi('fx_' + name, bpm, notes, {0: (prog, 110, 64), 9: (0, 110, 64)})
def _meow(p=1.):
    d = .62; t = T(d); f = np.interp(t, [0, .14, .34, d], [520 * p, 860 * p, 780 * p, 430 * p]) * (1 + .012 * np.sin(2 * np.pi * 7 * t)); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1
    e = np.interp(t, [0, .07, .4, d], [0, 1, .8, 0]); return (bp(x, 700, 1500) * np.interp(t, [0, .12, d], [.3, 1, .4]) + .7 * bp(x, 1500, 3200) * np.interp(t, [0, .2, .4, d], [.1, 1, .5, .1]) + .25 * np.sin(2 * np.pi * ph)) * e
FXS = {
    'pop': lambda: sweep(320, 1100, .09) * ex(.09, 18), 'boing': lambda: sum(sweep(130, 330, .7, .5) * ex(.7, 4) * (1 + .6 * np.sin(2 * np.pi * 14 * T(.7))) for _ in (1,)),
    'whoosh': lambda: bp(nz(.5), 400, 2600) * np.sin(np.pi * T(.5) / .5) ** 2, 'thud': lambda: sweep(130, 42, .4, .4) * ex(.4, 9) + .3 * bp(nz(.4), 80, 900) * ex(.4, 28),
    'gavel': lambda: np.concatenate([(sweep(420, 190, .22) * ex(.22, 24) + .6 * bp(nz(.22), 500, 3000) * ex(.22, 50))] * 3), 'whistle': lambda: np.sin(2 * np.pi * np.cumsum(2350 + 130 * np.sign(np.sin(2 * np.pi * 26 * T(.75)))) / SR) * np.minimum(1, (0.75 - T(.75)) * 9) * .5,
    'siren': lambda: np.sin(2 * np.pi * np.cumsum(800 + 280 * np.sin(2 * np.pi * 1.6 * T(1.9))) / SR) * .5 * np.minimum(1, (1.9 - T(1.9)) * 5), 'zap': lambda: np.sign(sweep(1900, 90, .45)) * ex(.45, 7) * .4 + bp(nz(.45), 2000, 8000) * ex(.45, 12) * .4,
    'slide': lambda: sweep(420, 1500, .7) * .5 * np.sin(np.pi * T(.7) / .7) ** .5, 'fall': lambda: sweep(1700, 240, 1.2) * .45 * np.interp(T(1.2), [0, .05, 1.1, 1.2], [0, 1, 1, 0]), 'splash': lambda: bp(nz(1.), 500, 6000) * ex(1., 5),
    'meow': lambda: _meow(), 'meow2': lambda: _meow(1.28), 'hiss': lambda: bp(nz(.8), 3000, 9500) * np.interp(T(.8), [0, .08, .5, .8], [0, 1, .7, 0]), 'purr': lambda: bp(nz(1.8), 60, 420) * (np.sin(2 * np.pi * 24 * T(1.8)) > 0) * np.sin(np.pi * T(1.8) / 1.8) * 1.6,
    'alarm': lambda: np.sign(np.sin(2 * np.pi * 880 * T(1.4))) * (np.sin(2 * np.pi * 4 * T(1.4)) > 0) * .3, 'type': lambda: np.concatenate([bp(nz(.07), 1800, 6000) * ex(.07, 90) for _ in range(12)]), 'crash': lambda: bp(nz(1.4), 300, 9000) * ex(1.4, 4) + np.pad(sweep(130, 40, .4) * ex(.4, 9), (0, int(1.4 * SR) - int(.4 * SR))),
    'steps': lambda: np.concatenate([bp(nz(.22), 150, 1100) * ex(.22, 45) for _ in range(6)]), 'rip': lambda: bp(nz(.5), 1500, 7000) * (np.random.RandomState(1).rand(int(.5 * SR)) > .5) * .8,
    'ding': lambda: seq('ding', 120, [(0, 0, 2, 84, 110), (0, .02, 2, 88, 90)], 9), 'bell': lambda: seq('bell', 60, [(0, 0, 2, 55, 120), (0, 1.1, 2, 55, 110)], 14), 'tada': lambda: seq('tada', 150, [(0, 0, .4, 60, 110), (0, 0, .4, 64, 110), (0, 0, .4, 67, 110), (0, .5, 2, 65, 120), (0, .5, 2, 69, 120), (0, .5, 2, 72, 120)], 61),
    'wah': lambda: seq('wah', 110, [(0, 0, .8, 58, 110), (0, 1, .8, 57, 110), (0, 2, .8, 56, 110), (0, 3, 2.2, 55, 115)], 57), 'roll': lambda: seq('roll', 120, [(9, i * .07, .1, 38, 40 + i * 2) for i in range(36)] + [(9, 2.6, 1, 49, 120), (9, 2.6, 1, 36, 120)], 0),
    'clap': lambda: seq('clap', 60, [(0, 0, 2.6, 60, 120)], 126), 'phone': lambda: seq('phone', 60, [(0, 0, 1.2, 72, 120)], 124), 'hit': lambda: seq('hit', 120, [(0, 0, 1.5, 48, 120)], 55), 'xylo': lambda: seq('xylo', 240, [(0, i * .5, .5, 72 + n, 110) for i, n in enumerate((0, 4, 7, 12, 16, 19, 24))], 13),
    'xylod': lambda: seq('xylod', 240, [(0, i * .5, .5, 96 - n, 110) for i, n in enumerate((0, 5, 8, 12, 17, 20, 24))], 13), 'tick': lambda: seq('tick', 120, [(9, i, .2, 76 if i % 2 else 77, 90) for i in range(6)], 0), 'cash': lambda: seq('cash', 200, [(9, 0, .2, 81, 120), (0, .2, 1, 91, 100), (0, .5, 1.5, 96, 110)], 9), 'birds': lambda: seq('birds', 60, [(0, 0, 2, 72, 110)], 123), 'harp': lambda: seq('harp', 200, [(0, i * .22, 2, 60 + 12 * (i // 7) + [0, 2, 4, 5, 7, 9, 11][i % 7], 90) for i in range(21)], 46)}
_c = {}
def fx(n):
    if n not in _c:
        a = np.asarray(FXS[n](), np.float32); a = np.stack([a, a], 1) if a.ndim == 1 else a; q = np.where(np.abs(a).max(1) > .003)[0]; a = a[:q[-1] + 1] if len(q) else a
        if len(a) > 3.2 * SR: a = a[:int(3.2 * SR)].copy(); a[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]
        _c[n] = a / np.abs(a).max() * .32
    return _c[n]

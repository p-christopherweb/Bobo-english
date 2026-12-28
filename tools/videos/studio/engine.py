import skia, shlex, re, math, hashlib, os, sys, json, subprocess, numpy as np, zlib
from draw import *; import bgs
FPS = 24; GY = 930; SR = 24000
ROOT = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(ROOT, '..', 'work'); os.makedirs(WORK + '/tts', exist_ok=True)
VO = {'N': ('am_puck', .97, 1), 'zef': ('am_liam', 1.08, 1.07), 'lila': ('af_heart', 1.08, 1), 'maire': ('bm_george', 1.05, .93), 'flic': ('am_onyx', 1.05, .95),
      'mamie': ('bf_emma', .98, 1.08), 'prof': ('bm_fable', 1.12, 1.04), 'juge': ('bm_lewis', 1., .9), 'gars': ('am_eric', 1.08, 1), 'dame': ('af_bella', 1.1, 1.02),
      'louche': ('am_echo', .98, .9), 'patron': ('am_fenrir', 1.02, .9), 'minou': ('bf_isabella', 1.08, 1.08), 'noiraud': ('am_michael', 1.06, 1.1), 'reine': ('bf_alice', .98, 1.02),
      'ombre': ('am_adam', 1.0, .94), 'grav': ('am_onyx', .95, .84), 'chien': ('am_santa', 1.15, 1.1), 'tv': ('af_nova', 1.12, 1)}
_K = None


def tts(who, txt):
    v, sp, pit = VO[who]; h = hashlib.md5(f'{v}{sp}{pit}{txt}'.encode()).hexdigest()[:16]; f = f'{WORK}/tts/{h}.npy'
    if os.path.exists(f): return np.load(f)
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro; q = ROOT + '/../voice/'; _K = Kokoro(q + 'kokoro.onnx', q + 'voices.bin')
    a, sr = _K.create(txt, voice=v, speed=sp / pit, lang='en-gb' if v[0] == 'b' else 'en-us')
    a = np.asarray(a, np.float32).squeeze()
    if pit != 1: a = np.interp(np.arange(0, len(a), pit), np.arange(len(a)), a).astype(np.float32)
    ab = np.convolve(np.abs(a), np.ones(480) / 480, 'same'); w = np.where(ab > .006)[0]
    if len(w): a = a[max(0, w[0] - 480):w[-1] + 1400]
    ac = a[np.abs(a) > .01]; a = a * (.13 / (np.sqrt((ac ** 2).mean()) + 1e-6)); np.save(f, a); return a


POSES = {'idle', 'talk', 'point', 'up', 'wave', 'cheer', 'panic', 'think', 'shrug', 'hips', 'cross', 'salute', 'hold', 'give', 'face', 'float', 'type', 'pray', 'push', 'dance', 'sit', 'sleep', 'sneak'}
MOODS = {'normal', 'happy', 'sad', 'angry', 'shock', 'smug', 'sleepy', 'scared', 'love', 'dizzy', 'joy', 'bored', 'zzz'}
FX = {'floaty', 'fall', 'spin', 'rain', 'orbit', 'jump', 'wobble', 'flip', 'back', 'rise'}


def item(s):
    tk = shlex.split(s); n = tk[0]; d = dict(name=n, x=0., y=0., s=1., rot=0., at=0., pose='idle', mood='normal', face=None, x1=None, y1=None, s1=None, a=None, hold=None, fx=set(), out=99.)
    for q in tk[1:]:
        if re.fullmatch(r'-?\d+(\.\d+)?', q): d['x'] = float(q)
        elif q in ('L', 'R'): d['face'] = -1 if q == 'L' else 1
        elif q in POSES: d['pose'] = q
        elif q in MOODS: d['mood'] = 'sleep' if q == 'zzz' else q
        elif q in FX: d['fx'].add(q)
        elif q[0] == '>': d['x1'] = float(q[1:])
        elif q[:2] == 'y>': d['y1'] = float(q[2:])
        elif q[:2] == 's>': d['s1'] = float(q[2:])
        elif q[0] == '@': d['at'] = float(q[1:])
        elif q[0] == '=': d['out'] = float(q[1:])
        elif '=' in q:
            k, v = q.split('=', 1); assert k in ('y', 's', 'rot', 'a', 'hold'), q; d[k] = v if k in ('a', 'hold') else float(v)
        else: raise ValueError(f'jeton inconnu {q!r} dans {s!r}')
    if ':' in n and n[1] == ':': d['kind'], d['key'] = n[0], n[2:]
    elif n in ('lt', 'cap'): d['kind'] = n; d['a'] = tk[1] if d['a'] is None else d['a']
    else: assert n in CAST, n; d['kind'] = 'a'
    if d['kind'] == 'p': assert d['key'] in PROPS, d['key']
    if d['kind'] == 'e': emo(d['key'])
    if d['hold'] and d['hold'] not in PROPS: emo(d['hold'])
    if d['kind'] == 'p' and d['a'] and d['key'] in ('ban', 'ok', 'podium'): emo(d['a'])
    if d['kind'] == 'a' and d['face'] is None: d['face'] = (1 if d['x1'] > d['x'] else -1) * (-1 if 'back' in d['fx'] else 1) if d['x1'] is not None else (1 if d['x'] <= 0 else -1)
    return d


def items(s):
    out = []
    for q in re.split(r';\s*', s.strip()):
        if not q: continue
        if q.startswith('crowd'):
            _, po, mo, *r = (q.split(':') + ['cheer', 'joy'])[:4] if q.count(':') >= 2 else ('', 'cheer', 'joy'); 
            pp = q.split(':'); ex = pp[3].split(',') if len(pp) > 3 else EXTRAS; m = len(ex)
            for i, e in enumerate(ex): out.append(item(f'{e} {int(-800 + 1600 * i / max(1, m - 1))} {po} {mo} y={-30 if i % 2 else 0}'))
        else: out.append(item(q))
    return out


TITLE = {}


def parse(path):
    shots = []; bg = None; st = None; mus = None
    for ln, l in enumerate(open(path), 1):
        l = l.strip()
        if not l: continue
        if l.startswith('#'):
            if l.startswith('#music'): mus = l.split()[1]
            if l.startswith('#title'): TITLE[path] = l[7:]
            continue
        try:
            f = [q.strip() for q in l.split(' | ')]; assert 4 <= len(f) <= 5, 'champs'
            bg = bg if f[0] == '-' else f[0]
            if f[2] != '-': st = f[2]; its = items(st)
            else:
                its = items(st)
                for i in its:
                    if i['x1'] is not None: i['x'], i['x1'] = i['x1'], None
                    if i['y1'] is not None: i['y'], i['y1'] = i['y1'], None
                    i['at'] = 0
            ut = []
            if f[3][0] != '_':
                for u in f[3].split(' // '):
                    w, t = u.split(':', 1); assert w in VO, w; ut.append((w, t.strip()))
            shots.append(dict(ln=ln, bg=bg, cam=f[1], items=its, ut=ut, sil=float(f[3][1:]) if f[3][0] == '_' else 0, sfx=f[4] if len(f) > 4 else '', music=mus, title='', raw=l + bg + st))
        except Exception as e: raise SystemExit(f'{path}:{ln}: {type(e).__name__} {e}\n  {l}')
    return shots


def build(shots):
    """Durées réelles issues de l'audio."""
    T = 0
    for s in shots:
        t = .12; s['au'] = []
        for w, tx in s['ut']:
            a = tts(w, tx); s['au'].append((t, w, tx, a)); t += len(a) / SR + .27
        t += .22 if s['ut'] else s['sil']
        s['n'] = max(12, round(t * FPS)); s['t0'] = T / FPS; s['dur'] = s['n'] / FPS; T += s['n']
    return T / FPS


def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def pos(i, t, D):
    u = max(0, min(1, (t - i['at']) / max(.1, D - i['at']))); x = i['x'] + ((i['x1'] - i['x']) * u if i['x1'] is not None else 0); y = i['y']
    if i['y1'] is not None: y += (i['y1'] - y) * (u * u if 'fall' in i['fx'] else ease(u))
    return x, y


def cams(s):
    """Découpe automatique : gros plans sur qui parle, recadrage des longs plans."""
    D = s['dur']; act = {i['name']: i for i in s['items'] if i['kind'] == 'a'}; cam = s['cam'].split('+')[0]; seed = zlib.crc32(s['raw'].encode())

    def head(n, t):
        i = act[n]; x, y = pos(i, t, D); k = CAST[n].get('scale', 1) * i['s']; return x, GY + y - 300 * k

    def mk(kind, t0, t1, n=None):
        xs = [pos(i, (t0 + t1) / 2, D)[0] for i in act.values()] or [0]; mx = sum(xs) / len(xs); mx = max(-350, min(350, mx))
        ys = [pos(i, (t0 + t1) / 2, D)[1] for i in act.values() if 'fall' not in i['fx']] or [0]; up = max(-160, min(0, min(ys) + 290)); my = 700 + min(0, sum(ys) / len(ys) + 40)
        if kind == 'wide': return (t0, t1, 1.0, 0, 540 + up, 1.08, 0, 560 + up)
        if kind == 'fix': return (t0, t1, 1.0, 0, 540, 1.0, 0, 540)
        if kind == 'out': return (t0, t1, 1.55, mx, 700, 1.0, 0, 540)
        if kind == 'mid': return (t0, t1, 1.35, mx, my - 10, 1.46, mx, my)
        if kind == 'pan': return (t0, t1, 1.22, -230, 640, 1.22, 230, 640)
        if kind == 'panL': return (t0, t1, 1.22, 230, 640, 1.22, -230, 640)
        if kind == 'up': return (t0, t1, 1.3, 0, 720, 1.3, 0, 330)
        if kind == 'down': return (t0, t1, 1.3, 0, 330, 1.3, 0, 720)
        if kind == 'close':
            x0, y0 = head(n, t0); x1, y1 = head(n, t1); f = act[n]['face'] * 70; z = 1.85 + (seed % 3) * .09
            return (t0, t1, z, x0 + f, y0 + 45, z * 1.07, x1 + f, y1 + 45)
    if cam.startswith('close:'): return [mk('close', 0, D, cam[6:])]
    base = 'wide' if cam == 'auto' else cam.rstrip('!')
    if cam.endswith('!') or not s['ut']: return [mk(base, 0, D)]
    out = []
    for k, (t, w, tx, a) in enumerate(s['au']):
        t0 = 0 if k == 0 else t - .1; t1 = D if k == len(s['au']) - 1 else s['au'][k + 1][0] - .1; L = t1 - t0
        if w in act: 
            if k == 0 and L > 2.6 and len(act) > 1: out += [mk('mid', t0, t0 + 1.0), mk('close', t0 + 1.0, t1, w)]
            else: out.append(mk('close', t0, t1, w))
        elif L > 5.2 and base in ('wide', 'mid') and act and not any(i['kind'] in 'pe' and (i['x1'] is not None or i['kind'] == 'p' and i['key'] in ('board', 'car', 'screen')) for i in s['items']) and s['bg'][:5] != 'burst':
            c = t0 + L * (.5 + .06 * (seed % 3 - 1)); ns = list(act); n = ns[(seed >> 3) % len(ns)]
            alt = mk('close', c, t1, n) if act[n]['pose'] != 'float' and (seed >> 5) % 2 and act[n]['x1'] is None else mk('mid' if base == 'wide' else 'wide', c, t1); out += [mk(base, t0, c), alt]
        else: out.append(mk(base, t0, t1))
    return out


_vig = None
def vig():
    global _vig
    if _vig is None:
        _vig = skia.Paint(); _vig.setShader(skia.GradientShader.MakeRadial((960, 540), 1180, [0x00000000, 0x00000000, 0x5A100830], [0, .62, 1]))
    return _vig


def env_at(s, t):
    for t0, w, tx, a in s['au']:
        if t0 <= t < t0 + len(a) / SR:
            i = int((t - t0) * SR); q = a[max(0, i - 500):i + 500]; return w, float(min(1, max(0, (np.sqrt((q ** 2).mean()) - .015) * 6.2)))
    return None, 0


def scene(c, s, t):
    """Acteurs et objets, en coordonnées du monde ; renvoie les bandeaux."""
    D = s['dur']
    who, op = env_at(s, t); over = []
    for k, i in enumerate(s['items']):
        if t < i['at'] or t > i['out']: continue
        a = t - i['at']; pp = 1.
        if i['at'] > 0 or (i['kind'] != 'a' and s['bg'][:5] == 'burst'):
            q = min(1, a / .28); pp = max(.01, 1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2)
        if i['kind'] in ('lt', 'cap'): over.append((i, a)); continue
        x, y = pos(i, t, D); sc = i['s'] + ((i['s1'] - i['s']) * ease(t / D) if i['s1'] else 0); rot = i['rot']; fx = i['fx']
        if 'floaty' in fx: y += 26 * math.sin(t * 1.6 + k * 1.7); rot += 9 * math.sin(t * 1.1 + k); x += 14 * math.sin(t * .8 + k * 2)
        if i['pose'] == 'float': y += 24 * math.sin(t * 1.5 + k * 2.1); rot += 7 * math.sin(t * .9 + k * 1.3)
        if 'spin' in fx: rot += t * 200
        if 'flip' in fx: rot += t * 75
        if 'jump' in fx: y -= abs(math.sin(t * 6 + k)) * 60
        if 'wobble' in fx: rot += 8 * math.sin(t * 8 + k)
        X, Y = x, GY + y
        if i['kind'] == 'a':
            sp = (i['x1'] - i['x']) / max(.1, D - i['at']) if i['x1'] is not None and i['pose'] not in ('float', 'sit') else 0; tk = who == i['name']
            po = 'talk' if tk and i['pose'] == 'idle' and not i['hold'] and not sp else i['pose']
            actor(c, i['name'], X, Y, t, po, i['mood'], i['face'], sp, op if tk else 0, sc * pp, rot, i['hold'], None, k * 1.9, op if tk else 0)
        elif i['kind'] == 'p':
            c.save(); c.translate(X, Y); c.rotate(rot); c.scale(sc * pp * (-1 if i['face'] == -1 else 1), sc * pp); PROPS[i['key']](c, a if i['key'] == 'lever' else t, i['a']); c.restore()
        else:
            if 'rain' in fx:
                for j in range(26):
                    h = (j * 0.618) % 1; v = ((t * (.35 + .25 * h) + j * .37) % 1); yy = v * 1300 - 180 if 'rise' not in fx else 1120 - v * 1300; emoji(c, i['key'], -1200 + (j * 397) % 2400, yy, 120 * sc, t * 90 * (1 if j % 2 else -1) + j * 40)
            elif 'orbit' in fx:
                for j in range(8): q = t * 1.1 + j * math.pi / 4; emoji(c, i['key'], X + math.cos(q) * 420 * sc, Y + math.sin(q) * 300 * sc, 130, 0)
            else: emoji(c, i['key'], X, Y - (80 * sc if i['y'] == 0 else 0), 160 * sc * pp, rot)
    return over


def frame(c, s, cam, t):
    D = s['dur']; cu = next((q for q in cam if q[0] <= t < q[1]), cam[-1]); u = ease((t - cu[0]) / max(.01, cu[1] - cu[0])) if cu[2] > cu[5] else (t - cu[0]) / max(.01, cu[1] - cu[0])
    z = cu[2] + (cu[5] - cu[2]) * u; cx = cu[3] + (cu[6] - cu[3]) * u; cy = cu[4] + (cu[7] - cu[4]) * u
    hw, hh = 960 / z, 540 / z; cx = max(-1290 + hw, min(1290 - hw, cx)); cy = max(-150 + hh, min(1150 - hh, cy))
    if '+shake' in s['cam']: cx += 13 * math.sin(t * 61); cy += 11 * math.sin(t * 53 + 1)
    rz = {'+dutch': 5}.get('+dutch' if '+dutch' in s['cam'] else '', 0)
    if '+roll' in s['cam']: rz = 180 * ease(t / D * 1.2)
    if '+flip' in s['cam']: rz = 180
    if '+roll' in s['cam']:
        q = math.radians(rz); co, si = abs(math.cos(q)), abs(math.sin(q)); cx, cy = 0, 500; z = max(z, 1.02 * (960 * co + 540 * si) / 1300, 1.02 * (960 * si + 540 * co) / 660)
    far, main = bgs.get(s['bg'])
    c.clear(INK); c.save(); c.translate(960, 540); c.rotate(rz)
    if rz and abs(rz) < 20: c.scale(1.1, 1.1)
    c.scale(z, z)
    dst = lambda dx=0, dy=0: skia.Rect.MakeXYWH(-1300 + dx, -160 + dy, 2600, 1320)
    c.translate(-cx, -cy)
    if far: c.drawImageRect(far, dst(cx * .45, (cy - 540) * .25), LIN)
    if s['bg'][:5] == 'burst': c.save(); c.translate(0, 540); c.rotate(math.sin(t * .7) * 6); c.scale(1.25, 1.25); c.translate(0, -540); c.drawImageRect(main, dst(), LIN); c.restore()
    else: c.drawImageRect(main, dst(), LIN)
    over = scene(c, s, t)
    c.restore()
    if s['bg'].endswith('.night') and s['bg'][:5] not in ('burst', 'shop.'): c.drawRect(skia.Rect.MakeWH(1920, 1080), skia.Paint(Color=0xFFC4C2F4, BlendMode=skia.BlendMode.kMultiply))
    if s['bg'].endswith('.sunset') and s['bg'][:5] not in ('burst', 'shop.'): c.drawRect(skia.Rect.MakeWH(1920, 1080), skia.Paint(Color=0xFFFFE2DC, BlendMode=skia.BlendMode.kMultiply))
    c.drawRect(skia.Rect.MakeWH(1920, 1080), vig())
    for i, a in over:
        q = ease(a / .3); fo = 1 - ease((t - D + .2) / .2) if D > 1.5 else 1
        if i['kind'] == 'lt':
            n, r = (i['a'].split('|') + [''])[:2]; c.save(); c.translate(-900 * (1 - q), 0); shape(c, P((70, 850), (850, 850), (815, 1000), (70, 1000)), 'ffd43b', 8, 0); text(c, n, 105, 921, 66, '241a4a', maxw=680, align=1); text(c, r, 105, 976, 42, '7a2f8f', maxw=670, align=1); c.restore()
        else:
            f = skia.Font(TF, 92); w = min(1700, f.measureText(i['a'])); c.save(); c.translate(960, 130 - 260 * (1 - q)); c.rotate(-1.5); shape(c, R(-w / 2 - 50, -76, w + 100, 146, 26), 'ffffff', 9, 0); text(c, i['a'], 0, 32, 92, 'e6396a', maxw=1700); c.restore()
    if s.get('iris') and t < .45:
        q = ease(t / .45); pa = skia.Path(); pa.addRect(skia.Rect.MakeWH(1920, 1080)); pa.addCircle(960, 560, 1150 * q); pa.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(pa, F('1a1040'))


def render_shot(job):
    s, f = job
    if os.path.exists(f): return f
    su = skia.Surface(np.zeros((1080, 1920, 4), np.uint8)); arr = np.zeros((1080, 1920, 4), np.uint8); su = skia.Surface(arr); cam = cams(s)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '1', '-g', '48', '-f', 'mp4', f + '.tmp'], stdin=subprocess.PIPE)
    c = su.getCanvas()
    for n in range(s['n']): frame(c, s, cam, n / FPS); su.flushAndSubmit() if hasattr(su, 'flushAndSubmit') else None; p.stdin.write(arr.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(f + '.tmp', f); return f

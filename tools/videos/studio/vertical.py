"""Version 9:16 : cadrage refait pour chaque plan, titre en haut, sous-titres synchronisés en bas."""
import skia, re, math, os, subprocess, numpy as np
import engine as en, bgs
from draw import *
W, H, TOP, BOT = 1080, 1920, 210, 330; AH = H - TOP - BOT
PW = {'sock': 190, 'dessin': 700, 'well': 420, 'card': 1120, 'news': 840, 'board': 480, 'screen': 660, 'plate': 600, 'desk': 420, 'table': 360, 'sofa': 540, 'bed': 520, 'car': 500, 'paper': 520, 'cal': 380, 'bench': 380, 'cage': 340, 'stand': 540, 'machine': 380}
MOTIF = {'net', 'bars'}


def ext(i, t, D):
    """Étendue horizontale d'un élément à l'instant t."""
    x, _ = en.pos(i, t, D)
    if i['kind'] == 'a': w = 250 * i['s']
    elif i['kind'] == 'e': w = (1000 if 'orbit' in i['fx'] else 175) * i['s']
    elif i['key'] == 'big':
        w = 0
        for l in (i['a'] or '').split('/'): w = max(w, skia.Font(TF, 230 if '/' not in i['a'] else 195).measureText(l))
        w = min(1600, w) * i['s']
    else: w = PW.get(i['key'], 260) * i['s']
    return x - w / 2, x + w / 2


def view(s, cu, t):
    """Centre et largeur visibles, à partir du cadrage 16:9."""
    D = s['dur']; its = [i for i in s['items'] if i['kind'] in 'aep' and not (i['kind'] == 'p' and i['key'] in MOTIF) and 'rain' not in i['fx'] and i['at'] <= cu[1] and i['out'] > cu[0]]
    burst = s['bg'].startswith('burst'); tm = (cu[0] + cu[1]) / 2; z = cu[2]
    if z > 1.6 and not burst:   # gros plan : même centre, plus serré
        return cu[3], cu[4], 880 / (z / 1.85), cu[6], cu[7], 820 / (z / 1.85)
    e = [ext(i, q, D) for i in its for q in ((cu[0], tm, cu[1]) if i['x1'] is None or abs(i['x1'] - i['x']) < 500 else (tm,))]
    lim = 1 if burst else 1290
    if not burst: e = [q for q in e if q[1] > -960 and q[0] < 960]
    if not e: return 0, 540, 1150, 0, 540, 1080
    a, b = min(q[0] for q in e), max(q[1] for q in e); w = b - a + 70; mx = 1720 if burst else 1240; c = (a + b) / 2
    if w > mx:              # trop large : on suit le personnage principal, avec un panoramique
        w = mx; lo, hi = a + mx / 2 - 60, b - mx / 2 + 60
        act = [i for i in its if i['kind'] == 'a']; mv = [i for i in act if i['x1'] is not None]
        if mv: c0, c1 = (max(lo, min(hi, en.pos(mv[0], q, D)[0])) for q in (cu[0], cu[1]))
        else: c0, c1 = lo, hi
    else: c0 = c1 = c
    w = max(w, 900 if burst else 760); cy = 540 if burst else 930 - w * AH / W / 2 + 90 + (cu[4] - 540 if z <= 1.01 else min(0, cu[4] - 690))
    if not burst: cy = max(-160 + w * AH / W / 2 - 60, cy) if w * AH / W < 1320 else 500
    return c0, cy, w, c1, cy, w * .95


def chunks(tx, a):
    """Sous-titres : coupe aux ponctuations, puis cale chaque coupure sur la vraie pause la plus proche dans l'audio."""
    ps = [p.strip() for p in re.findall(r'[^,.!?:;]+[,.!?:;…]*', tx) if re.search(r'\w', p)] or [tx]; out = []
    for p in ps:
        w = p.split()
        if out and len(out[-1].split()) + len(w) <= 5 and out[-1][-1] in ',:;': out[-1] += ' ' + p; continue
        k = max(1, math.ceil(len(w) / 7)); n = math.ceil(len(w) / k); out += [' '.join(w[i:i + n]) for i in range(0, len(w), n)]
    L = len(a) / en.SR; tot = sum(len(o) + 2 for o in out); e = np.sqrt(np.convolve(a ** 2, np.ones(960) / 960, 'same'))[::240]; low = e < .022
    gaps = []; i = 0
    while i < len(low):
        if low[i]:
            j = i
            while j < len(low) and low[j]: j += 1
            if j - i >= 6 and i > 5 and j < len(low) - 5: gaps.append(((i + j) / 2 * .01, (j - i)))
            i = j
        else: i += 1
    b = [0]; acc = 0
    for q in out[:-1]:
        acc += len(q) + 2; g = acc / tot * L; c = [(abs(x - g) - min(.25, d * .01), x) for x, d in gaps if abs(x - g) < .7 and x > b[-1] + .25]; b.append(min(c)[1] if c and q[-1] in ',.!?:;…' else max(b[-1] + .2, g))
    return list(zip(b, b[1:] + [L + .25], out))


def clampbg(c, im, dx, vis):
    """Décor, prolongé par ses pixels de bord là où l'image s'arrête (bien plus rapide qu'un shader)."""
    w, h = im.width(), im.height(); x0, y0 = -1300 + dx, -160; x1, y1 = x0 + w / bgs.K, y0 + h / bgs.K; e = .75
    xs = ((-2600, x0 + e, 0, 1), (x0, x1, 0, w), (x1 - e, 2600, w - 1, w)); ys = ((-1500, y0 + e, 0, 1), (y0, y1, 0, h), (y1 - e, 2800, h - 1, h))
    for i, j in ((0, 0), (2, 0), (0, 2), (2, 2), (1, 0), (1, 2), (0, 1), (2, 1), (1, 1)):
        X, Y = xs[i], ys[j]
        if X[1] <= vis[0] or X[0] >= vis[2] or Y[1] <= vis[1] or Y[0] >= vis[3]: continue
        c.drawImageRect(im, skia.Rect.MakeLTRB(X[2], Y[2], X[3], Y[3]), skia.Rect.MakeLTRB(X[0], Y[0], X[1], Y[1]), LIN)


def frame(c, s, cam, t, title):
    cu = next((q for q in cam if q[0] <= t < q[1]), cam[-1]); u = (t - cu[0]) / max(.01, cu[1] - cu[0])
    x0, y0, w0, x1, y1, w1 = cu[8]; cx, cy, vw = x0 + (x1 - x0) * en.ease(u), y0 + (y1 - y0) * u, w0 + (w1 - w0) * u; k = W / vw; D = s['dur']; burst = s['bg'].startswith('burst')
    if '+shake' in s['cam']: cx += 11 * math.sin(t * 61); cy += 10 * math.sin(t * 53 + 1)
    rz = 180 * en.ease(t / D * 1.2) if '+roll' in s['cam'] else 180 if '+flip' in s['cam'] else 0
    if '+roll' in s['cam']: cx, cy = 0, 500; k = max(k, W / 900)
    if not burst: cx = max(-1290 + vw / 2, min(1290 - vw / 2, cx))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, TOP, W, AH)); c.clear(INK); c.translate(W / 2, TOP + AH / 2); c.rotate(rz)
    far, main = bgs.get(s['bg'])
    if burst:
        c.save(); c.rotate(math.sin(t * .7) * 6 + 20); c.scale(1.35, 1.35); c.translate(0, -540); c.drawImageRect(main, skia.Rect.MakeXYWH(-1300, -160, 2600, 1320), LIN); c.restore()
    c.scale(k, k); c.translate(-cx, -cy)
    if not burst:
        for im, dx in ((far, cx * .45), (main, 0)):
            if not im: continue
            clampbg(c, im, dx, (cx - vw * .75, cy - AH / k * .75, cx + vw * .75, cy + AH / k * .75))
    en.scene(c, s, t); c.restore()
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, TOP, W, AH)); m = {'night': 0xFFC4C2F4, 'sunset': 0xFFFFE2DC}.get(s['bg'].split('.')[1])
    if m and not burst and not s['bg'].startswith('shop'): c.drawColor(m, skia.BlendMode.kMultiply)
    for i in s['items']:
        if i['kind'] == 'lt' and t >= i['at']:
            q = en.ease((t - i['at']) / .3); n, r = (i['a'].split('|') + [''])[:2]; y = TOP + AH - 190; c.save(); c.translate(-900 * (1 - q), 0)
            shape(c, P((40, y), (900, y), (865, y + 150), (40, y + 150)), 'ffd43b', 8, 0); text(c, n, 75, y + 70, 66, '241a4a', maxw=750, align=1); text(c, r, 75, y + 125, 42, '7a2f8f', maxw=740, align=1); c.restore()
    if s.get('iris') and t < .45: pa = skia.Path(); pa.addRect(skia.Rect.MakeWH(W, H)); pa.addCircle(W / 2, TOP + AH / 2, 900 * en.ease(t / .45)); pa.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(pa, F('1a1040'))
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, TOP), F('ffd43b')); textbox(c, title, 50, 40, W - 100, TOP - 60, '241a4a', 92); c.drawRect(skia.Rect.MakeXYWH(0, H - BOT, W, BOT), F('241a4a'))
    line(c, 0, TOP, W, TOP, 10); line(c, 0, H - BOT, W, H - BOT, 10, 'ffd43b')
    for t0, w, tx, a in s['au']:
        for b, e, q in s['ch'][t0]:
            if t0 + b <= t < t0 + e: textbox(c, q, 60, H - BOT + 20, W - 120, 210, 'ffffff' if w == 'N' else 'ffd43b', 88); break


def render_shot(job):
    s, f, title = job
    if os.path.exists(f): return f
    arr = np.zeros((H, W, 4), np.uint8); su = skia.Surface(arr); c = su.getCanvas(); s = prep(s)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(en.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '1', '-g', '48', '-f', 'mp4', f + '.tmp'], stdin=subprocess.PIPE)
    for n in range(s['n']): frame(c, s, s['vc'], n / en.FPS, title); p.stdin.write(arr.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(f + '.tmp', f); return f


def prep(s): s['vc'] = [q + (view(s, q, 0),) for q in en.cams(s)]; s['ch'] = {t: chunks(tx, a) for t, w, tx, a in s['au']}; return s

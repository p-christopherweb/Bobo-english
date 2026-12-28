"""Primitives, personnages et accessoires."""
import skia, math, json, functools, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
INK = 0xFF241A4A
_icons = json.load(open(f'{A}/node_modules/@iconify-json/noto/icons.json'))
_chars = json.load(open(f'{A}/node_modules/@iconify-json/noto/chars.json'))
TF = skia.Typeface.MakeFromFile(f'{A}/lilita.ttf')


def col(c, a=1.0):
    if isinstance(c, str):
        c = c.lstrip('#'); c = int(''.join(q * 2 for q in c) if len(c) == 3 else c, 16)
    return ((int(a * 255) & 255) << 24) | (c & 0xFFFFFF)


def mix(a, b, t):
    a, b = [''.join(q * 2 for q in v) if isinstance(v, str) and len(v) == 3 else v for v in (a, b)]
    a = int(a.lstrip('#'), 16) if isinstance(a, str) else a
    b = int(b.lstrip('#'), 16) if isinstance(b, str) else b
    r = 0
    for s in (16, 8, 0):
        x, y = (a >> s) & 255, (b >> s) & 255
        r |= int(x + (y - x) * t) << s
    return '%06x' % r


def dark(c, t=.25): return mix(c, '1a1040', t)
def light(c, t=.25): return mix(c, 'ffffff', t)


def F(c, a=1.0): return skia.Paint(Color=col(c, a), AntiAlias=True)


def S(w=7, c='241a4a', a=1.0):
    return skia.Paint(Color=col(c, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def grad(x0, y0, x1, y1, cs, pos=None):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [c if isinstance(c, int) else col(c) for c in cs], pos))
    return p


def glow(x, y, r, c, a=.6):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(c, a), col(c, 0)]))
    return p


def R(x, y, w, h, r=0):
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    return p


def E(x, y, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
    return p


def P(*pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        if len(q) == 2: p.lineTo(*q)
        elif len(q) == 4: p.quadTo(*q)
        else: p.cubicTo(*q)
    if close: p.close()
    return p


def shape(c, path, fill, lw=7, shade=.18, side=1, ink='241a4a'):
    """Aplat + ombre portée interne + contour."""
    c.drawPath(path, F(fill))
    if shade:
        b = path.getBounds()
        c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True)
        w = b.width()
        c.drawPath(P((b.right() - w * .26, b.top() - 5), (b.right() + 9, b.top() - 5), (b.right() + 9, b.bottom() + 9),
                     (b.left() + w * .1, b.bottom() + 9), (b.right() - w * .12, b.bottom() - b.height() * .2,
                                                        b.right() - w * .26, b.top() - 5)) if side > 0 else
                   P((b.left() + w * .26, b.top() - 5), (b.left() - 9, b.top() - 5), (b.left() - 9, b.bottom() + 9),
                     (b.right() - w * .1, b.bottom() + 9), (b.left() + w * .12, b.bottom() - b.height() * .2,
                                                         b.left() + w * .26, b.top() - 5)), F('2b1a6b', shade))
        c.restore()
    if lw: c.drawPath(path, S(lw, ink))


def line(c, x0, y0, x1, y1, w=7, k='241a4a', a=1): c.drawLine(x0, y0, x1, y1, S(w, k, a))


def text(c, s, x, y, size, fill='ffffff', ink='241a4a', lw=0, maxw=None, align=0):
    f = skia.Font(TF, size); f.setSubpixel(True)
    w = f.measureText(s)
    if maxw and w > maxw:
        size *= maxw / w; f.setSize(size); w = f.measureText(s)
    x0 = x - w / 2 if align == 0 else x
    if lw: c.drawString(s, x0, y, f, S(lw, ink))
    c.drawString(s, x0, y, f, F(fill))
    return w


def textbox(c, s, x, y, w, h, fill='241a4a', size=90, lw=0, ink='241a4a'):
    """Texte centré, multi-lignes, taille ajustée à la boîte."""
    while size > 12:
        f = skia.Font(TF, size); lines = []
        for para in s.split('/'):
            cur = ''
            for wd in para.split():
                t = (cur + ' ' + wd).strip()
                if f.measureText(t) > w and cur: lines.append(cur); cur = wd
                else: cur = t
            lines.append(cur)
        if len(lines) * size * 1.06 <= h and all(f.measureText(l) <= w for l in lines): break
        size *= .93
    y0 = y + (h - len(lines) * size * 1.06) / 2 + size * .82
    for i, l in enumerate(lines): text(c, l, x + w / 2, y0 + i * size * 1.06, size, fill, ink, lw)


# ---------------------------------------------------------------- emojis vectoriels cernés
def _name(ch):
    k = '-'.join('%x' % ord(q) for q in ch)
    for q in (k, k.replace('-fe0f', ''), k + '-fe0f'):
        if q in _chars: return _chars[q]
    raise KeyError(f'emoji absent: {ch} {k}')


@functools.lru_cache(200)
def emo(ch, outline=True):
    n = _name(ch); ic = _icons['icons'].get(n)
    if ic is None: ic = _icons['icons'][_icons['aliases'][n]['parent']]
    w, h = ic.get('width', _icons.get('width', 128)), ic.get('height', _icons.get('height', 128))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{ic["body"]}</svg>'
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(svg.encode(), True))
    dom.setContainerSize(skia.Size(w, h))
    N = 480; su = skia.Surface(N, N); c = su.getCanvas(); c.translate(24, 24); k = (N - 48) / max(w, h); c.scale(k, k)
    dom.render(c); im = su.makeImageSnapshot()
    if not outline: return im
    s2 = skia.Surface(N, N); c2 = s2.getCanvas()
    p = skia.Paint(ImageFilter=skia.ImageFilters.Dilate(10, 10), ColorFilter=skia.ColorFilters.Blend(INK, skia.BlendMode.kSrcIn))
    c2.drawImage(im, 0, 0, skia.SamplingOptions(), p); c2.drawImage(im, 0, 0)
    return s2.makeImageSnapshot()


LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def emoji(c, ch, x, y, size, rot=0, outline=True):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawImageRect(emo(ch, outline), skia.Rect.MakeXYWH(-size / 2, -size / 2, size, size), LIN); c.restore()


# ---------------------------------------------------------------- distribution
H = dict
CAST = {
    # héros original : tête d'oeuf couchée, ciré jaune, mèche rousse, nez
    'zef': H(skin='ffd9b8', coat='ffc21f', legs='3b5bdb', hair='tuft', haircol='e8562a', head='bean', nose='ff9d7a', trim='fff0b0', iris='2f9e6e'),
    'lila': H(skin='c98a5e', coat='1fb6a6', legs='5b3a8c', hair='puffs', haircol='3a2145', head='round', nose='a9623f', trim='b8fff0', iris='7a4a20'),
    'maire': H(skin='ffc9b5', coat='7a2f8f', legs='38204f', hair='side', haircol='d9d9e8', head='square', nose='ff8a80', trim='ffd43b', hat='top', stache='d9d9e8', build=1.35, sash=1, iris='47628f'),
    'flic': H(skin='e8b48c', coat='2b4c9b', legs='1d2d5c', hair='none', haircol='4a2c1a', head='square', nose='d98a62', trim='ffd43b', hat='cap', stache='4a2c1a', build=1.15, iris='3a3a3a'),
    'mamie': H(skin='ffe0cf', coat='e86a92', legs='8f5a7a', hair='bun', haircol='c7c3e0', head='round', nose='ff9d9d', trim='fff', glasses=1, scale=.86, iris='5a7dbf'),
    'prof': H(skin='f3d2a2', coat='f4f4ff', legs='4a6b8a', hair='mad', haircol='9be0ff', head='tall', nose='e0a070', trim='7bd0ff', glasses=1, iris='3a8a5a'),
    'juge': H(skin='d9a27c', coat='a3202f', legs='4a1020', hair='wig', haircol='f0ece0', head='pear', nose='c07a58', trim='ffffff', build=1.3, iris='4a2c1a'),
    'gars': H(skin='b87850', coat='ef6c33', legs='4a4a6a', hair='short', haircol='2a1a1a', head='tall', nose='9a5a38', trim='ffe0c0', iris='3a2a1a'),
    'dame': H(skin='ffd3c0', coat='4fa84a', legs='2f5a3a', hair='long', haircol='b0452a', head='bean', nose='ff9d8a', trim='e0ffc0', iris='4a7a3a'),
    'louche': H(skin='cdb8e8', coat='5a4636', legs='2a2030', hair='none', haircol='2a2030', head='tall', nose='a890cc', trim='8a6a50', hat='fedora', iris='6a3a8a'),
    'patron': H(cat=1, skin='f4a14a', coat='2d3a66', legs='20284a', belly='ffe6c4', trim='e63946', tie=1, build=1.3, stripes='c9702a', iris='6fbf3a', scale=1.05),
    'minou': H(cat=1, skin='8d93ad', coat='d6466f', legs='7a2645', belly='e4e6f2', trim='ffd43b', stripes='6a7090', iris='f2c230', scale=.92, glasses=1),
    'noiraud': H(cat=1, skin='3f3a5c', coat='3a8f7a', legs='225a4c', belly='6a6490', trim='fff', stripes='2f2a48', iris='ffe14a', scale=.95),
    'reine': H(cat=1, skin='fff4ea', coat='6a2fb0', legs='45207a', belly='ffffff', trim='ffd43b', stripes='f0d8c8', iris='4ab8f0', hat='crown', build=1.2, scale=1.1),
    'grav': H(skin='8fb4e8', coat='5a5f78', legs='34384e', hair='none', haircol='34406e', head='pear', nose='6a90c8', trim='ff9d2e', stache='34406e', build=1.5, iris='2a3a6a', scale=1.12),
    'ombre': H(skin='3b3163', coat='2f2752', legs='262044', hair='tuft', haircol='2a2348', head='bean', nose='4a3f78', trim='463b72', iris='8f7fe0'),
    'chien': H(cat=2, skin='c98f5a', coat='4a7ac0', legs='2c4a7a', belly='f4dcc0', trim='ffd43b', stripes='8a5a30', iris='4a2c1a'),
}
EXTRAS = ['gars', 'dame', 'lila', 'mamie', 'prof', 'flic']


def ik(sx, sy, hx, hy, l1, l2, bend):
    dx, dy = hx - sx, hy - sy; d = math.hypot(dx, dy) or 1e-3
    m = (l1 + l2) * .995
    if d > m: hx, hy = sx + dx / d * m, sy + dy / d * m; dx, dy = hx - sx, hy - sy; d = m
    a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    b = math.atan2(dy, dx) + bend * a
    return sx + math.cos(b) * l1, sy + math.sin(b) * l1, hx, hy


def limb(c, pts, w, fill):
    p = skia.Path(); p.moveTo(*pts[0])
    if len(pts) == 3:
        mx, my = pts[1]; p.lineTo(mx * .92 + pts[0][0] * .08, my * .92 + pts[0][1] * .08)
        p.quadTo(mx, my, mx * .92 + pts[2][0] * .08, my * .92 + pts[2][1] * .08); p.lineTo(*pts[2])
    else: p.lineTo(*pts[1])
    c.drawPath(p, S(w + 13)); c.drawPath(p, S(w, fill))


def head_path(kind):
    if kind == 'round': return E(0, 0, 92, 88)
    if kind == 'square': return R(-88, -88, 176, 172, 58)
    if kind == 'tall': return P((-70, -20), (-74, -112, 0, -112), (74, -112, 70, -20), (78, 84, 0, 84), (-78, 84, -70, -20))
    if kind == 'pear': return P((-58, -50), (-50, -104, 0, -104), (50, -104, 58, -50), (128, 84, 0, 84), (-128, 84, -58, -50))
    return P((-104, 6), (-104, -88, 4, -90), (100, -86, 104, 10), (98, 78, 0, 80), (-98, 78, -104, 6))  # bean


def eye(c, x, y, r, mood, blink, look, iris, cat=False):
    rx, ry = r * .86, r
    if mood in ('shock', 'scared'): rx, ry = r * 1.02, r * 1.2
    if mood == 'happy' and blink < .5 and False: pass
    if mood == 'dizzy':
        p = skia.Path()
        for i in range(40):
            a = i * .42; q = r * .95 * i / 40; (p.lineTo if i else p.moveTo)(x + math.cos(a) * q, y + math.sin(a) * q)
        c.drawPath(E(x, y, rx, ry), F('fff')); c.drawPath(E(x, y, rx, ry), S(5)); c.drawPath(p, S(4)); return
    if mood == 'joy' or (mood == 'sleep'):
        s = -1 if mood == 'joy' else 1
        c.drawPath(P((x - rx, y), (x, y + s * r * .9, x + rx, y), close=False), S(8)); return
    if blink: c.drawPath(P((x - rx, y), (x, y + r * .5, x + rx, y), close=False), S(8)); return
    o = E(x, y, rx, ry)
    c.drawPath(o, F('fdf7e0' if not cat else mix(iris, 'ffffff', .35)))
    c.save(); c.clipPath(o, skia.ClipOp.kIntersect, True)
    pr = r * (.34 if mood in ('shock', 'scared') else .56)
    px, py = x + look[0] * r * .38, y + look[1] * r * .38
    if cat: c.drawPath(E(px, py, pr * .62, pr * 1.35), F('1a1238'))
    else: c.drawCircle(px, py, pr * 1.15, F(iris)); c.drawCircle(px, py, pr * .78, F('1a1238'))
    c.drawCircle(px - pr * .4, py - pr * .5, pr * .36, F('fff'))
    lid = {'smug': .5, 'sleepy': .62, 'angry': .26, 'sad': .22, 'bored': .5}.get(mood, 0)
    if lid: c.drawRect(skia.Rect.MakeLTRB(x - rx, y - ry - 4, x + rx, y - ry + 2 * ry * lid), F(eye.lid)); line(c, x - rx, y - ry + 2 * ry * lid, x + rx, y - ry + 2 * ry * lid, 5)
    c.restore(); c.drawPath(o, S(5.5))


def mouth(c, x, y, mood, op, cat=False):
    if op > .12:
        w = 24 + 8 * (1 - op); h = 6 + 30 * op
        p = E(x, y + h * .35, w * (.8 if mood in ('shock', 'scared') else 1), h)
        c.drawPath(p, F('6b1230')); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
        c.drawPath(E(x, y + h * 1.25, w * .8, h * .6), F('ff6b81')); c.drawRect(skia.Rect.MakeXYWH(x - 14, y - h * .7, 28, h * .28), F('fff')); c.restore()
        c.drawPath(p, S(5.5)); return
    if mood in ('happy', 'joy', 'love'):
        p = P((x - 32, y - 4), (x, y + 40, x + 32, y - 4)); c.drawPath(p, F('6b1230')); c.drawPath(p, S(5.5))
    elif mood in ('sad', 'scared'): c.drawPath(P((x - 22, y + 10), (x, y - 12, x + 22, y + 10), close=False), S(6))
    elif mood == 'shock': c.drawPath(E(x, y + 8, 13, 19), F('6b1230')); c.drawPath(E(x, y + 8, 13, 19), S(5.5))
    elif mood == 'angry': c.drawPath(P((x - 24, y + 8), (x - 8, y - 6), (x + 6, y + 6), (x + 24, y - 4), close=False), S(6))
    elif mood == 'smug': c.drawPath(P((x - 20, y + 2), (x + 8, y + 14, x + 26, y - 10), close=False), S(6))
    elif cat: c.drawPath(P((x - 18, y), (x - 9, y + 12, x, y), (x + 9, y + 12, x + 18, y), close=False), S(5.5))
    elif mood == 'dizzy': c.drawPath(P((x - 24, y), (x - 12, y - 12, x, y), (x + 12, y + 12, x + 24, y), close=False), S(6))
    else: c.drawPath(P((x - 18, y), (x, y + 11, x + 18, y), close=False), S(6))


def hands(pose, t, talk):
    """(main arrière, main avant) dans le repère du personnage tourné à droite."""
    s = math.sin
    g = talk * 10 * s(t * 9)
    d = {
        'idle': ((-66, -112 + 3 * s(t * 2)), (66, -112 + 3 * s(t * 2 + 1))),
        'talk': ((-70, -130 + 10 * s(t * 3)), (92, -190 + 22 * s(t * 4.2) + g)),
        'point': ((-66, -115), (182, -226 + 6 * s(t * 5))),
        'up': ((-60, -115), (92, -345 + 10 * s(t * 5))),
        'wave': ((-62, -112), (106 + 26 * s(t * 11), -330)),
        'cheer': ((-98 + 8 * s(t * 12), -335 + 26 * s(t * 12)), (98 + 8 * s(t * 12), -335 - 26 * s(t * 12))),
        'panic': ((-104 + 26 * s(t * 23), -330 + 26 * s(t * 19)), (104 + 26 * s(t * 21), -330 + 26 * s(t * 24))),
        'think': ((30, -150), (56, -236 + 4 * s(t * 3))),
        'shrug': ((-116, -205 + 6 * s(t * 3)), (116, -205 + 6 * s(t * 3))),
        'hips': ((-66, -140), (66, -140)),
        'cross': ((44, -178), (-40, -170)),
        'salute': ((-62, -112), (70, -356)),
        'hold': ((40, -178 + 4 * s(t * 2.5)), (92, -178 + 4 * s(t * 2.5))),
        'give': ((-60, -115), (128, -196 + 5 * s(t * 3))),
        'face': ((-62, -112), (40, -318)),
        'float': ((-120 + 10 * s(t * 1.7), -240 + 24 * s(t * 2)), (120 + 10 * s(t * 1.9), -235 + 24 * s(t * 2.3 + 1))),
        'type': ((40 + 5 * s(t * 17), -160 + 9 * s(t * 19)), (96 + 5 * s(t * 15), -160 + 9 * s(t * 21 + 1))),
        'pray': ((56, -205 + 7 * s(t * 10)), (62, -205 + 7 * s(t * 10))),
        'push': ((112, -190), (124, -170)),
        'dance': ((-100 + 20 * s(t * 8), -250 + 70 * s(t * 8)), (100 + 20 * s(t * 8), -250 - 70 * s(t * 8))),
        'sit': ((-40, -120), (74, -128)),
        'sleep': ((-50, -110), (60, -110)),
        'sneak': ((60, -235 + 5 * s(t * 8)), (108, -225 + 5 * s(t * 8 + 1))),
    }
    return d.get(pose, d['idle'])


def actor(c, name, x, y, t, pose='idle', mood='normal', face=1, speed=0., op=0., s=1., rot=0., hold=None, look=None, seed=0, talk=0):
    a = CAST[name]; cat = a.get('cat'); k = a.get('scale', 1) * s; B = a.get('build', 1.)
    c.save(); c.translate(x, y)
    if pose not in ('float',) and abs(rot) < 1:
        c.drawPath(E(0, 4, 92 * k * B, 15 * k), F('150c38', .3))
    if rot: c.translate(0, -200 * k); c.rotate(rot); c.translate(0, 200 * k)
    c.scale(k * face, k)
    walk = abs(speed) > 5; ph = t * (7.5 if abs(speed) < 260 else 13)
    bob = 0
    if walk: bob = -abs(math.sin(ph)) * 13
    elif pose in ('cheer', 'dance'): bob = -abs(math.sin(t * 8)) * 26
    elif pose == 'panic': bob = -abs(math.sin(t * 14)) * 10
    br = math.sin(t * 2.4 + seed) * 2.5
    sit = pose in ('sit', 'type')
    lc, cc = a['legs'], a['coat']
    # queue
    if cat:
        w = math.sin(t * 2.6 + seed) * 32
        p = P((-30 * B, -100 + bob), (-120, -80 + bob, -130 + w * .3, -170 + bob), (-140 + w, -230 + bob, -110 + w, -262 + bob), close=False)
        c.drawPath(p, S(37)); c.drawPath(p, S(24, a['skin']))
    # jambes
    for i, sx in enumerate((-26 * B, 26 * B)):
        hy = -112 + bob
        if pose == 'float':
            q = math.sin(t * 2 + i * 2) * 18; fx, fy = sx * 1.7 + q, -18 - i * 12; kx, ky = sx * 1.5 + 16, -66
        elif sit: fx, fy, kx, ky = sx + 74, -52, sx + 60, -108
        elif walk:
            f = ph + i * math.pi; dr = 1 if speed * face > 0 else -1
            fx = sx * .4 + math.sin(f) * 46; fy = -10 - max(0, math.cos(f) * dr) * 34; kx, ky = (sx + fx) / 2 + 12, -60 + bob * .5
        else: fx, fy, kx, ky = sx, -10, sx + 3, -60
        limb(c, [(sx, hy), (kx, ky), (fx, fy)], 25, lc)
        shape(c, P((fx - 21, fy + 11), (fx - 23, fy - 17, fx, fy - 17), (fx + 40, fy - 13, fx + 38, fy + 11)), dark(lc, .45) if not cat else a['skin'], 6, .12)
    hB, hF = hands(pose, t + seed, talk)
    if walk and pose in ('idle',):
        q = math.sin(ph) * 46; hB, hF = (-30 + q, -122), (34 - q, -122)
    if hold and pose == 'idle': hB, hF = hands('hold', t, 0)
    sl = 15; off = bob + br
    aw = 25

    def arm(sx, h, bend):
        ex, ey, hx, hy = ik(sx, -212 + off, h[0], h[1] + off, 72, 76, bend)
        limb(c, [(sx, -212 + off), (ex, ey), (hx, hy)], aw, dark(cc, .08) if sx < 0 else cc)
        shape(c, E(hx, hy, 18, 18), a['skin'], 6, .15); return hx, hy
    bh = arm(-40 * B, hB, 1 if hB[1] > -215 else -1)
    # corps
    c.save(); c.translate(0, off)
    body = P((-36 * B, -238), (0, -250, 36 * B, -238), (60 * B, -200, 64 * B, -112), (60 * B, -92, 0, -90), (-60 * B, -92, -64 * B, -112), (-60 * B, -200, -36 * B, -238))
    shape(c, body, cc, 7, .2)
    c.save(); c.clipPath(body, skia.ClipOp.kIntersect, True)
    if a.get('belly'): c.drawPath(E(10, -160, 30 * B, 60), F(a['belly']));
    if a.get('sash'): c.drawPath(P((-70, -225), (-40, -245), (85, -115), (62, -92)), F('ffffff')); c.drawPath(P((-62, -230), (-52, -238), (80, -110), (70, -102)), F('e63946')); c.drawPath(P((-73, -222), (-64, -229), (68, -98), (60, -90)), F('3a5be0'))
    c.drawRect(skia.Rect.MakeXYWH(-90, -112, 180, 9), F(a['trim'], .85)); c.restore()
    if a.get('tie'): shape(c, P((2, -238), (22, -238), (17, -222), (27, -160), (12, -144), (-3, -160), (7, -222)), a['trim'], 5, .1)
    elif not a.get('sash'):
        line(c, 8, -236, 8, -112, 5, dark(cc, .4))
        for yy in (-205, -172, -139): c.drawCircle(20, yy, 5.5, F(a['trim'])); c.drawCircle(20, yy, 5.5, S(3.5))
    shape(c, P((-34, -246), (0, -226, 36, -246), (44, -228), (4, -204, -42, -228)), a['trim'], 5.5, .1)
    c.restore()
    # tête
    c.save(); c.translate(4 + (6 if walk else 0), -322 + off * 1.25 + (4 if mood == 'sad' else 0))
    tilt = math.sin(t * 1.7 + seed) * 2.2 + (talk * math.sin(t * 7) * 2.5) + {'think': 6, 'sad': 5, 'smug': -5, 'sneak': 6}.get(pose if pose in ('think', 'sneak') else mood, 0)
    c.rotate(tilt)
    sk = a['skin']; eye.lid = dark(sk, .16); hc = a.get('haircol', sk)
    bl = ((t + seed * 1.37) % 3.3) < .13
    lk = look or ((.35 if not walk else .6) + .2 * math.sin(t * .9 + seed), .1)
    if cat:
        dog = cat == 2
        for sx in (-1, 1):
            if dog: shape(c, P((sx * 58, -62), (sx * 120, -70, sx * 112, 24), (sx * 88, 44, sx * 74, -8)), a['stripes'], 7, .15)
            else:
                shape(c, P((sx * 28, -72), (sx * 72, -132), (sx * 92, -34)), sk, 7, .12); c.drawPath(P((sx * 46, -76), (sx * 70, -110), (sx * 80, -52)), F('ff9db0'))
        hp = P((-100, 4), (-100, -82, 0, -84), (100, -82, 100, 4), (98, 74, 0, 78), (-98, 74, -100, 4)); shape(c, hp, sk, 7.5, .14)
        c.save(); c.clipPath(hp, skia.ClipOp.kIntersect, True)
        for d in (-22, 0, 22): line(c, 8 + d, -90, 8 + d * .8, -58, 9, a['stripes'])
        for yy in (2, 22): line(c, -108, yy, -72, yy + 4, 8, a['stripes']); line(c, 108, yy, 84, yy + 4, 8, a['stripes'])
        c.drawPath(E(18, 42, 46, 30), F(a['belly'])); c.restore()
        fx, ey, er = 14, -12, 27
        shape(c, P((8, 20), (32, 20), (20, 34)) if not dog else E(20, 26, 19, 13), 'ff7f9a' if not dog else '2a1a2a', 4.5, 0)
        if not dog:
            for sx in (-1, 1):
                for q in (-1, 1): line(c, 20 + sx * 42, 38 + q * 5, 20 + sx * 98, 34 + q * 15, 3.5, '241a4a', .75)
        my = 42
    else:
        kind = a['head']; hp = head_path(kind); hr = a['hair']
        if hr == 'long': shape(c, P((-96, -40), (-120, 60, -92, 130), (-30, 150, -30, 60), (40, 60), (60, 140, 96, 118), (118, 40, 96, -40)), hc, 7, .15)
        if hr == 'puffs':
            for sx in (-84, 84): shape(c, E(sx, -66, 44, 42), hc, 7, .15)
        if hr == 'bun': shape(c, E(-10, -112, 38, 34), hc, 7, .15)
        if hr == 'wig':
            for sx in (-86, 92):
                for yy in range(-40, 100, 34): shape(c, E(sx, yy, 27, 20), hc, 6, .1)
        if hr == 'mad':
            shape(c, P((-74, -30), (-130, -50), (-88, -76), (-120, -122), (-64, -106), (-46, -158), (-8, -116), (34, -162), (48, -108), (108, -132), (82, -78), (128, -56), (72, -30)), hc, 7, .12)
        for sx in (-1,): shape(c, E({'tall': -72, 'pear': -86, 'bean': -100, 'square': -88}.get(kind, -90), 6, 17, 21), sk, 6, .15)
        shape(c, hp, sk, 7.5, .14)
        c.save(); c.clipPath(hp, skia.ClipOp.kIntersect, True)
        c.drawPath(E(-34, 34, 20, 12), F('ff5a6e', .28)); c.drawPath(E(74, 34, 18, 12), F('ff5a6e', .28)); c.restore()
        if hr == 'tuft': shape(c, P((-60, -76), (-70, -128, -24, -112), (-30, -156, 14, -132), (20, -160, 58, -118), (34, -112, 66, -72), (10, -96, -60, -76)), hc, 7, .15)
        if hr == 'puffs' or hr == 'short' or hr == 'long' or hr == 'bun':
            w = 74 if kind == 'tall' else 92; top = -114 if kind == 'tall' else -94
            shape(c, P((-w, -14), (-w - 6, top, 4, top - 4), (w + 6, top, w, -20), (w - 14, -58, 34, -58), (-20, -40, -w + 22, -54), (-w + 6, -40, -w, -14)), hc, 7, .15)
        if hr == 'wig': shape(c, P((-66, -40), (-74, -124, 0, -124), (74, -124, 68, -40), (36, -74, 0, -70), (-36, -74, -66, -40)), hc, 7, .1)
        if hr == 'side': shape(c, P((-92, -30), (-100, -66, -76, -70), (-72, -30, -78, 20), (-90, 14, -92, -30)), hc, 6, .1)
        fx, ey, er = 18, -14, 27; my = 48
        shape(c, E(fx + 8, 19, 17, 13), a['nose'], 5, .12)
        if a.get('stache'): shape(c, P((fx + 6, 28), (fx + 40, 18, fx + 58, 44), (fx + 30, 50, fx + 6, 40), (fx - 20, 50, fx - 46, 44), (fx - 26, 18, fx + 6, 28)), a['stache'], 5.5, .1); my = 58
    sp = 31
    eye(c, fx - sp, ey, er, mood, bl, lk, a['iris'], cat == 1); eye(c, fx + sp, ey, er, mood, bl, lk, a['iris'], cat == 1)
    if a.get('glasses'):
        for sx in (-1, 1): c.drawPath(E(fx + sx * sp, ey, 34, 33), F('bfe8ff', .22)); c.drawPath(E(fx + sx * sp, ey, 34, 33), S(5.5, 'b03a5a'))
    # sourcils
    bi, bo, by = {'angry': (15, -9, -40), 'sad': (-12, 7, -46), 'shock': (-3, -3, -60), 'scared': (-14, 3, -54), 'smug': (4, -8, -42), 'happy': (0, 0, -50), 'joy': (-2, 4, -46)}.get(mood, (0, 0, -45))
    bc = '241a4a' if cat or hc in ('9be0ff',) else dark(hc if a.get('hair') != 'wig' else '8a7a6a', .35)
    line(c, fx - sp + 17, by + bi, fx - sp - 19, by + bo, 9, bc); line(c, fx + sp - 17, by + bi, fx + sp + 19, by + bo, 9, bc)
    mouth(c, fx + 5, my, mood, op, cat)
    if mood in ('scared', 'sad') : c.drawPath(P((92, -40), (104, -14, 92, -8), (80, -14, 92, -40)), F('7fd6ff')); c.drawPath(P((92, -40), (104, -14, 92, -8), (80, -14, 92, -40)), S(4))
    hat = a.get('hat')
    if hat == 'top': shape(c, R(-62, -206, 124, 112, 8), '3a2145', 7, .2); c.drawRect(skia.Rect.MakeXYWH(-59, -124, 118, 20), F('ffd43b')); shape(c, R(-100, -104, 200, 24, 12), '3a2145', 7, .1)
    if hat == 'cap': shape(c, P((-92, -62), (-116, -132, 0, -132), (116, -132, 94, -62)), '2b4c9b', 7, .2); shape(c, P((-20, -66), (120, -72, 128, -44), (60, -56, -20, -48)), '1a2348', 6, 0); emoji(c, '⭐', 20, -96, 46)
    if hat == 'fedora': shape(c, P((-66, -76), (-60, -158, -8, -138), (56, -160, 66, -76)), '4a3a50', 7, .2); shape(c, E(0, -76, 128, 20), '4a3a50', 7, .1)
    if hat == 'crown': shape(c, P((-52, -72), (-64, -138), (-28, -104), (0, -152), (28, -104), (64, -138), (52, -72)), 'ffd43b', 7, .2); c.drawCircle(0, -90, 9, F('e63946'))
    if mood == 'love': emoji(c, '❤️', 90, -110 + 8 * math.sin(t * 5), 60)
    if mood == 'dizzy':
        for i in range(3): aa = t * 5 + i * 2.1; emoji(c, '⭐', math.cos(aa) * 100, -120 + math.sin(aa) * 24, 42)
    if mood == 'sleep':
        for i in range(3):
            q = (t * .5 + i / 3) % 1; c.save(); c.translate(90 + q * 60, -70 - q * 130); c.scale(face, 1); text(c, 'Z', 0, 0, 30 + 40 * q, 'ffffff', lw=8); c.restore()
    if mood == 'angry': emoji(c, '💢', 88, -88, 52 + 6 * math.sin(t * 9))
    c.restore()
    if hold:
        hx = (hB[0] + hF[0]) / 2 if pose in ('idle', 'hold') else hF[0]; hy = hF[1] + off
        c.save(); c.translate(hx + (10 if pose in ('idle', 'hold') else 0), hy - 34); c.scale(face, 1)
        if hold in PROPS: PROPS[hold](c, t, None)
        else: emoji(c, hold, 0, 0, 104)
        c.restore()
    arm(40 * B, hF, 1 if hF[1] > -215 or hF[0] < 0 else 1)
    c.restore()


# ---------------------------------------------------------------- accessoires dessinés (origine : pied, centre bas)
def p_desk(c, t, a):
    shape(c, R(-210, -150, 420, 30, 8), 'b8754a', 7, 0); shape(c, R(-190, -120, 380, 120, 6), '96583a', 7); shape(c, R(60, -104, 108, 40, 6), 'b8754a', 5, 0); c.drawCircle(114, -84, 7, F('ffd43b'))
def p_table(c, t, a):
    for x in (-130, 110): shape(c, R(x, -126, 22, 126, 4), '7a4630', 6)
    shape(c, R(-180, -146, 360, 28, 14), 'd08a55', 7, 0)
def p_podium(c, t, a):
    shape(c, P((-96, -190), (96, -190), (78, 0), (-78, 0)), 'a8623c', 7); shape(c, R(-110, -210, 220, 28, 8), 'd08a55', 7, 0); emoji(c, a or '🏛️', 0, -100, 96); line(c, 40, -210, 56, -262, 7); c.drawCircle(57, -266, 11, F('241a4a'))
def p_bench(c, t, a):
    for x in (-150, 130): shape(c, R(x, -80, 20, 80, 3), '4a4a6a', 6)
    for y in (-92, -140, -180): shape(c, R(-190, y, 380, 26, 8), 'c07a45', 6, 0)
def _pole(c, h=330): shape(c, R(-9, -h, 18, h, 3), 'b8bdd6', 6, .2)
def p_ban(c, t, a):
    _pole(c); c.save(); c.translate(0, -400); c.rotate(2 * math.sin(t * 2)); c.drawCircle(0, 0, 100, F('fff')); emoji(c, a or '🚶', 0, 0, 122, outline=False)
    c.drawCircle(0, 0, 90, S(23, 'e63946')); line(c, -62, -62, 62, 62, 21, 'e63946'); c.drawCircle(0, 0, 103, S(6)); c.restore()
def p_ok(c, t, a):
    _pole(c); shape(c, R(-94, -490, 188, 180, 24), '2f7de1', 7, 0); emoji(c, a or '👣', 0, -400, 126, outline=False)
def p_board(c, t, a):
    for x in (-130, 112): shape(c, R(x, -160, 20, 160, 3), '7a4630', 6)
    shape(c, R(-240, -400, 480, 250, 18), 'f7e6c0', 8, .06); textbox(c, a or '', -215, -386, 430, 222, '3a2145', 88)
def p_plate(c, t, a):
    shape(c, R(-300, -110, 600, 110, 20), '2a6f5a', 8, .06); c.drawPath(R(-286, -97, 572, 84, 12), S(4, 'ffffff')); textbox(c, a or '', -272, -98, 544, 86, 'ffffff', 72)
def p_card(c, t, a):
    shape(c, R(-560, -170, 1120, 340, 40), 'ffd43b', 11, .07); textbox(c, a or '', -520, -150, 1040, 300, '3a2145', 170)
def p_big(c, t, a):
    c.save(); c.scale(1 + .02 * math.sin(t * 4), 1 + .02 * math.sin(t * 4)); textbox(c, a or '', -800, -220, 1600, 440, 'ffffff', 230, 26); c.restore()
def p_news(c, t, a):
    q = (a or '|').split('|'); shape(c, R(-420, -300, 840, 600, 6), 'f6f0dc', 9, .05); textbox(c, q[1] if len(q) > 1 else 'THE DAILY WOBBLE', -400, -290, 800, 84, '3a2145', 66)
    line(c, -390, -200, 390, -200, 6); line(c, -390, -188, 390, -188, 3); textbox(c, q[0], -390, -180, 780, 210, '1a1238', 100)
    shape(c, R(-390, 45, 350, 225, 4), 'bfd6e6', 5, 0); emoji(c, q[2] if len(q) > 2 else '📷', -215, 158, 190)
    for i in range(8): line(c, -10, 62 + i * 27, 390 - (i * 57) % 130, 62 + i * 27, 9, '8a86a0', .6)
def p_cal(c, t, a):
    shape(c, R(-190, -200, 380, 400, 26), 'ffffff', 9, .05); shape(c, R(-190, -200, 380, 110, 26), 'e63946', 9, 0); q = (a or 'TUESDAY|7').split('|'); textbox(c, q[0], -175, -190, 350, 92, 'ffffff', 80); textbox(c, q[1], -170, -80, 340, 270, '241a4a', 240)
    for x in (-100, 100): shape(c, R(x - 9, -230, 18, 56, 9), 'b8bdd6', 6, 0)
def p_screen(c, t, a):
    shape(c, R(-330, -470, 660, 400, 24), '2a2548', 9, 0); c.drawPath(R(-305, -446, 610, 352, 10), grad(0, -446, 0, -94, ['1f6fb0', '3ab8c9']))
    if a and any(ord(ch) > 0x2190 for ch in a) and len(a) < 5: emoji(c, a, 0, -270, 250)
    else: textbox(c, a or '', -285, -436, 570, 332, 'ffffff', 110, 10)
    for i in range(0, 352, 12): line(c, -305, -444 + i, 305, -444 + i, 2, '000000', .08)
    shape(c, P((-40, -70), (40, -70), (80, 0), (-80, 0)), '2a2548', 7, 0)
def p_bed(c, t, a):
    shape(c, R(-270, -190, 34, 190, 8), '96583a', 7); shape(c, R(-250, -96, 500, 66, 14), 'f4f4ff', 7); shape(c, R(-110, -118, 370, 92, 24), a or '6a8ff0', 7); shape(c, R(-236, -132, 120, 48, 22), 'ffffff', 6, .1); shape(c, R(240, -130, 30, 130, 8), '96583a', 7)
def _wheel(c, x, t, sp):
    shape(c, E(x, -36, 44, 44), '2a2548', 7, 0); c.save(); c.translate(x, -36); c.rotate(t * sp); c.drawCircle(0, 0, 22, F('cfd4ea')); line(c, -20, 0, 20, 0, 6); line(c, 0, -20, 0, 20, 6); c.restore()
def p_car(c, t, a):
    b = -abs(math.sin(t * 15)) * 4; c.save(); c.translate(0, b)
    shape(c, P((-130, -130), (-96, -222, -40, -222), (60, -222), (104, -222, 146, -130)), 'bfe8ff', 7, .06); line(c, 14, -220, 14, -130, 8)
    shape(c, P((-240, -70), (-240, -136, -190, -138), (170, -138), (252, -130, 252, -66), (240, -40), (-230, -40)), a or 'ef5b5b', 8, .16); shape(c, E(236, -98, 14, 19), 'fff0a0', 5, 0); shape(c, R(-243, -116, 18, 34, 6), 'e63946', 5, 0); line(c, 14, -132, 14, -50, 5); c.restore()
    _wheel(c, -140, t, 380); _wheel(c, 146, t, 380)
def p_machine(c, t, a):
    shape(c, R(-190, -380, 380, 380, 30), '6a7bb0', 9); shape(c, R(-140, -335, 280, 130, 16), '1d2450', 7, 0)
    p = skia.Path()
    for i in range(41): (p.lineTo if i else p.moveTo)(-125 + i * 6.25, -270 + 34 * math.sin(i * .5 + t * 9) * math.sin(i * .11 + t))
    c.drawPath(p, S(6, '5dffb0'))
    for i, k in enumerate(('e63946', 'ffd43b', '4ade80', '4ab8f0')): c.drawCircle(-105 + i * 70, -160, 21, F(k if int(t * 6 + i) % 3 else dark(k, .5))); c.drawCircle(-105 + i * 70, -160, 21, S(6))
    shape(c, R(-120, -110, 240, 76, 12), 'ffd43b', 6, 0); textbox(c, a or 'GIZMO 3000', -112, -106, 224, 68, '3a2145', 56)
    for x in (-150, 130): shape(c, R(x, -440, 22, 66, 8), 'b8bdd6', 6, 0); c.drawCircle(x + 11, -446 , 15 + 4 * math.sin(t * 11 + x), F('ff7043'))
def p_lever(c, t, a):
    shape(c, R(-80, -90, 160, 90, 14), '4a4a6a', 7); on = float(a or 0); an = -38 + 76 * (min(1, max(0, (t - .8) * 3)) if on else 0) + math.sin(t * 30) * (0 if on else .5); c.save(); c.translate(0, -84); c.rotate(an); shape(c, R(-9, -160, 18, 160, 6), 'cfd4ea', 6, 0); shape(c, E(0, -170, 32, 32), 'e63946', 7); c.restore()
def p_bars(c, t, a):
    for x in range(-900, 901, 120): shape(c, R(x, -1100, 26, 1500, 6), '7f86a8', 7)
    for y in (-760, 20): shape(c, R(-1100, y, 2200, 30, 4), '7f86a8', 7, 0)
def p_statue(c, t, a):
    shape(c, R(-120, -150, 240, 150, 8), 'b8bdd6', 7); shape(c, R(-140, -172, 280, 32, 6), 'cfd4ea', 7, 0); textbox(c, 'OUR HERO' if not a else a, -108, -128, 216, 100, '4a4a6a', 56)
def p_lamp(c, t, a):
    _pole(c, 480); shape(c, P((-34, -560), (34, -560), (26, -480), (-26, -480)), 'fff0a0', 7, 0); shape(c, P((-46, -560), (0, -600), (46, -560)), '4a4a6a', 7, 0); c.drawCircle(0, -520, 150, glow(0, -520, 150, 'fff0a0', .5))
def p_rope(c, t, a): line(c, 0, 0, 0, -1300, 15); line(c, 0, 0, 0, -1300, 8, 'd8b070')
def p_paper(c, t, a):
    shape(c, R(-260, -330, 520, 660, 8), 'fffdf0', 8, .04); textbox(c, a or '', -225, -300, 450, 520, '3a2145', 84); emoji(c, '🔴', 150, 250, 100)
def p_stand(c, t, a):
    shape(c, R(-240, -160, 480, 160, 8), 'd08a55', 8)
    for x in (-230, 214): shape(c, R(x, -420, 18, 262, 3), '96583a', 6)
    for i in range(6): shape(c, P((-270 + i * 90, -470), (-180 + i * 90, -470), (-180 + i * 90, -390), (-225 + i * 90, -350, -270 + i * 90, -390)), ('e63946', 'ffffff')[i % 2], 6, 0)
    textbox(c, a or '', -220, -140, 440, 120, 'ffffff', 80, 10)
def p_cage(c, t, a):
    for x in range(-150, 151, 50): line(c, x, -330, x, 0, 12); line(c, x, -330, x, 0, 5, 'cfd4ea')
    shape(c, R(-170, -350, 340, 26, 8), '7f86a8', 7, 0); shape(c, R(-170, -16, 340, 26, 8), '7f86a8', 7, 0)
def p_sofa(c, t, a):
    q = a or '3aa08f'; shape(c, R(-230, -210, 460, 190, 40), q, 8); shape(c, R(-190, -110, 380, 80, 18), light(q, .15), 7);
    for x in (-270, 200): shape(c, R(x, -150, 70, 140, 26), q, 8)
def p_bubble(c, t, a):
    shape(c, E(0, 0, 190, 140), 'ffffff', 8, .05); shape(c, E(-110, 155, 28, 22), 'ffffff', 7, 0); shape(c, E(-150, 200, 15, 12), 'ffffff', 6, 0)
    if a and ord(a[0]) > 0x2000: emoji(c, a, 0, 0, 190)
    else: textbox(c, a or '', -140, -95, 280, 190, '3a2145', 90)
def p_sock(c, t, a):
    """Une seule chaussette, debout, avec des yeux : a = couleur|rayures."""
    q = (a or 'e8f4f8|e8553d').split('|'); b, s = q[0], q[-1]; p = P((-42, -165), (34, -165), (34, -75), (40, -48, 78, -40), (112, -30, 108, -4), (104, 4, 80, 4), (-10, 4), (-48, 2, -46, -45)); shape(c, p, b, 7, .12)
    c.save(); c.clipPath(p, True)
    for y in (-150, -128): c.drawRect(skia.Rect.MakeXYWH(-60, y, 120, 10), F(s))
    c.drawCircle(104, -8, 34, F(s)); c.drawCircle(-44, -2, 30, F(s)); c.restore(); c.drawPath(p, S(7)); bl = (t * .37 + len(b)) % 1 > .95
    for x in (-20, 16):
        if bl: line(c, x - 9, -92, x + 9, -92, 5)
        else: c.drawPath(E(x, -92, 14, 16), F('fff')); c.drawPath(E(x, -92, 14, 16), S(4)); c.drawCircle(x + 3, -90, 6, F('241a4a'))
    c.drawPath(E(-1, -62, 11, 4 + 4 * abs(math.sin(t * 7))), F('7a2032')); c.drawPath(E(-1, -62, 11, 4 + 4 * abs(math.sin(t * 7))), S(4))
def p_dessin(c, t, a):
    """Dessin d'enfant : un cheval à sept pattes, qui sourit."""
    shape(c, R(-330, -250, 660, 500, 10), 'fffdf0', 9, .03); c.drawCircle(-250, -175, 45, F('ffd43b')); q = 'b5651d'
    for i in range(8): b = i * math.pi / 4; line(c, -250 + 58 * math.cos(b), -175 + 58 * math.sin(b), -250 + 82 * math.cos(b), -175 + 82 * math.sin(b), 8, 'ffb000')
    for i in range(12): x = -300 + i * 55; line(c, x, 205, x + 8, 175, 6, '3aa655')
    for i in range(7): x = -165 + i * 44; line(c, x, 60, x + 10 * math.sin(i * 2.3), 195, 13, q)
    shape(c, E(-30, 25, 175, 70), q, 7, 0); shape(c, P((85, 10), (130, -110), (190, -90), (150, 50)), q, 7, 0); shape(c, E(195, -105, 72, 42), q, 7, 0); shape(c, P((140, -140), (150, -185), (172, -142)), q, 6, 0)
    for i in range(5): line(c, 95 + i * 9, -10 - i * 24, 65 + i * 8, -25 - i * 24, 9, 'e8553d')
    for i in range(3): line(c, -200, 10, -270, 40 + i * 22, 8, 'e8553d')
    c.drawCircle(190, -118, 9, F('241a4a')); m = skia.Path(); m.moveTo(205, -92); m.quadTo(230, -66, 256, -98); c.drawPath(m, S(7, 'e63946'))
    c.save(); c.translate(-20, -150); emoji(c, '❤️', 0, 0, 60, 12); c.restore()
def p_mirror(c, t, a): shape(c, E(0, 0, 40, 30), 'cfeaff', 7, .1); line(c, 0, 30, 0, 60, 10)
def p_net(c, t, a):
    p = skia.Path()
    for i in range(-10, 11): p.moveTo(i * 90 - 40, 0); p.lineTo(i * 90 + 40, 230); p.moveTo(i * 90 + 40, 0); p.lineTo(i * 90 - 40, 230)
    c.drawPath(p, S(9)); c.drawPath(p, S(4, 'fff0b0')); line(c, -1000, 0, 1000, 0, 14); line(c, -1000, 0, 1000, 0, 7, 'ffd43b')
def p_box(c, t, a): shape(c, R(-90, -150, 180, 150, 6), 'd8a566', 7); shape(c, R(-18, -150, 36, 150, 0), 'f0d090', 0, 0); textbox(c, a or '', -82, -110, 164, 90, '6a3a1a', 60)
def p_burst(c, t, a):
    c.save(); c.rotate(t * 12); q = skia.Path()
    for i in range(24): r = 330 if i % 2 else 215; (q.lineTo if i else q.moveTo)(math.cos(i * math.pi / 12) * r, math.sin(i * math.pi / 12) * r)
    q.close(); shape(c, q, a or 'ff7043', 9, 0); c.restore()


PROPS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('p_')}

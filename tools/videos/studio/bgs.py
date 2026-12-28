"""Décors procéduraux. Monde : x -1300..1300, y -160..1160, sol des personnages ~930."""
import skia, math, random, functools
from draw import *
K = 1.4; X0, Y0, W, HH = -1300, -160, 2600, 1320
PAL = {
    'day': dict(sky=('4fb4f0', 'c9efff'), wall=('ffb36b', 'ff8d7a', 'ffd36e', '8fd0c0', 'f7a8c0'), ground=('e8c79a', 'cfa477'), hill=('6fc27a', '4fa86a'), win='7fc4e8', tint=None),
    'sunset': dict(sky=('6a3fa8', 'ff9d6b'), wall=('e8736a', 'd9606e', 'f0935f', 'b8648c', 'e88a7a'), ground=('b8748a', '8a5078'), hill=('6a4a8c', '523a78'), win='ffd97a', tint=('ff7a50', .10)),
    'night': dict(sky=('150f45', '3d3a8c'), wall=('4a5aa0', '5a4f98', '4f6aa8', '3f4a8a', '6a5aa0'), ground=('3f4684', '2c2f66'), hill=('2a3a70', '20305e'), win='ffe27a', tint=('20208a', .20)),
}


def surf():
    s = skia.Surface(int(W * K), int(HH * K)); c = s.getCanvas(); c.scale(K, K); c.translate(-X0, -Y0); return s, c


def cloud(c, x, y, s, a=.95):
    for dx, dy, r in ((-60, 8, 38), (-18, -14, 52), (36, -4, 44), (74, 12, 30)): c.drawCircle(x + dx * s, y + dy * s, r * s, F('fff', a))
    c.drawPath(R(x - 98 * s, y + 6 * s, 200 * s, 38 * s, 19 * s), F('fff', a))


def sky(c, p, night, rnd):
    c.drawRect(skia.Rect.MakeXYWH(X0, Y0, W, HH), grad(0, Y0, 0, 800, list(p['sky'])))
    if night:
        for _ in range(150): c.drawCircle(rnd.uniform(-1300, 1300), rnd.uniform(-160, 560), rnd.uniform(1.5, 4), F('fff', rnd.uniform(.4, 1)))
        c.drawCircle(520, 120, 230, glow(520, 120, 230, 'fff3c0', .4)); shape(c, E(520, 120, 78, 78), 'fff6d0', 6, .1)
        for x, y, r in ((495, 100, 16), (545, 140, 22), (540, 85, 9)): c.drawCircle(x, y, r, F('e8d8a0'))
    else:
        for i in range(7): cloud(c, -1150 + i * 380 + rnd.uniform(-60, 60), rnd.uniform(-20, 300), rnd.uniform(.8, 1.5), .9 if p is PAL['day'] else .35)


def hills(c, p, y=640):
    for i, k in enumerate(p['hill']):
        q = skia.Path(); q.moveTo(X0, 1160); yy = y + i * 60; q.lineTo(X0, yy)
        for x in range(-1300, 1301, 40): q.lineTo(x, yy - 70 * math.sin(x * .0035 + i * 2) - 30 * math.sin(x * .009 + i))
        q.lineTo(1300, 1160); q.close(); shape(c, q, k, 6, 0)


def tree(c, x, y, s, k='4fa86a'):
    shape(c, R(x - 13 * s, y - 120 * s, 26 * s, 120 * s, 6), '8a5a3c', 6); shape(c, P((x - 80 * s, y - 130 * s), (x - 110 * s, y - 230 * s, x - 40 * s, y - 250 * s), (x, y - 320 * s, x + 50 * s, y - 245 * s), (x + 115 * s, y - 220 * s, x + 80 * s, y - 130 * s), (x, y - 95 * s, x - 80 * s, y - 130 * s)), k, 7, .2)


def house(c, x, y, w, h, wall, p, rnd, shop=None, night=False):
    shape(c, R(x, y - h, w, h, 4), wall, 7, .1)
    k = rnd.choice(('c0523f', '8a4a78', '3f6a9a', 'a86a3a'));  k = dark(k, .45) if night else k
    st = rnd.random()
    if st < .55: shape(c, P((x - 24, y - h), (x + w * .5, y - h - w * .42), (x + w + 24, y - h)), k, 7, .18)
    else: shape(c, R(x - 16, y - h - 34, w + 32, 40, 8), k, 7, .1); shape(c, R(x + w * .65, y - h - 104, 40, 72, 4), dark(wall, .3), 6)
    n = max(1, int(w // 120)); gap = w / n
    for r in range(int((h - 200) // 150)):
        for i in range(n):
            wx, wy = x + gap * (i + .5) - 32, y - h + 42 + r * 150; lit = not night or rnd.random() < .5
            shape(c, R(wx, wy, 64, 88, 6), p['win'] if lit else '28305e', 6, .08); line(c, wx + 32, wy, wx + 32, wy + 88, 4); line(c, wx, wy + 42, wx + 64, wy + 42, 4)
            sh = dark(rnd.choice(('3fa08f', 'e0a030', '5a7ad0')), .4 if night else 0)
            for sx in (-24, 66): shape(c, R(wx + sx, wy - 2, 22, 92, 4), sh, 5, 0)
            if rnd.random() < .5: shape(c, R(wx - 8, wy + 88, 80, 17, 4), '96583a', 5, 0); [c.drawCircle(wx + 4 + q * 16, wy + 84, 10, F(rnd.choice(('ff6b81', 'ffd43b', 'ff9de0')))) for q in range(5)]
    dx = x + w / 2 - 44
    if shop:
        shape(c, R(x + 22, y - 168, w - 44, 168, 4), p['win'], 7, .08); shape(c, R(dx + w * .2, y - 160, 78, 160, 4), dark(wall, .4), 6)
        m = int((w - 10) // 46)
        for i in range(m): shape(c, P((x + 6 + i * 46, y - 214), (x + 52 + i * 46, y - 214), (x + 52 + i * 46, y - 166), (x + 29 + i * 46, y - 142, x + 6 + i * 46, y - 166)), ('e63946', 'fff')[i % 2] if not night else ('8a2f5a', '9a9ad0')[i % 2], 5, 0)
        emoji(c, shop, x + 80, y - 74, 86)
    else:
        shape(c, P((dx, y), (dx, y - 130), (dx, y - 172, dx + 44, y - 172), (dx + 88, y - 172, dx + 88, y - 130), (dx + 88, y)), dark(wall, .45), 7, .1); c.drawCircle(dx + 70, y - 74, 6, F('ffd43b'))


def ground(c, p, y=800, tiles=True):
    c.drawRect(skia.Rect.MakeLTRB(X0, y, 1300, 1160), grad(0, y, 0, 1160, list(p['ground']))); line(c, X0, y, 1300, y, 7)
    if tiles:
        for i, yy in enumerate((840, 894, 966, 1060)):
            line(c, X0, yy, 1300, yy, 4, a=.25)
            for x in range(-1300, 1400, 150 + i * 30): line(c, x + (i % 2) * 80, yy, x + (i % 2) * 80 + (x * .03), (894, 966, 1060, 1160)[i], 4, a=.25)


def town(c, p, rnd, y, night, x0=-1340, shops=('🥖', '👟', '🎩', '🧀', '🐟', '💐')):
    x = x0; i = 0
    while x < 1300:
        w = rnd.choice((230, 280, 340)); h = rnd.choice((400, 480, 560, 640)); house(c, x, y, w, h, p['wall'][(i + rnd.randint(0, 1)) % 5], p, rnd, rnd.choice(shops) if rnd.random() < .45 else None, night); x += w + rnd.choice((0, 0, 26)); i += 1


def clocktower(c, p, x, y, night):
    w = dark('f3dfae', .4) if night else 'f3dfae'
    shape(c, R(x - 90, y - 820, 180, 820, 4), w, 8, .15); shape(c, R(x - 112, y - 850, 224, 36, 6), dark(w, .12), 7, 0)
    shape(c, P((x - 112, y - 850), (x, y - 1010), (x + 112, y - 850)), '8a4a78', 8, .2); shape(c, E(x, y - 700, 72, 72), 'fffdf0', 8, 0)
    for i in range(12): q = i * math.pi / 6; line(c, x + 54 * math.cos(q), y - 700 + 54 * math.sin(q), x + 63 * math.cos(q), y - 700 + 63 * math.sin(q), 5)
    line(c, x, y - 700, x - 26, y - 726, 9); line(c, x, y - 700, x + 6, y - 750, 6)
    for yy in (560, 400, 240): shape(c, R(x - 22, y - yy, 44, 80, 22), p['win'], 6, 0)


def room(c, wall, floor, pat='stripe', y=800, base='ffffff'):
    c.drawRect(skia.Rect.MakeXYWH(X0, Y0, W, HH), grad(0, Y0, 0, y, [light(wall, .08), dark(wall, .14)]))
    if pat == 'stripe':
        for x in range(-1300, 1300, 104): c.drawRect(skia.Rect.MakeXYWH(x, Y0, 52, y - Y0), F(light(wall, .22), .35))
    if pat == 'dots':
        for i, x in enumerate(range(-1300, 1300, 76)):
            for yy in range(-140, y, 104): c.drawCircle(x, yy + (i % 2) * 52, 9, F(light(wall, .35), .6))
    if pat == 'panel':
        for x in range(-1280, 1300, 260): c.drawPath(R(x, 60, 220, 560, 10), S(6, dark(wall, .3))); c.drawPath(R(x + 14, 74, 192, 532, 8), F(light(wall, .1), .5))
    if pat == 'brick':
        for j, yy in enumerate(range(-160, y, 56)):
            line(c, X0, yy, 1300, yy, 4, dark(wall, .3), .7)
            for x in range(-1300, 1300, 130): line(c, x + (j % 2) * 65, yy, x + (j % 2) * 65, yy + 56, 4, dark(wall, .3), .7)
    c.drawRect(skia.Rect.MakeLTRB(X0, y, 1300, 1160), grad(0, y, 0, 1160, [floor, dark(floor, .3)]))
    for x in range(-3600, 3601, 200): line(c, x * .5, y, x * 1.05, 1160, 4, dark(floor, .4), .5)
    shape(c, R(X0 - 20, y - 34, W + 40, 36, 0), base, 6, 0)


def window(c, x, y, w, h, p, night=False):
    shape(c, R(x, y, w, h, 10), 'ffffff', 7, 0); c.save(); c.clipPath(R(x + 14, y + 14, w - 28, h - 28, 4)); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), grad(0, y, 0, y + h, list(p['sky'])))
    if not night: cloud(c, x + w * .5, y + h * .35, w / 330)
    else: c.drawCircle(x + w * .65, y + h * .3, 26, F('fff6d0'))
    c.drawPath(E(x + w * .3, y + h, w * .6, h * .3), F(p['hill'][0])); c.restore(); c.drawPath(R(x + 14, y + 14, w - 28, h - 28, 4), S(5)); line(c, x + w / 2, y + 10, x + w / 2, y + h - 10, 9); 
def frame(c, x, y, w, h, e, k='d8a040'): shape(c, R(x, y, w, h, 6), k, 7, .1); shape(c, R(x + 18, y + 18, w - 36, h - 36, 2), 'cfe3d8', 5, .06); emoji(c, e, x + w / 2, y + h / 2, min(w, h) * .62)
def shelf(c, x, y, w, items, rows=3, gap=170):
    shape(c, R(x, y, w, rows * gap + 24, 6), '96583a', 7, .1); n = int(w // 88)
    for r in range(rows):
        c.drawRect(skia.Rect.MakeXYWH(x + 14, y + 16 + r * gap, w - 28, gap - 16), F('5a3428'))
        for i in range(n): emoji(c, items[(i + r * 3) % len(items)], x + (i + .5) * w / n, y + gap * r + gap - 48, 90)
        shape(c, R(x + 6, y + (r + 1) * gap, w - 12, 18, 3), 'c07a45', 5, 0)
def books(c, x, y, w, rows, rnd):
    shape(c, R(x, y, w, rows * 130 + 16, 6), '6a3a2a', 7, .1)
    for r in range(rows):
        q = x + 16
        while q < x + w - 44: b = rnd.randint(16, 32); h = rnd.randint(76, 108); shape(c, R(q, y + r * 130 + 124 - h, b, h, 2), rnd.choice(('c0392b', '2f7de1', '3aa08f', 'e0a030', '7a4fa8', 'e8d8b0')), 4, 0); q += b
        shape(c, R(x + 4, y + (r + 1) * 130 - 6, w - 8, 14, 2), '96583a', 5, 0)


def make(name):
    kind, var = (name.split('.') + ['day'])[:2]; p = PAL[var if var in PAL else 'day']; night = var == 'night'; rnd = random.Random(name)
    s, c = surf(); far = None
    if kind in ('street', 'square', 'alley', 'park', 'road', 'roof', 'harbor', 'well'):
        s0, c0 = surf(); sky(c0, p, night, rnd); hills(c0, p, 600 if kind != 'park' else 560); 
        if kind == 'park' or kind == 'road':
            pass
        far = s0.makeImageSnapshot(); c.clear(0)
        if kind == 'street': town(c, p, rnd, 806, night); ground(c, p)
        if kind == 'square':
            town(c, p, rnd, 780, night); c.drawRect(skia.Rect.MakeXYWH(-330, 200, 0, 0), F('fff')); clocktower(c, p, 330, 806, night); ground(c, p)
            shape(c, E(-500, 850, 230, 44), dark('b8bdd6', .3 if night else 0), 7, .1); shape(c, E(-500, 836, 196, 28), '5ac0e8', 5, 0); shape(c, R(-522, 690, 44, 146, 8), dark('cfd4ea', .3 if night else 0), 6); shape(c, E(-500, 690, 84, 20), dark('cfd4ea', .3 if night else 0), 6, .1)
        if kind == 'alley':
            p2 = p; c.drawRect(skia.Rect.MakeLTRB(-280, 806, 280, 1160), F(p['ground'][0])); ground(c, p)
            for sd in (-1, 1):
                k = p['wall'][1 if sd < 0 else 0]; shape(c, P((sd * 1320, -200), (sd * 300, 60), (sd * 300, 806), (sd * 1320, 1040)), k, 9, .12, sd)
                for i, x in enumerate((420, 700, 1040)):
                    h = 105 + i * 38; y = 330 - i * 26; shape(c, P((sd * x, y), (sd * (x + h * .62), y - 14), (sd * (x + h * .62), y + h + 12), (sd * x, y + h)), p['win'], 7, .1)
                for q in range(7): xx = 360 + rnd.uniform(0, 850); yy = rnd.uniform(520, 780); c.drawPath(R(sd * xx - 26, yy, 52, 20, 3), F(dark(k, .22)))
            for i in range(9): xx = -290 + i * 72; shape(c, R(xx - 20, 170 + 60 * math.sin(i / 8 * math.pi), 42, 62, 4), rnd.choice(('ffffff', 'ffd43b', '8fd0f0', 'ff9db0')), 5, .1)
            c.drawPath(P((-300, 160), (0, 300, 300, 160), close=False), S(5)); shape(c, R(760, 850, 130, 150, 10), '5f7a6a', 8); shape(c, R(744, 826, 162, 34, 10), '7a9a86', 8, 0)
        if kind == 'park':
            for x, z in ((-1100, 1.3), (-760, 1), (-120, .8), (640, 1.1), (1050, 1.4)): tree(c, x, 800, z, dark('5fbb6a', .45 if night else 0))
            c.drawRect(skia.Rect.MakeLTRB(X0, 796, 1300, 1160), grad(0, 796, 0, 1160, [dark('8fd86a', .5 if night else 0), dark('5fb050', .5 if night else 0)])); line(c, X0, 796, 1300, 796, 7)
            shape(c, P((-1300, 960), (0, 860, 1300, 950), (1300, 1060), (0, 970, -1300, 1090)), p['ground'][0], 6, 0)
            for _ in range(46): x, y = rnd.uniform(-1300, 1300), rnd.uniform(815, 1150); c.drawCircle(x, y, 7, F(rnd.choice(('fff', 'ffd43b', 'ff9de0'))))
        if kind == 'well':
            town(c, p, rnd, 790, night); ground(c, p); g = dark('b8bdd6', .3 if night else 0)
            for x in (-150, 134): shape(c, R(x, 520, 20, 300, 3), '96583a', 7)
            shape(c, P((-210, 530), (0, 400), (210, 530)), dark('c0523f', .35 if night else 0), 8, .15); shape(c, E(0, 800, 190, 40), '20306a', 8, 0); shape(c, P((-190, 800), (0, 880, 190, 800), (180, 910), (0, 970, -180, 910)), g, 8, .15)
            for x in (-110, -40, 40, 110): line(c, x, 852, x, 912, 5, a=.4)
        if kind == 'road':
            for x, z in ((-1150, 1), (-420, .8), (300, .9), (1120, 1.1)): tree(c, x, 780, z, dark('5fbb6a', .45 if night else 0))
            c.drawRect(skia.Rect.MakeLTRB(X0, 776, 1300, 1160), F(dark('8fd86a', .5 if night else 0))); shape(c, R(X0 - 20, 836, W + 40, 260, 0), '5a5a7a' if not night else '3a3a62', 7, 0)
            for x in range(-1300, 1300, 220): c.drawPath(R(x, 958, 120, 16, 4), F('ffe9a0'))
        if kind == 'roof':
            town(c, p, rnd, 1120, night); shape(c, R(X0 - 20, 860, W + 40, 400, 0), dark('c0523f', .4 if night else 0), 9, 0)
            for j, yy in enumerate(range(880, 1160, 60)):
                for x in range(-1300, 1300, 86): c.drawPath(P((x + (j % 2) * 43, yy), (x + 43 + (j % 2) * 43, yy + 62, x + 86 + (j % 2) * 43, yy), close=False), S(5, a=.5))
            shape(c, R(700, 640, 130, 240, 4), 'b8605a', 8); shape(c, R(680, 616, 170, 34, 4), '96483f', 7, 0)
        if kind == 'harbor':
            c.drawRect(skia.Rect.MakeLTRB(X0, 640, 1300, 900), grad(0, 640, 0, 900, ['4ab0d8' if not night else '2a3a80', '2a80b8' if not night else '1a2458'])); line(c, X0, 640, 1300, 640, 6)
            for _ in range(40): x, y = rnd.uniform(-1300, 1200), rnd.uniform(660, 820); line(c, x, y, x + 60, y, 5, 'fff', .4)
            emoji(c, '⛵', -600, 590, 280); emoji(c, '🚢', 560, 590, 380); shape(c, R(X0 - 20, 840, W + 40, 400, 0), 'b88050', 8, 0)
            for x in range(-1300, 1300, 130): line(c, x, 840, x * 1.3, 1160, 5, a=.5)
    elif kind == 'sky':
        sky(c, p, night, rnd)
        for i in range(5): cloud(c, -1000 + i * 500, 900 + (i % 2) * 110, 2.3, .9 if not night else .3)
    elif kind == 'space':
        sky(c, PAL['night'], True, rnd); shape(c, E(0, 1500, 1500, 720), '4aa8e0', 10, .1); c.save(); c.clipPath(E(0, 1500, 1500, 720)); [c.drawPath(E(x, y, a, b), F('6fc27a')) for x, y, a, b in ((-500, 940, 260, 80), (200, 900, 330, 70), (700, 1050, 200, 90))]; c.restore()
    elif kind == 'burst':
        k = {'day': ('ff8a3d', 'ffb03d'), 'night': ('4a2f9a', '6a45c0'), 'sunset': ('e6396a', 'ff6b81'), 'blue': ('1f8fd0', '45b4ea'), 'green': ('2f9e6e', '4fc08a')}[var]
        c.drawRect(skia.Rect.MakeXYWH(X0, Y0, W, HH), F(k[0]))
        for i in range(0, 32, 2): a, b = i * math.pi / 16, (i + 1) * math.pi / 16; c.drawPath(P((0, 540), (2600 * math.cos(a), 540 + 2600 * math.sin(a)), (2600 * math.cos(b), 540 + 2600 * math.sin(b))), F(k[1]))
        for x in range(-1300, 1300, 60):
            for y in range(800, 1160, 60): c.drawCircle(x + (y // 60 % 2) * 30, y, (y - 780) / 26, F(dark(k[0], .25), .4))
    elif kind == 'office':
        room(c, 'f0b87a', 'a8623c', 'stripe'); window(c, -1000, 120, 360, 400, p, night); books(c, 620, 170, 420, 4, rnd); frame(c, -360, 150, 220, 260, '🏆'); frame(c, 220, 180, 230, 200, '⛰️'); emoji(c, '🪴', -520, 690, 240)
    elif kind == 'hall':
        room(c, 'b05a7a', 'c9a06a', 'panel')
        for x in (-1000, -420, 420, 1000): shape(c, R(x - 46, -160, 92, 960, 4), 'f3e6cc', 8, .16); shape(c, R(x - 66, 740, 132, 62, 4), 'e0cfa8', 7, .1)
        shape(c, P((-190, 800), (-120, 800), (-300, 1160), (-620, 1160)), 'd8324a', 0, 0); shape(c, P((-240, 798), (240, 798), (640, 1170), (-640, 1170)), 'd8324a', 7, 0); frame(c, -150, 130, 300, 340, '🎩')
    elif kind == 'court':
        room(c, '8a5a4a', 'b8804a', 'panel'); shape(c, R(-460, 480, 920, 330, 10), 'a8623c', 9, .06); shape(c, R(-500, 456, 1000, 44, 8), 'd08a55', 8, 0); emoji(c, '⚖️', 0, 640, 200); [shape(c, R(x, 620, 380, 190, 8), '96583a', 8, .08) for x in (-1000, 620)]; emoji(c, '🦉', 0, 230, 230)
    elif kind == 'bedroom':
        room(c, '6fa8d8' if not night else '3f4f92', 'c08a5a' if not night else '5a4a72', 'dots'); window(c, 300, 130, 380, 400, p, night); frame(c, -260, 170, 220, 220, '🦆'); shape(c, R(-1080, 330, 280, 470, 8), 'b8754a', 8, .12); line(c, -940, 336, -940, 790, 6); shelf(c, 800, 260, 260, ['🧸', '🪀', '📚'], 3)
    elif kind == 'kitchen':
        room(c, 'ffd98a', 'e8e0f0', 'dots'); window(c, -180, 130, 360, 320, p, night); shape(c, R(-1100, 540, 760, 262, 6), 'e86a5a', 8, .06); shape(c, R(-1120, 516, 800, 34, 6), 'f6f0e0', 7, 0); [c.drawPath(R(-1080 + i * 245, 580, 220, 190, 8), S(6)) for i in range(3)]; shape(c, R(600, 170, 300, 632, 24), 'e6f0f8', 8, .12); line(c, 600, 400, 900, 400, 6); line(c, 640, 300, 640, 370, 11); line(c, 640, 440, 640, 560, 11); shelf(c, -1060, 110, 540, ['🍯', '🫖', '🥫', '🍶', '☕'], 2, 150); emoji(c, '🍳', -900, 480, 130)
    elif kind == 'school':
        room(c, '9ad0a8', 'c99a60', 'none'); shape(c, R(-560, 130, 1120, 480, 8), '2f6a55', 10, .04); c.drawPath(R(-578, 112, 1156, 516, 12), S(20, 'b8754a')); c.drawPath(R(-590, 100, 1180, 540, 14), S(6)); frame(c, -980, 170, 250, 250, '🌍'); books(c, 760, 300, 340, 4, rnd)
    elif kind == 'shop':
        room(c, 'f7a8b8', 'd8c8e8', 'stripe'); its = {'day': ['👟', '🧦', '🥾', '👞', '👢'], 'sunset': ['🐟', '🥫', '🧶', '🍤', '🥛'], 'night': ['⚓', '🪢', '🧲', '🪝', '🎈']}[var]; shelf(c, -1120, 130, 620, its, 4, 160); shelf(c, 460, 130, 640, its[::-1], 4, 160); frame(c, -330, 110, 640, 170, its[0], 'e63946')
    elif kind == 'jail':
        room(c, '8088a8', '6a7090', 'brick', base='5a6080'); shape(c, R(-160, 150, 320, 230, 8), '4fb4f0' if not night else '20206a', 10, 0); [line(c, x, 150, x, 380, 20) or line(c, x, 150, x, 380, 9, '9aa0c0') for x in (-90, -30, 30, 90)]; emoji(c, '🕸️', -900, 0, 260)
        for i in range(17): line(c, -760 + (i // 5) * 130 + (i % 5) * 22 - (88 if i % 5 == 4 else 0), 470, -760 + (i // 5) * 130 + (i % 5) * 22, 550 if i % 5 != 4 else 500, 7, 'fff', .8)
    elif kind == 'lab':
        room(c, '6ac0c8', 'c8d8e8', 'none'); shelf(c, -1100, 150, 560, ['🧪', '⚗️', '🔬', '🧫', '🧲'], 3); shape(c, R(480, 140, 600, 460, 16), '1d2450', 9, 0); [c.drawCircle(540 + i * 70, 200 + (i * 53) % 330, 13, F(('5dffb0', 'ffd43b', 'ff6b81')[i % 3])) for i in range(8)]; [line(c, 540 + i * 70, 200 + (i * 53) % 330, 610 + i * 70, 200 + ((i + 1) * 53) % 330, 5, '5dffb0') for i in range(7)]; emoji(c, '🧬', -60, 330, 330)
    elif kind == 'tv':
        room(c, '2f3f9a', '5a5ab8', 'none', base='ff7ab0'); [shape(c, R(x, 60, 300, 420, 20), k, 8, 0) for x, k in ((-1050, 'ff7ab0'), (-690, '4ab8f0'), (390, 'ffd43b'), (750, '4ade80'))]; shape(c, E(0, 250, 250, 210), 'ffffff', 10, 0); textbox(c, 'WOBBLE/NEWS', -200, 110, 400, 280, 'e63946', 150)
    elif kind == 'cafe':
        room(c, 'c97a4a', '8a5a48', 'panel'); shelf(c, -300, 110, 620, ['☕', '🫖', '🍶', '🥛', '🍵'], 2, 160); window(c, -1060, 150, 420, 400, p, night); frame(c, 640, 180, 300, 260, '🐈'); shape(c, R(-420, 600, 860, 204, 8), '96583a', 8, .06); shape(c, R(-446, 574, 912, 40, 8), 'e0a868', 7, 0)
    elif kind == 'factory':
        room(c, '7a86b0', '8a90a8', 'brick', base='ffd43b'); [shape(c, R(x, -170, 60, 560, 4), 'c0623f', 8, .2) for x in (-900, -300, 520)]; [emoji(c, '⚙️', x, y, z) for x, y, z in ((-650, 260, 330), (120, 200, 400), (850, 300, 360))]
        shape(c, R(X0 - 20, 690, W + 40, 60, 6), '4a4a6a', 8, 0)
    elif kind == 'bunker':
        room(c, '5a6a5a', '6a6a5a', 'brick', base='3a4a3a'); shelf(c, -1050, 230, 520, ['🥫', '🔦', '🧻', '🥫', '🧦'], 3); shape(c, E(640, 420, 210, 210), '9aa0b0', 12, .2); shape(c, E(640, 420, 80, 80), '6a7080', 8, .2); [line(c, 640, 420, 640 + 130 * math.cos(i * 1.047), 420 + 130 * math.sin(i * 1.047), 16) for i in range(6)]
    else: raise KeyError(name)
    if p['tint'] and kind not in ('burst', 'space', 'sky'):
        for q in ([c]): q.saveLayer(None, skia.Paint(BlendMode=skia.BlendMode.kSrcATop)); q.drawColor(col(p['tint'][0], p['tint'][1])); q.restore()
    return far, s.makeImageSnapshot()


@functools.lru_cache(7)
def get(name): return make(name)

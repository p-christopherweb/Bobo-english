import sys, os, json, subprocess, hashlib, numpy as np, soundfile as sf, time, re
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import engine as en, sound
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
mode, ep = sys.argv[1], sys.argv[2]; W = en.WORK; OUT = os.path.join(W, ep); os.makedirs(OUT, exist_ok=True)


def warm(z):
    n, k = z; os.sched_setaffinity(0, {n}); return [en.tts(*q) for q in k] and None


def mixdown(shots, tot):
    S = sound.SR; n = int(tot * S) + 1; vo = np.zeros(n + S, np.float32); fxs = np.zeros((n + 4 * S, 2), np.float32)
    for s in shots:
        for t, w, tx, a in s['au']: b = resample_poly(a, 2, 1).astype(np.float32); i = int((s['t0'] + t) * S); vo[i:i + len(b)] += b
        q = [('pop', i['at']) for i in s['items'] if i['at'] > 0]
        for z in filter(None, s['sfx'].split(',')): nm, _, at = z.strip().partition('@'); q.append((nm, s['dur'] - .5 if at == 'end' else float(at or 0)))
        for nm, at in q: b = sound.fx(nm); i = int((s['t0'] + at) * S); m = min(len(b), len(fxs) - i); fxs[i:i + m] += b[:m] * (.5 if nm == 'pop' else 1)
    vo = vo[:n]; fxs = fxs[:n]; mu = np.zeros((n, 2), np.float32); segs = []
    for s in shots:
        if s['music'] != (segs[-1][0] if segs else ''): segs.append([s['music'], s['t0'], 0])
        segs[-1][2] = s['t0'] + s['dur']
    for st, a, b in segs:
        if st == 'none': continue
        l = sound.music(st); i, j = int(a * S), min(n, int((b + .6) * S)); x = np.take(l, np.arange(j - i) % len(l), axis=0).copy(); f = min(len(x) // 3, int(.6 * S)); x[:f // 3] *= np.linspace(0, 1, f // 3)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; mu[i:j] += x
    f = min(n, 3 * S); mu[-f:] *= np.linspace(1, 0, f)[:, None]
    e = maximum_filter1d(np.abs(vo[::48]), 350); e = uniform_filter1d((e > .02).astype(np.float32), 260); d = np.interp(np.arange(n) / 48, np.arange(len(e)), e)
    mu *= (.62 - .37 * d)[:, None].astype(np.float32); m = vo[:, None] * 1.0 + mu + fxs * .75; raw = f'{OUT}/mix.wav'; sf.write(raw, m, S)
    act = np.abs(vo) > .01; print('voix %.1f dB, musique sous la voix %.1f dB' % tuple(20 * np.log10(np.sqrt((q ** 2).mean())) for q in (vo[act], mu[act])))
    lo = lambda f: json.loads(re.search(r'\{[^{}]*\}\s*$', subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr).group())
    q = lo(raw); g = -14 - float(q['input_i']); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=0.84:attack=5:release=50:level=false,aresample=48000', f'{OUT}/final.wav'], check=True)
    q = lo(f'{OUT}/final.wav'); print('LUFS', q['input_i'], 'dBTP', q['input_tp'])


def srt(shots):
    def tc(x): return '%02d:%02d:%02d,%03d' % (x // 3600, x // 60 % 60, x % 60, x * 1000 % 1000)
    k = 0
    with open(f'{OUT}/{ep}.srt', 'w') as f:
        for s in shots:
            for t, w, tx, a in s['au']: k += 1; b = s['t0'] + t; f.write(f"{k}\n{tc(b)} --> {tc(b + len(a) / en.SR)}\n{tx}\n\n")


if __name__ == '__main__':
    shots = en.parse(f'{en.ROOT}/{ep}.txt'); t = time.time(); L = [(w, x) for s in shots for w, x in s['ut']]
    if mode == 'check':
        for s in shots:
            for z in filter(None, s['sfx'].split(',')): assert z.strip().partition('@')[0] in sound.FXS, (s['ln'], z)
            assert s['bg'].split('.')[1] in ('day', 'night', 'sunset', 'blue', 'green'), s['bg']
        print(ep, len(shots), 'plans', sum(len(x.split()) for _, x in L), 'mots, décors', len({s['bg'] for s in shots})); sys.exit()
    with ProcessPoolExecutor(4) as ex: list(ex.map(warm, [(i, L[i::4]) for i in range(4)]))
    tot = en.build(shots); print('durée %d:%02d' % (tot // 60, tot % 60), 'tts', round(time.time() - t))
    for a, b in zip([None] + shots, shots): b['iris'] = a is not None and a['bg'] != b['bg'] and a['music'] != b['music'] and not b['bg'].startswith('burst')
    if mode == 'time': sys.exit()
    title = en.TITLE.get(f'{en.ROOT}/{ep}.txt', '')
    if mode in ('sheet', 'vsheet'):
        import skia, vertical as vt
        cols = 7
        if mode == 'vsheet':
            for pg in range(0, len(shots), 30):
                su = skia.Surface(10 * 216, 3 * 384); c = su.getCanvas()
                for i, s in enumerate(shots[pg:pg + 30]): x = skia.Surface(1080, 1920); vt.prep(s); vt.frame(x.getCanvas(), s, s['vc'], s['dur'] * .72, title); c.drawImageRect(x.makeImageSnapshot(), skia.Rect.MakeXYWH(i % 10 * 216, i // 10 * 384, 214, 380), en.LIN); en.text(c, str(s['ln']), i % 10 * 216 + 30, i // 10 * 384 + 70, 26, 'ff0000', lw=5)
                su.makeImageSnapshot().save(f'{OUT}/vsheet{pg // 30}.png')
            sys.exit()
        for pg in range(0, len(shots), 42):
            g = shots[pg:pg + 42]; su = skia.Surface(cols * 384, 6 * 216); c = su.getCanvas()
            for i, s in enumerate(g): c.save(); c.translate(i % cols * 384, i // cols * 216); c.clipRect(skia.Rect.MakeWH(384, 216)); c.scale(.2, .2); x = skia.Surface(1920, 1080); en.frame(x.getCanvas(), s, en.cams(s), s['dur'] * .72); c.drawImage(x.makeImageSnapshot(), 0, 0, en.LIN); en.text(c, str(s['ln']), 60, 90, 80, 'ffff00', lw=16); c.restore()
            su.makeImageSnapshot().save(f'{OUT}/sheet{pg // 42}.png')
        sys.exit()
    V = mode == 'vrender'; import vertical as vt; assert title or not V, 'ligne #title manquante'
    NAME = ep + ('_9x16' if V else '')
    eng = (open(en.ROOT + '/vertical.py').read() + title if V else '') + open(en.ROOT + '/engine.py').read() + open(en.ROOT + '/draw.py').read() + open(en.ROOT + '/bgs.py').read()
    jobs = [((s, f"{OUT}/{hashlib.md5((s['raw'] + str(s['n']) + str(s['iris']) + eng).encode()).hexdigest()}.mp4") + ((title,) if V else ())) for s in shots]
    if len(sys.argv) > 3: jobs = jobs[:int(sys.argv[3])]; shots = shots[:int(sys.argv[3])]; tot = shots[-1]['t0'] + shots[-1]['dur']
    order = sorted(jobs, key=lambda j: j[0]['bg'])
    with ProcessPoolExecutor(4) as ex: list(ex.map(vt.render_shot if V else en.render_shot, order, chunksize=3))
    print('rendu', round(time.time() - t)); mixdown(shots, tot); srt(shots)
    open(f'{OUT}/{mode}.lst', 'w').write(''.join(f"file '{f}'\n" for _, f, *_ in jobs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/{mode}.lst', '-i', f'{OUT}/final.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/{NAME}.mp4'], check=True); print('fini', round(time.time() - t), os.path.getsize(f'{OUT}/{NAME}.mp4') / 1e6, 'Mo')

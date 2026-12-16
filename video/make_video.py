"""Explainer-video builder with motion-design chart scenes.

Extended copy of the explainer-video skill renderer, for the Marketing Strategy course.
Usage:  PY make_video.py spec.json OUT_DIR [--only ID ...] [--no-player]

Scene types: title, statement, bullets, image (as in the skill) plus
  cards    row of 2-5 cards appearing one by one
  grid     2x2 matrix with optional row/column headers (Ansoff, SWOT, ...)
  steps    numbered list (vertical) or flow of chips with arrows (flow: true)
  formula  one big formula with notes appearing below
  chart    animated chart, chart.kind in: bars, line, bcg, map, waterfall, seg
Item timing: an item with "at": k appears when sentence k starts (0-based);
otherwise items follow sentences 1, 2, 3... or are spread over the scene.
"""
import asyncio, json, math, os, re, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont
import edge_tts, imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1920, 1080, 25
SS = 2  # supersampling for animated charts

THEMES = {
    "light": {"bg": "#FFFFFF", "ink": "#0B0B0C", "muted": "#9A9AA0", "sub": "#6B6B70", "accent": "#2A78D6",
              "card": "#F4F4F5", "card2": "#E8E8EB", "grid": "#ECECEE",
              "s": ["#2A78D6", "#EB6834", "#1BAF7A", "#EDA100", "#E87BA4"], "up": "#0F8A3C", "down": "#D03B3B"},
}
STYLES = {"minimal": (24, 0.55), "smooth": (48, 0.45), "dynamic": (90, 0.35), "static": (0, 0.25)}

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(int(round(a[i] * t + b[i] * (1 - t))) for i in range(3))
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def back(p):
    p = clamp(p); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2

# ---------- fonts ----------
CANDS = [('/System/Library/Fonts/HelveticaNeue.ttc', {'reg': 0, 'bold': 1, 'light': 7, 'med': 10}),
         ('/Library/Fonts/Arial.ttf', None), ('/System/Library/Fonts/Supplemental/Arial.ttf', None),
         ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', None)]
FB = next((p for p in ['/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
                       '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'] if os.path.exists(p)), None)
_fc = {}
def font(size, w='reg'):
    key = (int(size), w)
    if key in _fc: return _fc[key]
    f = ImageFont.load_default()
    for p, idx in CANDS:
        if os.path.exists(p):
            try: f = ImageFont.truetype(p, int(size), index=idx.get(w, 0)) if idx else ImageFont.truetype(p, int(size))
            except OSError: f = ImageFont.truetype(p, int(size), index=idx['reg'])
            break
    _fc[key] = f; return f
FORCE = set('→←↑↓⇒')
_miss = {}
def has(f, ch):
    if ch in FORCE: return False
    key = (f.path, getattr(f, 'index', 0), f.size)
    if key not in _miss: _miss[key] = f.getmask('').getbbox()
    return f.getmask(ch).getbbox() != _miss[key]
def tlen(dr, text, f):
    x = 0
    for ch in text:
        if FB and not ch.isspace() and not has(f, ch): x += dr.textlength(ch, font=ImageFont.truetype(FB, int(f.size * 1.1)))
        else: x += dr.textlength(ch, font=f)
    return x
def dtext(dr, xy, text, f, fill, anchor='l'):
    """Draw text with glyph fallback. anchor: l (left), m (centre), r (right) on x."""
    x, y = xy
    if anchor != 'l':
        w_ = tlen(dr, text, f); x -= w_ / 2 if anchor == 'm' else w_
    for ch in text:
        if FB and not ch.isspace() and not has(f, ch):
            af = ImageFont.truetype(FB, int(f.size * 1.1)); dr.text((x, y - f.size * 0.2), ch, font=af, fill=fill)
            x += dr.textlength(ch, font=af)
        else:
            dr.text((x, y), ch, font=f, fill=fill); x += dr.textlength(ch, font=f)
def wrap(dr, text, f, maxw):
    lines, cur = [], ''
    for w_ in text.split():
        t = (cur + ' ' + w_).strip()
        if tlen(dr, t, f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    return lines + [cur] if cur else lines

# ---------- voice ----------
def clean(t):
    t = t.replace('&', ' and ').replace('→', ', ').replace('“', '').replace('”', '').replace('≈', 'about ')
    return re.sub(r'\s+', ' ', t).strip()
async def tts(text, out):
    c = edge_tts.Communicate(clean(text), VOICE, rate=RATE, boundary="SentenceBoundary")
    audio, sents = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "SentenceBoundary":
            sents.append([ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]])
    if not audio: raise RuntimeError('no audio')
    open(out, 'wb').write(audio)
    return sents

def tts_cached(text, out):
    """Voice track with retries, cached by (voice, rate, text) so re-renders stay offline."""
    import hashlib, time
    cdir = os.path.join(CACHE_DIR, '_tts_cache'); os.makedirs(cdir, exist_ok=True)
    key = hashlib.sha1(f'{VOICE}|{RATE}|{clean(text)}'.encode()).hexdigest()[:16]
    mp3c, js = os.path.join(cdir, key + '.mp3'), os.path.join(cdir, key + '.json')
    if not (os.path.exists(mp3c) and os.path.exists(js)):
        for k in range(6):
            try:
                sents = asyncio.run(tts(text, mp3c)); json.dump(sents, open(js, 'w')); break
            except Exception as e:
                if k == 5: raise
                print(f'    tts retry {k + 1}: {type(e).__name__}', flush=True); time.sleep(4 + 6 * k)
    shutil.copy(mp3c, out)
    return json.load(open(js))

# ---------- layers ----------
def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
class Scene:
    def __init__(self, tmp): self.tmp, self.layers, self.seq = tmp, [], None
    def add(self, img, t0, kind='up', name=None):
        bb = img.getbbox()
        if not bb: return
        p = os.path.join(self.tmp, f'{name or len(self.layers)}.png'); img.crop(bb).save(p)
        self.layers.append((p, bb[0], bb[1], t0, kind))

def cue_times(items, sents, end, s2):
    """When each item appears: explicit sentence index, else one sentence each, else spread."""
    n = len(items); out = []
    one_each = len(sents) >= n + 1
    a = s2 + 0.6; b = max(a + 0.5, end - 1.8)
    for i, it in enumerate(items):
        if isinstance(it, dict) and it.get('at') is not None and sents:
            k = min(int(it['at']), len(sents) - 1); out.append(sents[k][0] + 0.15)
        elif one_each and sents: out.append(sents[i + 1][0] + 0.15)
        elif n > 1: out.append(a + i * (b - a) / (n - 1))
        else: out.append(a)
    return out

# ======================================================================
# Animated charts: frame(t) -> RGB image of the chart box, drawn at SS x
# ======================================================================
class Ctx:
    def __init__(self, T, box):
        self.T = T; self.x0, self.y0, self.x1, self.y1 = box
        self.w, self.h = self.x1 - self.x0, self.y1 - self.y0
        self.BG = hexrgb(T['bg']); self.INK = hexrgb(T['ink']); self.SUB = hexrgb(T['sub']); self.MUT = hexrgb(T['muted'])
        self.ACC = hexrgb(T['accent']); self.GRID = hexrgb(T['grid']); self.CARD = hexrgb(T['card']); self.CARD2 = hexrgb(T['card2'])
        self.S = [hexrgb(c) for c in T['s']]; self.UP = hexrgb(T['up']); self.DOWN = hexrgb(T['down'])
    def col(self, c, default=None):
        if c is None: return default or self.ACC
        if isinstance(c, int): return self.S[c % len(self.S)]
        if c in ('up', 'down', 'muted', 'sub', 'ink', 'accent'): return {'up': self.UP, 'down': self.DOWN, 'muted': self.MUT, 'sub': self.SUB, 'ink': self.INK, 'accent': self.ACC}[c]
        return hexrgb(c)
    def new(self):
        im = Image.new('RGB', (self.w * SS, self.h * SS), self.BG); return im, ImageDraw.Draw(im)
    def f(self, size, w='reg'): return font(size * SS, w)
    def text(self, dr, x, y, s, size, color, w='reg', anchor='l', alpha=1.0):
        if alpha <= 0.01: return
        dtext(dr, (x * SS, y * SS), s, self.f(size, w), mix(color, self.BG, alpha), anchor)
    def line(self, dr, pts, color, width, alpha=1.0):
        dr.line([(x * SS, y * SS) for x, y in pts], fill=mix(color, self.BG, alpha), width=int(width * SS), joint='curve')
    def circle(self, dr, x, y, r, fill=None, outline=None, width=0, alpha=1.0, bg=None):
        base = bg or self.BG
        dr.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
                   fill=mix(fill, base, alpha) if fill else None, outline=mix(outline, base, alpha) if outline else None, width=int(width * SS))
    def rrect(self, dr, x0, y0, x1, y1, r, fill, alpha=1.0, bg=None):
        if x1 - x0 < 1 or y1 - y0 < 1: return
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        dr.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill=mix(fill, bg or self.BG, alpha))

def fmtv(v, spec):
    d = spec.get('dec', 0); s = f"{abs(v):,.{d}f}"
    sign = '−' if v < 0 else ('+' if spec.get('signed') and v > 0 else '')
    return f"{sign}{spec.get('pre', '')}{s}{spec.get('suf', '')}"

def nice_ticks(lo, hi, n=4):
    span = hi - lo or 1; raw = span / n; mag = 10 ** math.floor(math.log10(raw)); r = raw / mag
    step = (1 if r <= 1 else 2 if r <= 2 else 2.5 if r <= 2.5 else 5 if r <= 5 else 10) * mag
    a = math.floor(lo / step) * step; out = []; v = a
    while v <= hi + step / 2: out.append(round(v, 10)); v += step
    return out

# ---- bars ----
def chart_bars(c, sp, times):
    items = sp['items']; n = len(items)
    lab = sp.get('labelw', 430); valw = 170
    rowh = min(sp.get('rowh', 104), c.h / n); bh = min(sp.get('barh', 46), rowh * 0.55)
    top = (c.h - rowh * n) / 2
    mx = sp.get('max') or max(abs(i['value']) for i in items)
    bw = c.w - lab - valw
    anyhl = any(i.get('hl') for i in items)
    anims = [(times[i], 1.0) for i in range(n)]
    def draw(t):
        im, dr = c.new()
        for i, it in enumerate(items):
            p = (t - times[i]) / 1.0
            if p <= 0: continue
            y = top + i * rowh + (rowh - bh) / 2
            a = clamp(p * 2.5)
            hl = it.get('hl')
            c.text(dr, 0, y + bh / 2 - 19, it['label'], 34, c.INK if (hl or not anyhl) else c.SUB, 'bold' if hl else 'reg', alpha=a)
            if sp.get('track'): c.rrect(dr, lab, y, lab + bw, y + bh, 10, c.CARD, alpha=a)
            L = max(6, abs(it['value']) / mx * bw) * ease(p)
            color = c.col(it.get('color'), c.ACC if (hl or not anyhl) else c.MUT)
            al = 1.0 if (hl or not anyhl) else 0.55
            c.rrect(dr, lab, y, lab + L, y + bh, 10, color, alpha=al * a)
            c.text(dr, lab + L + 18, y + bh / 2 - 19, it.get('text') or fmtv(it['value'], sp), 34, c.INK, 'bold', alpha=clamp((p - 0.5) * 3))
        return im
    return draw, anims

# ---- segmented bar ----
def chart_seg(c, sp, times):
    items = sp['items']; tot = sum(i['value'] for i in items); n = len(items)
    bh = sp.get('barh', 120); y = c.h * 0.32
    anims = [(times[i], 0.9) for i in range(n)]
    def draw(t):
        im, dr = c.new(); x = 0
        for i, it in enumerate(items):
            seg = it['value'] / tot * c.w; p = (t - times[i]) / 0.9
            if p > 0:
                gap = 6 if i < n - 1 else 0
                c.rrect(dr, x, y, x + max(2, (seg - gap) * ease(p)), y + bh, 14, c.col(it.get('color', i)))
                a = clamp((p - 0.3) * 2)
                c.text(dr, x + 4, y + bh + 30, it.get('text') or fmtv(it['value'], sp), 54, c.INK, 'bold', alpha=a)
                for k, ln in enumerate(wrap(dr, it['label'], c.f(28), max(60, seg - 20) * SS)[:3]):
                    c.text(dr, x + 4, y + bh + 100 + k * 36, ln, 28, c.SUB, alpha=a)
            x += seg
        return im
    return draw, anims

# ---- line ----
def chart_line(c, sp, times):
    xs = sp['x']; series = sp['series']; n = len(xs)
    padl, padr, padt, padb = 150, 90, 60, 70
    allv = [v for s in series for v in s['values']]
    lo = sp.get('ymin', min(allv)); hi = sp.get('ymax', max(allv))
    ticks = nice_ticks(lo, hi, sp.get('yticks', 4)); lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    xn = sp.get('xnum') or list(range(n)); xa, xb = min(xn), max(xn)
    X = lambda v: padl + (v - xa) / (xb - xa) * (c.w - padl - padr)
    Y = lambda v: padt + (1 - (v - lo) / (hi - lo)) * (c.h - padt - padb)
    t_axes = times[0] - 0.6 if times else 0.3
    draw_d = sp.get('draw', 2.6)
    st = times[1:] if len(times) > len(series) else times
    st = (list(st) + [st[-1]] * len(series))[:len(series)] if st else [0.8] * len(series)
    notes = sp.get('notes', []); nt = sp.get('_note_times', [])
    anims = [(t_axes, 0.6)] + [(st[j], draw_d) for j in range(len(series))] + [(x, 0.6) for x in nt]
    def draw(t):
        im, dr = c.new()
        a = clamp((t - t_axes) / 0.6)
        for tk in ticks:
            c.line(dr, [(padl, Y(tk)), (c.w - padr, Y(tk))], c.GRID, 2, alpha=a)
            c.text(dr, padl - 24, Y(tk) - 16, fmtv(tk, sp), 28, c.SUB, anchor='r', alpha=a)
        for i, lab in enumerate(xs):
            if sp.get('xskip') and i % sp['xskip'] and i != n - 1: continue
            c.text(dr, X(xn[i]), c.h - padb + 26, lab, 28, c.SUB, anchor='m', alpha=a)
        for j, s in enumerate(series):
            p = ease((t - st[j]) / draw_d)
            if p <= 0: continue
            col = c.col(s.get('color', j))
            pts = [(X(xn[i]), Y(v)) for i, v in enumerate(s['values'])]
            segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
            total = sum(segs); goal = total * p; part = [pts[0]]; acc = 0; reached = 0
            for i, d in enumerate(segs):
                if acc + d <= goal: part.append(pts[i + 1]); acc += d; reached = i + 1
                else:
                    f_ = (goal - acc) / d if d else 0
                    part.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f_, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f_)); break
            if s.get('area', len(series) == 1) and len(part) > 1:
                base = Y(max(lo, min(hi, sp.get('base', lo))))
                poly = [(x * SS, y * SS) for x, y in part] + [(part[-1][0] * SS, base * SS), (part[0][0] * SS, base * SS)]
                dr.polygon(poly, fill=mix(col, c.BG, 0.12))
            if s.get('dash'):
                for i in range(len(part) - 1):
                    (x0, y0), (x1, y1) = part[i], part[i + 1]; d = math.dist(part[i], part[i + 1]); k = 0
                    while k < d:
                        e = min(d, k + 16); c.line(dr, [(x0 + (x1 - x0) * k / d, y0 + (y1 - y0) * k / d), (x0 + (x1 - x0) * e / d, y0 + (y1 - y0) * e / d)], col, 6); k += 28
            else:
                c.line(dr, part, col, 6)
            for i in range(reached + 1):
                c.circle(dr, pts[i][0], pts[i][1], 11, fill=col, outline=c.BG, width=4)
            if s.get('name') and len(series) > 1 and p > 0.95:
                lx, ly = pts[-1]; c.text(dr, lx + 20, ly - 18, s['name'], 28, c.INK, 'bold', alpha=clamp((p - 0.95) * 20))
        for k, nt_ in enumerate(notes):
            tt = nt[k] if k < len(nt) else 99
            al = clamp((t - tt) / 0.6)
            if al <= 0: continue
            s = series[nt_.get('s', 0)]; i = nt_['i']; x, y = X(xn[i]), Y(s['values'][i])
            dy = nt_.get('dy', -64); anc = nt_.get('anchor', 'm')
            c.text(dr, x + nt_.get('dx', 0), y + dy, nt_['text'], 32, c.INK, 'bold', anchor=anc, alpha=al)
        return im
    return draw, anims

# ---- BCG bubble matrix ----
def chart_bcg(c, sp, times):
    brands = sp.get('brands', []); quads = sp.get('quads', [])
    padl, padr, padt, padb = 130, 40, 30, 90
    xmax, xmin = 10, 0.1; L10 = math.log10
    X = lambda v: padl + (L10(xmax) - L10(v)) / (L10(xmax) - L10(xmin)) * (c.w - padl - padr)
    gs = [b['g'] for b in brands] + [sp['cut']]
    lo, hi = sp.get('ymin', min(gs) - 8), sp.get('ymax', max(gs) + 8)
    ticks = nice_ticks(lo, hi, 4); lo, hi = ticks[0], ticks[-1]
    Y = lambda v: padt + (1 - (v - lo) / (hi - lo)) * (c.h - padt - padb)
    t0 = sp.get('_t0', 0.3)
    qt = sp.get('_quad_times', []); bt = sp.get('_brand_times', [])
    maxc = sp.get('maxc', 60000); rmax = sp.get('rmax', 110)
    R = lambda v: max(22, math.sqrt(v / maxc) * rmax)
    anims = [(t0, 0.7)] + [(x, 0.7) for x in qt] + [(x, 0.8) for x in bt]
    qpos = [(0, 0), (1, 0), (0, 1), (1, 1)]  # star TL, question TR, cow BL, dog BR
    def draw(t):
        im, dr = c.new(); a = clamp((t - t0) / 0.7)
        cx, cy = X(1), Y(sp['cut'])
        for k, q in enumerate(quads):
            p = clamp((t - (qt[k] if k < len(qt) else 99)) / 0.7)
            if p <= 0: continue
            qx, qy = qpos[k]
            x0, x1 = (padl, cx) if qx == 0 else (cx, c.w - padr)
            y0, y1 = (padt, cy) if qy == 0 else (cy, c.h - padb)
            col = c.col(q.get('color', k))
            c.rrect(dr, x0 + 4, y0 + 4, x1 - 4, y1 - 4, 18, mix(col, c.BG, 0.10), alpha=p)
            c.text(dr, x0 + 28, y0 + 22, q['name'], 44, c.INK, 'bold', alpha=p)
            for j, ln in enumerate(wrap(dr, q.get('text', ''), c.f(30), (x1 - x0 - 56) * SS)[:3]):
                c.text(dr, x0 + 28, y0 + 82 + j * 40, ln, 30, c.SUB, alpha=p)
        for tk in ticks:
            c.text(dr, padl - 22, Y(tk) - 16, ('+' if tk > 0 else '') + fmtv(tk, {'suf': '%'}), 28, c.SUB, anchor='r', alpha=a)
        for v in [10, 5, 2, 1, 0.5, 0.2, 0.1]:
            c.text(dr, X(v), c.h - padb + 18, ('%g' % v), 28, c.SUB, anchor='m', alpha=a)
        c.text(dr, (padl + c.w - padr) / 2, c.h - 40, 'Relative market share (high on the left)', 28, c.SUB, anchor='m', alpha=a)
        c.line(dr, [(padl, c.h - padb), (c.w - padr, c.h - padb)], c.GRID, 2, alpha=a)
        c.line(dr, [(cx, padt), (cx, c.h - padb)], c.MUT, 3, alpha=a)
        c.line(dr, [(padl, cy), (c.w - padr, cy)], c.MUT, 3, alpha=a)
        if not quads:
            c.text(dr, c.w - padr - 12, cy + 10, f"Cut-off {sp['cut']:+g}%", 26, c.SUB, anchor='r', alpha=a)
        if not quads:
            for k, nm in enumerate(['Star', 'Question mark', 'Cash cow', 'Dog']):
                qx, qy = qpos[k]
                c.text(dr, padl + 20 if qx == 0 else c.w - padr - 20, padt + 10 if qy == 0 else c.h - padb - 50, nm, 30, c.MUT, 'bold', anchor='l' if qx == 0 else 'r', alpha=a)
        order = sorted(range(len(brands)), key=lambda i: -brands[i]['c'])
        for i in order:
            b = brands[i]; p = (t - (bt[i] if i < len(bt) else 99)) / 0.8
            if p <= 0: continue
            r = R(b['c']) * max(0, back(p)); col = c.col(b.get('color', i))
            c.circle(dr, X(b['rms']), Y(b['g']), r, fill=col, outline=c.BG, width=5)
        for i in order:
            b = brands[i]; p = (t - (bt[i] if i < len(bt) else 99)) / 0.8
            if p <= 0.4: continue
            x, y, r = X(b['rms']), Y(b['g']), R(b['c'])
            right = x + r + 260 < c.w - padr
            c.text(dr, x + r + 18 if right else x - r - 18, y - 36, b['name'], 36, c.INK, 'bold', anchor='l' if right else 'r', alpha=clamp((p - 0.4) * 3))
            c.text(dr, x + r + 18 if right else x - r - 18, y + 6, b.get('note', ''), 26, c.SUB, anchor='l' if right else 'r', alpha=clamp((p - 0.4) * 3))
        return im
    return draw, anims

# ---- perceptual map ----
def chart_map(c, sp, times):
    rng = sp.get('range', 20); side = c.h; mw = min(c.w * 0.8, side * 1.7)
    ox = (c.w - mw) / 2; oy = 0
    pad = 30
    X = lambda v: ox + pad + (v + rng) / (2 * rng) * (mw - 2 * pad)
    Y = lambda v: oy + pad + (1 - (v + rng) / (2 * rng)) * (side - 2 * pad - 30)
    pts = sp.get('points', []); arrows = sp.get('arrows', [])
    pt = sp.get('_point_times', []); at = sp.get('_arrow_times', []); t0 = sp.get('_t0', 0.3)
    anims = [(t0, 0.7)] + [(x, 0.7) for x in pt] + [(x, 1.2) for x in at]
    def draw(t):
        im, dr = c.new(); a = clamp((t - t0) / 0.7)
        for v in range(-rng, rng + 1, rng // 2):
            col = c.MUT if v == 0 else c.GRID; wdt = 3 if v == 0 else 2
            c.line(dr, [(X(-rng), Y(v)), (X(rng), Y(v))], col, wdt, alpha=a)
            c.line(dr, [(X(v), Y(-rng)), (X(v), Y(rng))], col, wdt, alpha=a)
        c.text(dr, X(rng), Y(0) + 14, sp.get('xname', 'Economy') + ' →', 30, c.INK, 'bold', anchor='r', alpha=a)
        c.text(dr, X(0) + 16, Y(rng) + 4, '↑ ' + sp.get('yname', 'Performance'), 30, c.INK, 'bold', alpha=a)
        c.text(dr, X(-rng), Y(-rng) + 14, f'−{rng}', 24, c.SUB, alpha=a); c.text(dr, X(rng), Y(-rng) + 14, f'+{rng}', 24, c.SUB, anchor='r', alpha=a)
        for k, ar in enumerate(arrows):
            p = ease((t - (at[k] if k < len(at) else 99)) / 1.2)
            if p <= 0: continue
            (fx, fy), (tx, ty) = ar['from'], ar['to']
            x0, y0, x1, y1 = X(fx), Y(fy), X(tx), Y(ty); d = math.dist((x0, y0), (x1, y1))
            ux, uy = (x1 - x0) / d, (y1 - y0) / d
            sx, sy = x0 + ux * ar.get('start', 22), y0 + uy * ar.get('start', 22); ex, ey = x1 - ux * ar.get('end', 26), y1 - uy * ar.get('end', 26)
            cxp, cyp = sx + (ex - sx) * p, sy + (ey - sy) * p
            col = c.col(ar.get('color'))
            c.line(dr, [(sx, sy), (cxp, cyp)], col, 6)
            if p > 0.2:
                hx, hy = cxp, cyp; s = 22
                dr.polygon([(hx * SS, hy * SS), ((hx - ux * s - uy * s * 0.6) * SS, (hy - uy * s + ux * s * 0.6) * SS),
                            ((hx - ux * s + uy * s * 0.6) * SS, (hy - uy * s - ux * s * 0.6) * SS)], fill=col)
            if ar.get('label') and p > 0.6:
                c.text(dr, (x0 + x1) / 2 + 20, (y0 + y1) / 2 - 10, ar['label'], 28, c.SUB, alpha=clamp((p - 0.6) * 3))
        for k, q in enumerate(pts):
            p = (t - (pt[k] if k < len(pt) else 99)) / 0.7
            if p <= 0: continue
            x, y = X(q['x']), Y(q['y']); col = c.col(q.get('color'), c.ACC); kind = q.get('kind', 'brand')
            s = max(0, back(p))
            if kind == 'ideal':
                c.circle(dr, x, y, 52 * s, fill=mix(col, c.BG, 0.14), outline=col, width=3)
            elif kind == 'ghost':
                c.circle(dr, x, y, 14 * s, fill=c.BG, outline=c.SUB, width=4)
            else:
                c.circle(dr, x, y, 14 * s, fill=col, outline=c.BG, width=4)
            al = clamp((p - 0.3) * 2.5); anc = q.get('anchor', 'l')
            off = 64 if kind == 'ideal' else 26
            lx = x + off if anc == 'l' else x - off if anc == 'r' else x
            c.text(dr, lx, y - 18 + q.get('dy', 0), q['name'], 30, c.INK if kind != 'ghost' else c.SUB, 'bold' if kind != 'ghost' else 'reg', anchor=anc, alpha=al)
        return im
    return draw, anims

# ---- waterfall ----
def chart_waterfall(c, sp, times):
    steps = sp['steps']; n = len(steps)
    padl, padb, padt = 20, 120, 70
    run, tops = 0, []
    for s in steps:
        if s.get('kind') in ('start', 'total'):
            if s.get('kind') == 'start': run = s['value']
            tops.append((0, run))
        else:
            a_ = run; run += s['value']; tops.append((min(a_, run), max(a_, run)))
    mx = max(t_[1] for t_ in tops)
    colw = (c.w - padl) / n; bw = min(170, colw * 0.6)
    Y = lambda v: padt + (1 - v / mx) * (c.h - padt - padb)
    anims = [(times[i], 0.8) for i in range(n)]
    def draw(t):
        im, dr = c.new()
        c.line(dr, [(padl, Y(0)), (c.w, Y(0))], c.GRID, 2, alpha=clamp(t / 0.5))
        for i, s in enumerate(steps):
            p = (t - times[i]) / 0.8
            if p <= 0: continue
            x = padl + i * colw + (colw - bw) / 2; lo_, hi_ = tops[i]; e = ease(p)
            kind = s.get('kind', 'delta')
            col = c.col(s.get('color'), c.ACC if s.get('hl') else (c.INK if kind in ('start', 'total') else c.DOWN))
            if kind in ('start', 'total'): y0, y1 = Y(hi_ * e), Y(0)
            else: y0, y1 = Y(hi_), Y(hi_) + (Y(lo_) - Y(hi_)) * e
            c.rrect(dr, x, y0, x + bw, y1, 10, col, alpha=0.9 if kind == 'delta' else 1)
            al = clamp((p - 0.4) * 3)
            c.text(dr, x + bw / 2, y0 - 52, s.get('text') or fmtv(s['value'], sp), 36, c.INK, 'bold', anchor='m', alpha=al)
            for k, ln in enumerate(wrap(dr, s['label'], c.f(26), colw * 0.95 * SS)[:2]):
                c.text(dr, x + bw / 2, Y(0) + 20 + k * 34, ln, 26, c.SUB, anchor='m', alpha=clamp(p * 3))
            if i < n - 1 and kind != 'total' and p > 0.9:
                nxt = hi_ if kind == 'start' else (lo_ if s['value'] < 0 else hi_)
                c.line(dr, [(x + bw, Y(nxt)), (x + colw, Y(nxt))], c.MUT, 2)
        return im
    return draw, anims

CHARTS = {'bars': chart_bars, 'seg': chart_seg, 'line': chart_line, 'bcg': chart_bcg, 'map': chart_map, 'waterfall': chart_waterfall}

def render_chart_frames(sc, T, box, tmp, sents, end, s2, dur):
    sp = dict(sc['chart']); kind = sp['kind']
    c = Ctx(T, box)
    t_first = (sents[1][0] if len(sents) > 1 else 0.6)
    if kind in ('bars', 'seg', 'waterfall'):
        lst = sp.get('items') or sp.get('steps'); times = cue_times(lst, sents, end, s2)
    elif kind == 'line':
        sp['_note_times'] = cue_times([dict(n) for n in sp.get('notes', [])], sents, end, s2) if sp.get('notes') else []
        times = [0.9] + [sents[min(int(s.get('at', 1)), len(sents) - 1)][0] + 0.15 if sents else 0.9 for s in sp['series']]
    elif kind == 'bcg':
        sp['_t0'] = 0.4
        sp['_quad_times'] = cue_times(sp.get('quads', []), sents, end, s2) if sp.get('quads') else []
        sp['_brand_times'] = cue_times(sp.get('brands', []), sents, end, s2) if sp.get('brands') else []
        times = []
    elif kind == 'map':
        sp['_t0'] = 0.4
        sp['_point_times'] = cue_times(sp.get('points', []), sents, end, s2)
        sp['_arrow_times'] = cue_times(sp.get('arrows', []), sents, end, s2)
        times = []
    draw, anims = CHARTS[kind](c, sp, times)
    t_end = min(dur, max([s + d for s, d in anims] + [1.0]) + 0.1)
    nfr = max(1, int(math.ceil(t_end * FPS)))
    fdir = os.path.join(tmp, 'chart'); shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir)
    prev_sig, prev_path = None, None
    for f in range(nfr):
        t = f / FPS
        sig = tuple(round(clamp((t - s) / d), 3) for s, d in anims)
        path = os.path.join(fdir, f'{f:05d}.png')
        if sig == prev_sig and prev_path:
            os.link(prev_path, path)
        else:
            im = draw(t).resize((c.w, c.h), Image.LANCZOS); im.save(path, compress_level=1)
            prev_sig, prev_path = sig, path
    return os.path.join(fdir, '%05d.png'), box[0], box[1]

# ======================================================================
def render_scene(sc, idx, vid, outdir, T, st):
    tmp = os.path.join(outdir, '_tmp', f'{vid["id"]}_{idx}'); os.makedirs(tmp, exist_ok=True)
    mp3 = os.path.join(tmp, 'voice.mp3')
    sents = tts_cached(sc['narration'], mp3) if sc.get('narration') else []
    end = sents[-1][1] if sents else sc.get('duration', 3)
    dur = round(end + sc.get('pad', 1.0), 2)
    s2 = sents[1][0] if len(sents) > 1 else min(1.2, end / 3)
    INK, MUT, SUB, ACC, BG = (hexrgb(T[k]) for k in ('ink', 'muted', 'sub', 'accent', 'bg'))
    CARD = hexrgb(T['card'])
    S = Scene(tmp); kind = sc.get('type', 'bullets'); L = 120
    bg = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(bg); ef = font(28, 'med')
    eyebrow = sc.get('eyebrow') or vid.get('eyebrow') or ''
    d.text((L, 88), eyebrow, font=ef, fill=MUT)
    if vid.get('counter'): c_ = vid['counter']; d.text((W - L - d.textlength(c_, font=ef), 88), c_, font=ef, fill=MUT)
    if SPEC.get('footer'): d.text((L, 1016), SPEC['footer'], font=font(22), fill=MUT)
    bgp = os.path.join(tmp, 'bg.png'); bg.save(bgp)
    chart = None

    if kind == 'title':
        im = layer(); dr = ImageDraw.Draw(im); tf = font(112, 'bold')
        lines = wrap(dr, sc['title'], tf, 1600); y = 470 - len(lines) * 62
        for l in lines: dtext(dr, (L, y), l, tf, INK); y += 124
        dr.rounded_rectangle([L, y + 24, L + 140, y + 36], 6, fill=ACC); S.add(im, 0.2, 'up', 'title')
        if sc.get('subtitle'):
            im = layer(); dr = ImageDraw.Draw(im); sf = font(46, 'light'); yy = y + 84
            for l in wrap(dr, sc['subtitle'], sf, 1500): dtext(dr, (L, yy), l, sf, SUB); yy += 62
            S.add(im, max(0.8, s2), 'up', 'sub')
    elif kind == 'statement':
        im = layer(); dr = ImageDraw.Draw(im); tf = font(80, 'bold')
        lines = wrap(dr, sc['title'], tf, 1500); y = H / 2 - len(lines) * 48 - 30
        for l in lines: dtext(dr, (W / 2, y), l, tf, INK, 'm'); y += 96
        S.add(im, 0.25, 'zoom', 'title')
        if sc.get('subtitle'):
            im = layer(); dr = ImageDraw.Draw(im); sf = font(42, 'light')
            for l in wrap(dr, sc['subtitle'], sf, 1400): dtext(dr, (W / 2, y + 34), l, sf, ACC, 'm'); y += 56
            S.add(im, max(0.9, s2), 'up', 'sub')
    else:
        im = layer(); dr = ImageDraw.Draw(im); tsz = sc.get('tsize', 76 if kind == 'bullets' else 64)
        while True:
            tf = font(tsz, 'bold'); lines = wrap(dr, sc.get('title', ''), tf, 1680)
            if len(lines) <= 2 or tsz <= 48: break
            tsz -= 6
        y = 160
        for l in lines: dtext(dr, (L, y), l, tf, INK); y += int(tsz * 1.12)
        dr.rounded_rectangle([L, y + 18, L + 110, y + 27], 4, fill=ACC); S.add(im, 0.2, 'up', 'title'); y += 56
        if sc.get('subtitle'):
            im = layer(); dr = ImageDraw.Draw(im); sf = font(38 if kind == 'bullets' else 34, 'light')
            for l in wrap(dr, sc['subtitle'], sf, 1640): dtext(dr, (L, y), l, sf, SUB); y += int(sf.size * 1.35)
            S.add(im, max(0.6, s2 - 0.2), 'up', 'sub'); y += 16
        bottom = 990
        if kind == 'bullets':
            bl = sc.get('bullets', []); y += 36
            step = min(100, (bottom - 40 - y) // max(1, len(bl))); bf = font(min(52, int(step * 0.56)))
            times = cue_times([{} for _ in bl], sents, end, s2)
            for i, t_ in enumerate(bl):
                im = layer(); dr = ImageDraw.Draw(im); cy = y + i * step; r = 9
                dr.ellipse([L + 6, cy + bf.size * .55 - r, L + 6 + 2 * r, cy + bf.size * .55 + r], fill=ACC)
                dtext(dr, (L + 50, cy), t_, bf, INK)
                S.add(im, times[i], 'left', f'b{i}')
        elif kind == 'image':
            src = Image.open(sc['image']).convert('RGBA'); maxw, maxh = W - 2 * L, bottom - 40 - y
            k = min(maxw / src.width, maxh / src.height); iw, ih = int(src.width * k), int(src.height * k)
            im = layer(); shot = src.resize((iw, ih), Image.LANCZOS)
            m = Image.new('L', (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, iw - 1, ih - 1], 20, fill=255)
            sh = Image.new('RGBA', (iw + 4, ih + 4), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([0, 0, iw + 3, ih + 3], 22, fill=hexrgb(T['card2']) + (255,))
            ix = (W - iw) // 2; im.alpha_composite(sh, (ix - 2, y - 2)); im.paste(shot, (ix, y), m); S.add(im, 0.5, 'up', 'img')
            hls = sc.get('highlights', []); ht = cue_times([{} for _ in hls], sents, end, s2)
            for j, hl in enumerate(hls):
                hx, hy, hw, hh = [v * k for v in hl[:4]]; im = layer(); dr = ImageDraw.Draw(im)
                dr.rounded_rectangle([ix + hx - 8, y + hy - 8, ix + hx + hw + 8, y + hy + hh + 8], 14, outline=ACC, width=6)
                S.add(im, ht[j], 'zoom', f'h{j}')
        elif kind == 'cards':
            items = sc['items']; n = len(items); gap = 28; y += 24
            cw = (W - 2 * L - gap * (n - 1)) / n; ch = min(sc.get('cardh', 520), bottom - 30 - y)
            big = sc.get('big', False)
            tsz2 = 56 if n <= 2 else 46 if n == 3 else 38 if n == 4 else 32
            bsz = 34 if n <= 3 else 30 if n == 4 else 27
            times = cue_times(items, sents, end, s2)
            for i, it in enumerate(items):
                im = layer(); dr = ImageDraw.Draw(im); x = L + i * (cw + gap)
                hl = it.get('hl')
                fill = hexrgb(it['fill']) if it.get('fill') else (mix(ACC, BG, 0.10) if hl else CARD)
                dr.rounded_rectangle([x, y, x + cw, y + ch], 32, fill=fill)
                yy = y + 40
                if it.get('tag'):
                    tf2 = font(26, 'med'); tw = dr.textlength(it['tag'], font=tf2)
                    tc = hexrgb(it['tagcolor']) if it.get('tagcolor') else ACC
                    dr.rounded_rectangle([x + 36, yy, x + 36 + tw + 32, yy + 46], 23, fill=mix(tc, BG, 0.14))
                    dtext(dr, (x + 52, yy + 8), it['tag'], tf2, tc); yy += 74
                if it.get('num'):
                    nf = font(96 if n <= 3 else 76, 'bold'); dtext(dr, (x + 36, yy - 6), it['num'], nf, ACC if hl or big else INK); yy += nf.size + 18
                tf_ = font(tsz2, 'bold')
                for ln in wrap(dr, it['title'], tf_, cw - 72): dtext(dr, (x + 36, yy), ln, tf_, INK); yy += int(tsz2 * 1.15)
                yy += 14; bf_ = font(bsz)
                for ln in wrap(dr, it.get('text', ''), bf_, cw - 72):
                    if yy > y + ch - bsz - 30: break
                    dtext(dr, (x + 36, yy), ln, bf_, SUB); yy += int(bsz * 1.38)
                S.add(im, times[i], 'up', f'c{i}')
        elif kind == 'grid':
            cells = sc['cells']; cols_h = sc.get('cols'); rows_h = sc.get('rows'); y += 12
            hx = 300 if rows_h else 0; hy = 64 if cols_h else 0; gap = 20
            gx0, gy0 = L + hx, y + hy; gw = (W - L - gx0 - gap) / 2; gh = (bottom - 30 - gy0 - gap) / 2
            im = layer(); dr = ImageDraw.Draw(im); hf = font(32, 'med')
            if cols_h:
                for j, t_ in enumerate(cols_h): dtext(dr, (gx0 + j * (gw + gap) + gw / 2, y + 6), t_, hf, SUB, 'm')
            if rows_h:
                for j, t_ in enumerate(rows_h):
                    lines = wrap(dr, t_, hf, hx - 40); yy = gy0 + j * (gh + gap) + gh / 2 - len(lines) * 22
                    for ln in lines: dtext(dr, (L, yy), ln, hf, SUB); yy += 44
            S.add(im, 0.5, 'up', 'heads')
            times = cue_times(cells, sents, end, s2)
            for i, cell in enumerate(cells):
                im = layer(); dr = ImageDraw.Draw(im); r_, c2 = divmod(i, 2)
                x0 = gx0 + c2 * (gw + gap); y0 = gy0 + r_ * (gh + gap)
                hl = cell.get('hl'); col = hexrgb(cell['color']) if cell.get('color') else ACC
                dr.rounded_rectangle([x0, y0, x0 + gw, y0 + gh], 30, fill=mix(col, BG, 0.11) if (hl or cell.get('color')) else CARD)
                tf_ = font(48, 'bold'); yy = y0 + 32
                for ln in wrap(dr, cell['title'], tf_, gw - 70): dtext(dr, (x0 + 36, yy), ln, tf_, INK); yy += 56
                bf_ = font(32); yy += 8
                for ln in wrap(dr, cell.get('text', ''), bf_, gw - 70):
                    if yy > y0 + gh - 40: break
                    dtext(dr, (x0 + 36, yy), ln, bf_, SUB); yy += 44
                S.add(im, times[i], 'zoom', f'g{i}')
        elif kind == 'steps':
            items = sc['items']; n = len(items); cur = sc.get('current'); times = cue_times(items, sents, end, s2)
            if sc.get('flow'):
                gap = 70; y += 60; cw = (W - 2 * L - gap * (n - 1)) / n; ch = sc.get('chiph', 260)
                for i, it in enumerate(items):
                    it = it if isinstance(it, dict) else {'title': it}
                    im = layer(); dr = ImageDraw.Draw(im); x = L + i * (cw + gap)
                    hl = it.get('hl') or cur == i
                    dr.rounded_rectangle([x, y, x + cw, y + ch], 30, fill=mix(ACC, BG, 0.12) if hl else CARD)
                    tf_ = font(40 if n <= 4 else 34, 'bold'); lines = wrap(dr, it['title'], tf_, cw - 50)
                    sub = wrap(dr, it.get('text', ''), font(28), cw - 50)
                    tot = len(lines) * (tf_.size + 8) + (len(sub) * 38 + 12 if sub else 0); yy = y + (ch - tot) / 2
                    for ln in lines: dtext(dr, (x + cw / 2, yy), ln, tf_, INK, 'm'); yy += tf_.size + 8
                    yy += 12
                    for ln in sub: dtext(dr, (x + cw / 2, yy), ln, font(28), SUB, 'm'); yy += 38
                    if i < n - 1:
                        ax = x + cw + 14; ay = y + ch / 2
                        dr.line([ax, ay, ax + gap - 34, ay], fill=MUT, width=5)
                        dr.polygon([(ax + gap - 24, ay), (ax + gap - 40, ay - 12), (ax + gap - 40, ay + 12)], fill=MUT)
                    S.add(im, times[i], 'left', f's{i}')
                if sc.get('note'):
                    im = layer(); dr = ImageDraw.Draw(im); nf = font(36, 'light'); yy = y + ch + 70
                    for ln in wrap(dr, sc['note'], nf, 1680): dtext(dr, (L, yy), ln, nf, SUB); yy += 50
                    S.add(im, sc.get('_note_t', times[-1] + 0.8), 'up', 'note')
            else:
                y += 24; step = min(sc.get('rowh', 104), (bottom - 30 - y) / n)
                for i, it in enumerate(items):
                    it = it if isinstance(it, dict) else {'title': it}
                    im = layer(); dr = ImageDraw.Draw(im); cy = y + i * step; r = min(34, step * 0.36)
                    hl = cur == i or it.get('hl'); dim = cur is not None and not hl
                    dr.ellipse([L, cy, L + 2 * r, cy + 2 * r], fill=ACC if hl else CARD)
                    nf = font(int(r * 0.95), 'bold'); dtext(dr, (L + r, cy + r - nf.size * 0.58), str(i + 1), nf, BG if hl else INK, 'm')
                    tf_ = font(min(44, int(step * 0.42)), 'bold' if hl else 'reg')
                    dtext(dr, (L + 2 * r + 34, cy + r - tf_.size * 0.62), it['title'], tf_, SUB if dim else INK)
                    if it.get('tag'):
                        tw = tlen(dr, it['title'], tf_); gf = font(26, 'med'); gx = L + 2 * r + 34 + tw + 24; gw_ = dr.textlength(it['tag'], font=gf)
                        dr.rounded_rectangle([gx, cy + r - 22, gx + gw_ + 28, cy + r + 22], 22, fill=hexrgb(T['card2']))
                        dtext(dr, (gx + 14, cy + r - 15), it['tag'], gf, SUB)
                    S.add(im, times[i], 'left', f's{i}')
        elif kind == 'formula':
            im = layer(); dr = ImageDraw.Draw(im); ff = font(sc.get('fsize', 84), 'bold'); yy = y + 90
            for ln in wrap(dr, sc['formula'], ff, 1680): dtext(dr, (W / 2, yy), ln, ff, INK, 'm'); yy += int(ff.size * 1.2)
            # soft card behind the formula
            card = layer(); cd = ImageDraw.Draw(card); cd.rounded_rectangle([L, y + 40, W - L, yy + 40], 36, fill=CARD + (255,))
            card.alpha_composite(im); S.add(card, s2 * 0.6 if sents else 0.6, 'zoom', 'formula')
            notes = sc.get('notes', []); times = cue_times(notes, sents, end, s2); yy += 110
            for i, nt in enumerate(notes):
                txt = nt if isinstance(nt, str) else nt['text']
                im = layer(); dr = ImageDraw.Draw(im); nf = font(40)
                dr.ellipse([L + 6, yy + 13, L + 24, yy + 31], fill=ACC); dtext(dr, (L + 50, yy), txt, nf, INK)
                S.add(im, times[i], 'left', f'n{i}'); yy += 70
        elif kind == 'chart':
            box = (L, int(y + 10), W - L, bottom)
            chart = render_chart_frames(sc, T, box, tmp, sents, end, s2, dur)

    slide, fd = STYLES.get(st, STYLES['minimal'])
    ins = ['-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', bgp]
    for p, *_ in S.layers: ins += ['-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', p]
    if chart: ins += ['-framerate', str(FPS), '-i', chart[0]]
    has_a = bool(sents)
    ins += (['-i', mp3] if has_a else ['-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=44100:cl=mono'])
    fc, cur = [], '[0:v]'
    for i, (p, x0, y0, t0, kd) in enumerate(S.layers, 1):
        ease_ = f"pow(max(0\\,1-(t-{t0:.2f})/{fd})\\,2)"
        fc.append(f'[{i}:v]format=rgba,fade=in:st={t0:.2f}:d={fd}:alpha=1[l{i}]')
        if kd == 'left': xy = f"x='{x0}-{slide * 1.4:.0f}*{ease_}':y={y0}"
        elif kd == 'zoom': xy = f"x={x0}:y='{y0}+{slide * 0.5:.0f}*{ease_}'"
        else: xy = f"x={x0}:y='{y0}+{slide}*{ease_}'"
        fc.append(f"{cur}[l{i}]overlay={xy}:eval=frame[v{i}]"); cur = f'[v{i}]'
    nxt = len(S.layers) + 1
    if chart:
        fc.append(f"{cur}[{nxt}:v]overlay=x={chart[1]}:y={chart[2]}:eof_action=repeat[ch]"); cur = '[ch]'; nxt += 1
    ai = nxt; bgx = T['bg'].lstrip('#')
    if vid.get('progress', True):
        fc.append(f"color=c=0x{T['accent'].lstrip('#')}:s={W}x8:r={FPS}:d={dur}[bar]")
        fc.append(f"{cur}[bar]overlay=x='-w+w*t/{dur}':y={H-8}:eval=frame[pb]"); cur = '[pb]'
    fc.append(f"{cur}fade=in:st=0:d=0.25:color=0x{bgx},fade=out:st={dur-0.3:.2f}:d=0.3:color=0x{bgx},format=yuv420p[vo]")
    fc.append(f"[{ai}:a]apad,atrim=0:{dur},afade=out:st={dur-0.25:.2f}:d=0.25,aresample=44100,aformat=channel_layouts=mono[ao]")
    out = os.path.join(tmp, 'clip.mp4')
    r = subprocess.run([FF, '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ao]',
                        '-t', str(dur), '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24',
                        '-c:a', 'aac', '-b:a', '96k', '-ac', '1', out], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    return out, dur

def build(vid, outdir, T, st):
    clips = []
    for i, sc in enumerate(vid['scenes']):
        clips.append(render_scene(sc, i, vid, outdir, T, st))
        print(f'  {vid["id"]} scene {i + 1}/{len(vid["scenes"])} {sc.get("type")} {clips[-1][1]}s', flush=True)
    lst = os.path.join(outdir, '_tmp', f'{vid["id"]}.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(c)}'\n" for c, _ in clips))
    out = os.path.join(outdir, f'{vid["id"]}.mp4')
    # re-encode once at the end: clean timestamps, keyframe every 2 s (smooth seeking), web-friendly MP4
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-g', '50', '-keyint_min', '25', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '96k', '-ar', '44100', '-ac', '1', '-avoid_negative_ts', 'make_zero',
                    '-movflags', '+faststart', out], check=True)
    return out, round(sum(d for _, d in clips), 1)

if __name__ == '__main__':
    spec_path, outdir = sys.argv[1], os.path.abspath(sys.argv[2]); args = sys.argv[3:]
    only = args[args.index('--only') + 1:] if '--only' in args else None
    SPEC = json.load(open(spec_path)); os.chdir(os.path.dirname(os.path.abspath(spec_path))); CACHE_DIR = os.getcwd()
    VOICE = SPEC.get('voice', 'en-US-AndrewNeural'); RATE = SPEC.get('rate', '+0%')
    T = dict(THEMES['light']); T.update(SPEC.get('colors', {}))
    st = SPEC.get('animation', 'smooth'); os.makedirs(outdir, exist_ok=True)
    vids = SPEC['videos']; total = len(vids); made = []
    for i, vid in enumerate(vids):
        vid.setdefault('id', f'{i+1:02d}')
        if SPEC.get('counter', total > 1): vid.setdefault('counter', f'{i+1:02d} / {total:02d}')
        if only and vid['id'] not in only: continue
        out, d = build(vid, outdir, T, st)
        made.append({'id': vid['id'], 'title': vid.get('title', vid['id']), 'file': os.path.basename(out), 'dur': d})
        print(f'done {vid["id"]}  {d}s', flush=True)
    json.dump(made, open(os.path.join(outdir, f'manifest_{"_".join(only) if only else "all"}.json'), 'w'), indent=1)
    shutil.rmtree(os.path.join(outdir, '_tmp'), ignore_errors=True)
    print('total', round(sum(m['dur'] for m in made) / 60, 2), 'min')

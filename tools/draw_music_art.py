"""Paints the calm music page's pictures (hero, mood cards, one thumbnail per track).
Self-hosted WebP files, no stock photos: soft painted landscapes in the site's navy and gold.
Run: python3 tools/draw_music_art.py  (writes assets/calm/art/*.webp). Deterministic (fixed seeds).
People in these pictures have visible hair and no head cover (his rule, Nov 28)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'calm', 'art')
SS = 2  # supersample

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)

def vgrad(w, h, stops):
    """stops: list of (pos 0..1, '#hex')"""
    y = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3))
    ps = [s[0] for s in stops]; cs = [hexc(s[1]) for s in stops]
    for c in range(3):
        out[:, :, c] = np.interp(y, ps, [col[c] for col in cs])
    return out

def blend(img, color, mask, alpha=1.0):
    m = (mask[..., None] if mask.ndim == 2 else mask) * alpha
    return img * (1 - m) + hexc(color) * m if isinstance(color, str) else img * (1 - m) + color * m

def shape_mask(w, h, draw_fn, blur=0):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); draw_fn(d)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im, float) / 255

def radial(w, h, cx, cy, r, power=2.0):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    return np.clip(1 - d, 0, 1) ** power

def ridge(w, rng, base, amp, rough, n=4):
    """mountain skyline: a few sharp-peaked octaves (1-|sin|), smooth enough to read as distance"""
    xs = np.arange(w); y = np.zeros(w)
    for k in range(n):
        f = rough * (1.9 ** k) / w; ph = rng.uniform(0, 6.28)
        y += (1 - np.abs(np.sin(xs * f * 3.14 + ph))) * amp / (2.1 ** k)
    y = y - y.mean()
    return base - y

def ridge_mask(w, h, y):
    yy = np.arange(h)[:, None]
    return (yy >= y[None, :]).astype(float)

def soften(mask, r):
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float) / 255

def noise(w, h, rng, scale=1.0):
    return rng.normal(0, scale, (h, w, 1))

PAL = {
    'dusk':   ['#0b1f3a', '#28406a', '#c9845a', '#f1c27d'],
    'gold':   ['#081a33', '#2c3e63', '#d6ae68', '#ffe3a6'],
    'rose':   ['#14213d', '#4b3b63', '#d98c7a', '#f6c9a0'],
    'blue':   ['#06142a', '#173a63', '#5f8fb8', '#cfe3f0'],
    'teal':   ['#071b2a', '#1e4b57', '#6aa3a0', '#d7ece4'],
    'night':  ['#040b19', '#0d2342', '#2e4f7d', '#9fb7d6'],
    'dawn':   ['#102a4a', '#4a5e8a', '#e8a87c', '#fde2b8'],
    'green':  ['#08201c', '#25523f', '#9cc18a', '#eef3d2'],
}

def sky(w, h, pal, horizon=0.6):
    a, b, c, d = pal
    return vgrad(w, h, [(0, a), (horizon * 0.55, b), (horizon * 0.92, c), (horizon, d), (1, d)])

def add_sun(img, cx, cy, r, color='#ffe7b0', glow=4.0, strength=1.0):
    h, w = img.shape[:2]
    img = blend(img, color, radial(w, h, cx, cy, r * glow, 2.2) * 0.55 * strength)
    img = blend(img, color, radial(w, h, cx, cy, r * 1.6, 1.4) * 0.6 * strength)
    disc = shape_mask(w, h, lambda d: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255), blur=r * 0.08)
    return blend(img, '#fff4da', disc * strength)

def mountains(img, rng, pal, layers=3, top=0.38, bottom=0.62, haze='#cfd8e6'):
    """layered ranges; each farther layer is lighter (air), each has valley fog at its foot"""
    h, w = img.shape[:2]; yy = np.arange(h)[:, None]
    far, near = hexc(pal[1]) * 0.55 + hexc(haze) * 0.45, hexc(pal[0]) * 0.9 + hexc(pal[1]) * 0.1
    for i in range(layers):
        t = i / max(1, layers - 1)
        base = h * (top + (bottom - top) * t)
        y = ridge(w, rng, base, h * (0.16 - 0.07 * t), rng.uniform(1.0, 2.2))
        m = soften(ridge_mask(w, h, y), 0.8)
        col = far * (1 - t) + near * t
        depth = np.clip((yy - y[None, :]) / (h * 0.12), 0, 1)  # 0 at the ridge, 1 lower down
        fog = depth ** 1.5 * (0.55 - 0.25 * t)
        layer = col * (1 - fog[..., None]) + hexc(haze) * fog[..., None]
        img = img * (1 - m[..., None]) + layer * m[..., None]
    return img

def water(img, rng, horizon, pal, ripple=1.0, glitter_x=None):
    h, w = img.shape[:2]; hy = int(h * horizon)
    above = img[max(0, 2 * hy - h):hy][::-1]
    refl = np.zeros((h - hy, w, 3)); n = min(len(above), h - hy)
    refl[:n] = above[:n]; refl[n:] = above[-1] if n else 0
    rows = np.arange(h - hy)
    for r in rows:  # ripple: horizontal shifts growing toward the viewer
        s = int(ripple * (1 + r * 0.06) * math.sin(r * 0.9 + rng.uniform(0, 0.4)))
        refl[r] = np.roll(refl[r], s, axis=0)
    dark = np.linspace(0.75, 0.45, h - hy)[:, None, None]
    refl = refl * dark + hexc(pal[0]) * (1 - dark) * 0.6
    img = img.copy(); img[hy:] = refl
    if glitter_x is not None:
        g = np.zeros((h, w))
        for _ in range(int(w * 0.9)):
            y = rng.uniform(hy + 2, h); spread = (y - hy) * 0.35 + 6
            x = glitter_x + rng.normal(0, spread)
            if 0 <= x < w: g[int(y), int(x)] = rng.uniform(0.4, 1)
        g = soften(np.clip(g, 0, 1), 0.8) * 3
        img = blend(img, '#ffe9bf', np.clip(g, 0, 1) * 0.8)
    line = soften(np.abs(np.arange(h)[:, None] - hy) < 1.5, 1.5) * np.ones((1, w))
    return blend(img, pal[3], line * 0.35)

def mist_band(img, y, thick, color='#e8eef5', alpha=0.5, rng=None):
    h, w = img.shape[:2]
    yy = np.arange(h)[:, None]
    m = np.exp(-((yy - y) / thick) ** 2) * np.ones((1, w))
    if rng is not None:
        wav = 0.75 + 0.25 * np.sin(np.arange(w) / w * 6.28 * rng.uniform(1, 3) + rng.uniform(0, 6))
        m = m * wav[None, :]
    return blend(img, color, m * alpha)

def pines(img, rng, base, height, color, count, size_var=0.4, blur=0):
    h, w = img.shape[:2]
    def dr(d):
        for _ in range(count):
            x = rng.uniform(-0.05, 1.05) * w; th = height * rng.uniform(1 - size_var, 1 + size_var)
            y0 = base + rng.uniform(-0.02, 0.02) * h; tw = th * 0.32
            for k in range(5):
                f = k / 5; ty = y0 - th * (0.2 + 0.8 * f)
                d.polygon([(x, ty - th * 0.28), (x - tw * (1 - f * 0.7), ty + th * 0.08), (x + tw * (1 - f * 0.7), ty + th * 0.08)], fill=255)
            d.rectangle([x - tw * 0.06, y0 - th * 0.2, x + tw * 0.06, h], fill=255)
        d.rectangle([0, base, w, h], fill=255)
    m = shape_mask(w, h, dr, blur=blur)
    return blend(img, color, m)

def stars(img, rng, n, ymax=0.7):
    h, w = img.shape[:2]; m = np.zeros((h, w))
    for _ in range(n):
        x, y = int(rng.uniform(0, w)), int(rng.uniform(0, h * ymax) ** 1.0)
        m[y, x] = rng.uniform(0.3, 1)
    m = np.clip(soften(m, 0.7) * 4, 0, 1)
    return blend(img, '#fdf6e3', m)

def clouds(img, rng, n, y0, y1, color='#ffffff', alpha=0.35, scale=1.0):
    h, w = img.shape[:2]
    def dr(d):
        for _ in range(n):
            cx, cy = rng.uniform(0, w), rng.uniform(y0, y1) * h
            for _ in range(6):
                rx = rng.uniform(0.06, 0.16) * w * scale; ry = rx * rng.uniform(0.25, 0.45)
                ox, oy = rng.normal(0, rx * 0.6), rng.normal(0, ry * 0.4)
                d.ellipse([cx + ox - rx, cy + oy - ry, cx + ox + rx, cy + oy + ry], fill=255)
    m = shape_mask(w, h, dr, blur=w * 0.02)
    return blend(img, color, m * alpha)

def bokeh(img, rng, n, colors, rmin, rmax, alpha=0.35):
    h, w = img.shape[:2]
    for _ in range(n):
        r = rng.uniform(rmin, rmax) * w; cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        m = shape_mask(w, h, lambda d: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255), blur=r * 0.25)
        img = blend(img, colors[rng.integers(len(colors))], m * alpha * rng.uniform(0.4, 1))
    return img

def vignette(img, k=0.55):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    return img * (1 - k * d[..., None] ** 2)

def grade(img, rng):
    img = img + noise(img.shape[1], img.shape[0], rng, 2.2)
    return np.clip(img, 0, 255)

# ---------- scenes ----------
def sc_lake(w, h, rng, pal, mist=0.0, sun=True, moon=False):
    hz = rng.uniform(0.52, 0.6)
    img = sky(w, h, pal, hz)
    img = clouds(img, rng, 3, 0.08, 0.35, pal[3], 0.18)
    sx = rng.uniform(0.3, 0.7) * w
    if sun: img = add_sun(img, sx, h * (hz - 0.06), w * 0.045)
    if moon: img = add_sun(img, sx, h * 0.2, w * 0.03, '#e6ecf5', 3, 0.8)
    img = mountains(img, rng, pal, 2, hz - 0.14, hz - 0.03, pal[3])
    img = water(img, rng, hz, pal, 1.2, sx if sun else None)
    if mist: img = mist_band(img, h * hz, h * 0.07, '#eef2f7', mist, rng)
    return img

def sc_mist(w, h, rng, pal):
    img = sc_lake(w, h, rng, pal, mist=0.65, sun=rng.random() < 0.5)
    img = mist_band(img, h * 0.35, h * 0.12, '#e9eef4', 0.25, rng)
    img = pines(img, rng, h * 0.6, h * 0.22, pal[0], 5, 0.5) if rng.random() < 0.5 else img
    return img

def sc_forest(w, h, rng, pal):
    img = sky(w, h, pal, 0.75)
    img = add_sun(img, rng.uniform(0.35, 0.65) * w, h * 0.35, w * 0.05, strength=0.8)
    for i, (b, hh, a) in enumerate([(0.55, 0.25, 0.35), (0.68, 0.32, 0.6), (0.82, 0.42, 1.0)]):
        col = hexc(pal[0]) * a + hexc(pal[2]) * (1 - a) * 0.5
        img = pines(img, rng, h * b, h * hh, col, 9 - 2 * i, 0.35, blur=2 - i * 0.8 if i < 2 else 0)
        img = mist_band(img, h * (b - 0.02), h * 0.05, pal[3], 0.25 * (1 - a) + 0.05, rng)
    # light rays
    rays = shape_mask(w, h, lambda d: [d.polygon([(w * 0.5, h * 0.3), (w * (0.1 + 0.2 * k), h), (w * (0.18 + 0.2 * k), h)], fill=255) for k in range(4)], blur=w * 0.03)
    return blend(img, pal[3], rays * 0.12)

def sc_peaks(w, h, rng, pal):
    hz = 0.62
    img = sky(w, h, pal, hz)
    img = clouds(img, rng, 4, 0.1, 0.4, pal[3], 0.2)
    img = add_sun(img, rng.uniform(0.35, 0.65) * w, h * 0.5, w * 0.06)
    img = mountains(img, rng, pal, 4, 0.36, 0.78, pal[3])
    return img

def sc_sea(w, h, rng, pal):
    hz = rng.uniform(0.5, 0.58)
    img = sky(w, h, pal, hz)
    img = clouds(img, rng, 4, 0.05, 0.4, pal[3], 0.22)
    sx = rng.uniform(0.35, 0.65) * w
    img = add_sun(img, sx, h * (hz - 0.03), w * 0.05)
    img = water(img, rng, hz, pal, 2.0, sx)
    return img

def sc_rain(w, h, rng, pal):
    img = vgrad(w, h, [(0, pal[0]), (0.6, pal[1]), (1, pal[0])])
    img = bokeh(img, rng, 18, [pal[2], pal[3], '#d6ae68'], 0.03, 0.09, 0.3)
    img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * 0.01))
    img = np.asarray(img, float)
    def dr(d):
        for _ in range(int(w * 0.15)):
            x, y = rng.uniform(0, w), rng.uniform(0, h); r = rng.uniform(0.004, 0.012) * w
            d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=255)
            if rng.random() < 0.3: d.line([x, y, x + rng.normal(0, 2), y + rng.uniform(0.05, 0.2) * h], fill=180, width=max(1, int(r * 0.5)))
    m = shape_mask(w, h, dr, blur=0.6)
    img = blend(img, '#dfe9f3', m * 0.28)
    return img

def sc_candle(w, h, rng, pal):
    img = vgrad(w, h, [(0, '#0a1424'), (0.7, '#1a2233'), (1, '#2a2418')])
    img = bokeh(img, rng, 10, ['#d6ae68', '#f1d49a', '#c9845a'], 0.02, 0.06, 0.22)
    cx = w * rng.uniform(0.42, 0.58); top = h * 0.52; cw = w * 0.09
    img = blend(img, '#f1c27d', radial(w, h, cx, top - h * 0.06, w * 0.5, 2.0) * 0.55)
    body = shape_mask(w, h, lambda d: d.rounded_rectangle([cx - cw / 2, top, cx + cw / 2, h * 0.92], radius=cw * 0.15, fill=255), blur=1)
    shade = np.linspace(1.0, 0.65, w)[None, :] if cx > w / 2 else np.linspace(0.65, 1.0, w)[None, :]
    img = img * (1 - body[..., None]) + (hexc('#f3e6cf') * shade[..., None] * np.linspace(1, 0.8, h)[:, None, None]) * body[..., None]
    flame = shape_mask(w, h, lambda d: d.ellipse([cx - cw * 0.16, top - h * 0.13, cx + cw * 0.16, top - h * 0.015], fill=255), blur=w * 0.006)
    img = blend(img, '#ffd27a', flame)
    core = shape_mask(w, h, lambda d: d.ellipse([cx - cw * 0.07, top - h * 0.08, cx + cw * 0.07, top - h * 0.025], fill=255), blur=w * 0.004)
    img = blend(img, '#fff7e0', core)
    # flowers on the side
    def fl(d):
        for side in (-1, 1):
            for k in range(3):
                fx = cx + side * w * rng.uniform(0.18, 0.34); fy = h * rng.uniform(0.6, 0.8); r = w * rng.uniform(0.025, 0.04)
                d.line([fx, fy, fx + side * w * 0.01, h], fill=255, width=max(2, int(w * 0.006)))
                for p in range(5):
                    a = p * 1.2566 + rng.uniform(0, 0.5)
                    d.ellipse([fx + math.cos(a) * r - r * 0.7, fy + math.sin(a) * r - r * 0.7, fx + math.cos(a) * r + r * 0.7, fy + math.sin(a) * r + r * 0.7], fill=255)
    fm = shape_mask(w, h, fl, blur=1)
    img = blend(img, '#c98a7a', fm * 0.75)
    table = shape_mask(w, h, lambda d: d.rectangle([0, h * 0.9, w, h], fill=255))
    return blend(img, '#1a140c', table * 0.9)

def sc_night(w, h, rng, pal):
    img = vgrad(w, h, [(0, '#030914'), (0.55, pal[1]), (0.78, pal[2]), (1, pal[0])])
    img = stars(img, rng, int(w * h / 900), 0.72)
    band = shape_mask(w, h, lambda d: d.line([0, h * 0.62, w, h * 0.08], fill=255, width=int(w * 0.18)), blur=w * 0.08)
    img = blend(img, '#9fb7d6', band * 0.12)
    img = add_sun(img, rng.uniform(0.2, 0.8) * w, h * 0.22, w * 0.035, '#eef2f8', 3, 0.8)
    y = ridge(w, rng, h * 0.78, h * 0.05, 1.4)
    return blend(img, '#040a14', soften(ridge_mask(w, h, y), 1))

def sc_meadow(w, h, rng, pal):
    hz = 0.6
    img = sky(w, h, pal, hz)
    img = add_sun(img, rng.uniform(0.3, 0.7) * w, h * 0.52, w * 0.07)
    img = mountains(img, rng, pal, 2, 0.48, 0.58, pal[3])
    y = ridge(w, rng, h * 0.7, h * 0.03, 1.0)
    img = blend(img, '#2c3a2a', soften(ridge_mask(w, h, y), 1))
    def fl(d):
        for _ in range(int(w * 0.12)):
            x = rng.uniform(0, w); base = h * rng.uniform(0.75, 1.05); ht = h * rng.uniform(0.08, 0.3)
            d.line([x, base, x + rng.normal(0, 4), base - ht], fill=255, width=max(1, int(w * 0.004)))
            if rng.random() < 0.55:
                r = w * rng.uniform(0.006, 0.014); d.ellipse([x - r, base - ht - r, x + r, base - ht + r], fill=255)
    img = blend(img, '#1b1712', shape_mask(w, h, fl, blur=0.5) * 0.92)
    return bokeh(img, rng, 8, ['#f1d49a', '#ffe7b0'], 0.01, 0.03, 0.35)

def sc_sprout(w, h, rng, pal):
    img = vgrad(w, h, [(0, pal[1]), (1, pal[0])])
    img = bokeh(img, rng, 16, [pal[2], pal[3], '#f1d49a'], 0.03, 0.1, 0.3)
    img = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * 0.012)), float)
    cx = w * 0.5
    def dr(d):
        d.line([cx, h * 0.92, cx, h * 0.48], fill=255, width=int(w * 0.018))
        for side, y, s in ((-1, 0.58, 1.0), (1, 0.5, 0.85)):
            L = w * 0.2 * s
            d.polygon([(cx, h * y), (cx + side * L * 0.5, h * y - L * 0.38), (cx + side * L, h * y - L * 0.2), (cx + side * L * 0.55, h * y + L * 0.05)], fill=255)
        d.ellipse([w * 0.2, h * 0.88, w * 0.8, h * 1.05], fill=255)
    m = shape_mask(w, h, dr, blur=w * 0.004)
    img = blend(img, '#9cc18a', m)
    img = blend(img, '#2a2016', shape_mask(w, h, lambda d: d.ellipse([w * 0.2, h * 0.88, w * 0.8, h * 1.05], fill=255), blur=2))
    return blend(img, '#ffe9b5', radial(w, h, w * 0.75, h * 0.15, w * 0.6, 2) * 0.4)

def sc_stones(w, h, rng, pal):
    img = sc_lake(w, h, rng, pal, mist=0.35, sun=True)
    cx = w * rng.uniform(0.4, 0.6); y = h * 0.92; sizes = [0.2, 0.16, 0.12, 0.085]
    for i, s in enumerate(sizes):
        rw = w * s; rh = rw * 0.42; y -= rh * 0.9
        m = shape_mask(w, h, lambda d: d.ellipse([cx - rw / 2, y - rh / 2, cx + rw / 2, y + rh / 2], fill=255), blur=1)
        top = shape_mask(w, h, lambda d: d.ellipse([cx - rw / 2.4, y - rh / 2, cx + rw / 2.6, y + rh / 6], fill=255), blur=rw * 0.08)
        img = blend(img, '#1d2433', m)
        img = blend(img, pal[3], top * m * 0.25)
        cx += rng.normal(0, w * 0.008)
    return img

def sc_path(w, h, rng, pal):
    img = sc_peaks(w, h, rng, pal)
    hz = h * 0.7
    field = shape_mask(w, h, lambda d: d.rectangle([0, hz, w, h], fill=255))
    img = blend(img, '#22302a', field)
    path = shape_mask(w, h, lambda d: d.polygon([(w * 0.49, hz), (w * 0.51, hz), (w * 0.72, h), (w * 0.28, h)], fill=255), blur=2)
    img = blend(img, pal[3], path * 0.55)
    return mist_band(img, hz, h * 0.03, pal[3], 0.4)

def sc_sky(w, h, rng, pal):
    img = vgrad(w, h, [(0, pal[1]), (0.7, pal[2]), (1, pal[3])])
    img = clouds(img, rng, 7, 0.15, 0.9, '#ffffff', 0.4, 1.3)
    img = add_sun(img, rng.uniform(0.25, 0.75) * w, h * 0.3, w * 0.05, strength=0.85)
    return img

def sc_window(w, h, rng, pal):
    img = sc_night(w, h, rng, pal) * 0.55 + hexc('#0b1424') * 0.45
    fx, fy, fw, fh = w * 0.18, h * 0.12, w * 0.64, h * 0.62
    win = shape_mask(w, h, lambda d: d.rounded_rectangle([fx, fy, fx + fw, fy + fh], radius=w * 0.02, fill=255))
    inner = sc_sea(w, h, rng, PAL['dawn'])
    img = img * (1 - win[..., None]) + inner * win[..., None]
    frame = shape_mask(w, h, lambda d: (d.rounded_rectangle([fx, fy, fx + fw, fy + fh], radius=w * 0.02, outline=255, width=int(w * 0.03)), d.line([fx + fw / 2, fy, fx + fw / 2, fy + fh], fill=255, width=int(w * 0.02)), d.line([fx, fy + fh / 2, fx + fw, fy + fh / 2], fill=255, width=int(w * 0.02))))
    img = blend(img, '#2a2a33', frame)
    img = blend(img, '#f1c27d', radial(w, h, w * 0.5, h * 0.95, w * 0.6, 2) * 0.35)
    sill = shape_mask(w, h, lambda d: d.rectangle([fx - w * 0.05, fy + fh, fx + fw + w * 0.05, fy + fh + h * 0.05], fill=255))
    return blend(img, '#3a2e22', sill)

SCENES = {'lake': sc_lake, 'mist': sc_mist, 'forest': sc_forest, 'peaks': sc_peaks, 'sea': sc_sea, 'rain': sc_rain,
          'candle': sc_candle, 'night': sc_night, 'meadow': sc_meadow, 'sprout': sc_sprout, 'stones': sc_stones,
          'path': sc_path, 'sky': sc_sky, 'window': sc_window}

# one picture per track: (file stem, scene, palette)  numbering follows the page (01..60)
TRACKS = [
    ('rain', 'blue'), ('mist', 'teal'), ('candle', 'gold'), ('forest', 'teal'), ('peaks', 'dawn'),
    ('sea', 'gold'), ('meadow', 'dawn'), ('lake', 'night'), ('sea', 'dawn'), ('stones', 'teal'),
    # anxiety, stress, fear: lakes, mist, forest, blue landscapes
    ('mist', 'blue'), ('forest', 'blue'), ('lake', 'blue'), ('sky', 'blue'), ('stones', 'blue'),
    ('path', 'blue'), ('mist', 'teal'), ('night', 'night'), ('lake', 'teal'), ('rain', 'teal'),
    # sadness, loss, loneliness
    ('rain', 'night'), ('candle', 'rose'), ('lake', 'night'), ('sprout', 'teal'), ('sea', 'rose'),
    ('stones', 'night'), ('window', 'night'), ('sea', 'dusk'), ('peaks', 'dawn'), ('meadow', 'teal'),
    # frustration, guilt, inner pressure
    ('night', 'night'), ('forest', 'dusk'), ('candle', 'rose'), ('lake', 'rose'), ('sea', 'dusk'),
    ('sky', 'dusk'), ('sprout', 'green'), ('peaks', 'gold'), ('mist', 'rose'), ('path', 'dusk'),
    # comparison, confusion, self-challenges
    ('sky', 'teal'), ('peaks', 'gold'), ('meadow', 'gold'), ('path', 'gold'), ('candle', 'gold'),
    ('mist', 'dawn'), ('lake', 'dusk'), ('forest', 'green'), ('sprout', 'gold'), ('sea', 'teal'),
    # tranquility, healing, growth
    ('sky', 'dawn'), ('meadow', 'gold'), ('lake', 'gold'), ('meadow', 'dawn'), ('sky', 'gold'),
    ('peaks', 'dusk'), ('candle', 'gold'), ('sprout', 'green'), ('window', 'gold'), ('sea', 'gold'),
]
CATS = {'general_calm': ('lake', 'gold'), 'anxiety_stress_fear': ('mist', 'blue'),
        'sadness_loss_loneliness': ('rain', 'night'), 'frustration_guilt_inner_pressure': ('forest', 'dusk'),
        'comparison_confusion_self_challenges': ('peaks', 'dawn'), 'tranquility_healing_growth': ('meadow', 'gold'),
        'all': ('sky', 'gold'), 'favorites': ('candle', 'rose')}

def render(scene, pal, w, h, seed):
    rng = np.random.default_rng(seed)
    img = SCENES[scene](w * SS, h * SS, rng, PAL[pal])
    img = vignette(img, 0.35); img = grade(img, rng)
    return Image.fromarray(img.astype(np.uint8)).resize((w, h), Image.LANCZOS)

def _smooth(pts, n=8):
    """closed Catmull-Rom curve through pts"""
    out = []; L = len(pts)
    for i in range(L):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % L], pts[(i + 2) % L]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out

def person_back(img, cx, base, s, rim='#f6c77e'):
    """A woman seen from behind, sitting at the end of the pier: long loose hair over her back (no head cover),
    over-ear headphones. Backlit silhouette with a warm rim of light."""
    h, w = img.shape[:2]
    P = lambda pts: [(cx + x * s, base - y * s) for x, y in pts]
    body = P([(-0.44, 0), (-0.45, 0.2), (-0.42, 0.42), (-0.36, 0.56), (-0.22, 0.64), (-0.08, 0.7), (0.08, 0.7), (0.22, 0.64), (0.36, 0.56), (0.42, 0.42), (0.45, 0.2), (0.44, 0)])
    hair = P([(-0.15, 1.0), (-0.17, 0.86), (-0.2, 0.7), (-0.22, 0.52), (-0.2, 0.36), (-0.13, 0.28), (-0.04, 0.25), (0.05, 0.26), (0.14, 0.3), (0.21, 0.4), (0.22, 0.56), (0.2, 0.72), (0.17, 0.87), (0.15, 1.0), (0.1, 1.08), (0, 1.1), (-0.1, 1.08)])
    head = [cx - 0.145 * s, base - 1.1 * s, cx + 0.145 * s, base - 0.78 * s]
    def dr(d):
        d.polygon(_smooth(body, 6), fill=255); d.ellipse(head, fill=255); d.polygon(_smooth(hair, 8), fill=255)
    m = shape_mask(w, h, dr, blur=0.8)
    hm = shape_mask(w, h, lambda d: (d.polygon(_smooth(hair, 8), fill=255), d.ellipse(head, fill=255)), blur=0.8)
    phones = shape_mask(w, h, lambda d: (
        d.arc([cx - 0.19 * s, base - 1.17 * s, cx + 0.19 * s, base - 0.8 * s], 200, 340, fill=255, width=max(2, int(0.035 * s))),
        d.rounded_rectangle([cx - 0.215 * s, base - 1.0 * s, cx - 0.13 * s, base - 0.86 * s], radius=0.035 * s, fill=255),
        d.rounded_rectangle([cx + 0.13 * s, base - 1.0 * s, cx + 0.215 * s, base - 0.86 * s], radius=0.035 * s, fill=255)), blur=0.8)
    allm = np.clip(m + phones, 0, 1)
    halo = np.clip(soften(allm, s * 0.02) - allm, 0, 1) * 2.4
    img = blend(img, rim, np.clip(halo, 0, 1) * 0.85)
    img = blend(img, '#0a1220', m)
    # hair: dark warm brown with soft light along its edges, so it reads as long hair
    edge = np.clip(hm - soften(hm, s * 0.03) * 0.0, 0, 1) * (1 - np.clip(soften(1 - hm, s * 0.035) * 1.0, 0, 1))
    img = blend(img, '#1f140e', hm * 0.95)
    img = blend(img, '#9a6436', np.clip(soften(1 - hm, s * 0.03) * hm * 1.6, 0, 1) * 0.8)
    strands = shape_mask(w, h, lambda d: [d.line(_smooth([(cx + k * 0.028 * s, base - 1.0 * s), (cx + k * 0.034 * s, base - 0.7 * s), (cx + k * 0.03 * s, base - 0.32 * s)], 6)[:13], fill=255, width=max(1, int(0.005 * s))) for k in range(-6, 7)], blur=1.2)
    img = blend(img, '#5a3a22', strands * hm * 0.18)
    img = blend(img, '#151b28', phones)
    img = blend(img, rim, np.clip(soften(phones, 1.2) - phones * 0.6, 0, 1) * 0.0)
    return img

def hero(w, h, seed=7, cx_frac=0.62, sun_frac=0.2, pier_left=False):
    # on wide screens the title sits on the right (Arabic), so she sits on the left: pier_left=True
    rng = np.random.default_rng(seed); W, H = w * SS, h * SS
    pal = ['#071b33', '#22385e', '#e0965a', '#ffd79a']
    hz = 0.6
    img = vgrad(W, H, [(0, '#071b33'), (0.25, '#1b3156'), (0.42, '#6c5a6e'), (0.52, '#d98d58'), (0.6, '#ffd49a'), (1, '#ffd49a')])
    img = clouds(img, rng, 6, 0.08, 0.36, '#f1b98a', 0.22, 1.3)
    sx = W * sun_frac
    img = add_sun(img, sx, H * (hz - 0.085), W * 0.03, glow=8)
    img = mountains(img, rng, pal, 3, hz - 0.1, hz - 0.015, '#f3b985')
    img = water(img, rng, hz, pal, 1.6, sx)
    img = mist_band(img, H * hz, H * 0.03, '#f6d9a8', 0.35, rng)
    # wooden pier from the right edge
    fx = (lambda x: 1 - x) if pier_left else (lambda x: x)
    pier = shape_mask(W, H, lambda d: d.polygon([(W * fx(0.48), H * 0.83), (W * fx(1.0), H * 0.79), (W * fx(1.0), H * 0.86), (W * fx(0.48), H * 0.86)], fill=255), blur=1)
    img = blend(img, '#0d1524', pier)
    legs = shape_mask(W, H, lambda d: [d.rectangle([W * fx(x) - (W * 0.008 if pier_left else 0), H * 0.85, W * fx(x) + (0 if pier_left else W * 0.008), H], fill=255) for x in (0.52, 0.66, 0.8, 0.94)], blur=1)
    img = blend(img, '#0a111d', legs)
    img = person_back(img, W * cx_frac, H * 0.83, H * 0.26)
    img = vignette(img, 0.45); img = grade(img, rng)
    return Image.fromarray(img.astype(np.uint8)).resize((w, h), Image.LANCZOS)

def main():
    os.makedirs(OUT, exist_ok=True)
    big = hero(1600, 900, cx_frac=0.3, sun_frac=0.6, pier_left=True)
    big.save(os.path.join(OUT, 'hero-1600.webp'), quality=72, method=6)
    big.resize((960, 540), Image.LANCZOS).save(os.path.join(OUT, 'hero-960.webp'), quality=72, method=6)
    tall = hero(760, 960, cx_frac=0.62)
    tall.save(os.path.join(OUT, 'hero-mobile.webp'), quality=70, method=6)
    for i, (k, (sc, pal)) in enumerate(CATS.items()):
        render(sc, pal, 480, 300, 100 + i).save(os.path.join(OUT, f'cat-{k}.webp'), quality=70, method=6)
    for i, (sc, pal) in enumerate(TRACKS, 1):
        render(sc, pal, 192, 192, 1000 + i).save(os.path.join(OUT, f't{i:02d}.webp'), quality=68, method=6)
    print('done', len(TRACKS))

if __name__ == '__main__':
    main()

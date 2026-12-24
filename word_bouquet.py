"""3D flowers typed out of words.  pip install numpy pillow ; python word_bouquet.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 220, 260          # grid in characters
CW, CH = 6, 7            # pixels per character
rng = np.random.default_rng(7)
WORDS = ["rose ", "lily&bloom ", "leaf ", "paper "]

zbuf = np.full((H, W), -1e9)
col = np.zeros((H, W, 3))
kind = np.full((H, W), -1)

def rot(ax, ay):
    cx, sx, cy, sy = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]) @ np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])

def splat(P, C, k):
    """z-buffer: larger z is closer to the viewer"""
    x, y, z = P.reshape(-1, 3).T
    if k != 3:                             # gather blooms above the wrap
        x, y = 110 + (x - 110) * .85, y * .78 + 4
    C = C.reshape(-1, 3)
    xi, yi = x.astype(int), y.astype(int)
    ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
    xi, yi, z, C = xi[ok], yi[ok], z[ok], C[ok]
    o = np.argsort(z)                      # near points written last
    xi, yi, z, C = xi[o], yi[o], z[o], C[o]
    win = z > zbuf[yi, xi]
    zbuf[yi[win], xi[win]] = z[win]
    col[yi[win], xi[win]] = C[win]
    kind[yi[win], xi[win]] = k

def shade(P, base):
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    light = np.array([-.4, -.6, .7]); light /= np.linalg.norm(light)
    return base * (0.55 + 0.55 * np.abs(n @ light))[..., None]

def petal(center, R, angle, length, width, lift, curl, base, tip, k, spots=False):
    s = np.linspace(0.03, 1, 260)[:, None]          # along petal
    u = np.linspace(-1, 1, 200)[None]               # across petal
    half = width * np.sin(np.pi * np.minimum(s * .92, 1)) ** .8
    r = s * length
    side = u * half
    z = lift * s * length - curl * s**3 * length + .25 * half * u**2
    c, sn = np.cos(angle), np.sin(angle)
    X = r * c - side * sn
    Y = r * sn + side * c
    P = np.stack([X, Y, z * np.ones_like(X)], -1)
    mix = (np.abs(u) ** 2 * np.ones_like(s))[..., None]
    C = np.array(base) * (1 - mix) + np.array(tip) * mix
    C = C * (1 - .25 * np.exp(-(u / .07) ** 2))[..., None]     # midrib
    if spots:
        dot = (rng.random(X.shape) < .012) & (s < .65) & (np.abs(u) < .7)
        C[dot] = (120, 10, 55)
    C = shade(P, C)
    splat(P @ R.T + center, C, k)

def lily(x, y, z, size, tilt, spin):
    R = rot(*tilt); c = np.array([x, y, z])
    for i in range(6):
        petal(c, R, spin + i * np.pi/3, size, size * (.30 if i % 2 else .22),
              .55 + .02 * i, .5, (205, 35, 105), (255, 225, 235), 1, spots=True)
    for i in range(6):                                # stamens
        a = spin + i * np.pi/3 + .5
        t = np.linspace(0, 1, 300)[:, None]
        end = np.array([np.cos(a)*.45, np.sin(a)*.45, .75]) * size
        splat((t * end) @ R.T + c, np.tile((225, 230, 160.), (300, 1)), 1)
        blob = end + rng.normal(0, size*.025, (600, 3))
        splat(blob @ R.T + c + (0, 0, 2), np.tile((175, 80, 20.), (600, 1)), 1)

def rose(x, y, z, size, tilt, spin):
    R = rot(*tilt); c = np.array([x, y, z])
    for i in range(24):                               # golden-angle spiral
        q = i / 23                                    # 0 = heart, 1 = outer
        petal(c + (0, 0, (1-q) * size * .15), R, spin + i * 2.39996,
              size * (.25 + .75*q), size * (.2 + .4*q),
              1.5 - 1.25*q, .35*q, (150, 55, 70), (245, 170, 170), 0)

def leaf(x, y, angle, size):
    petal(np.array([x, y, -60.]), rot(.2, .2), angle, size, size*.3,
          .1, .2, (35, 75, 40), (90, 135, 70), 2)

# ---- composition: change these to redesign ----
for i in range(14):
    a = i * 2*np.pi/14
    leaf(110 + 55*np.cos(a), 125 + 65*np.sin(a), a, 55)
for x, y in [(62, 75), (155, 70), (110, 130), (50, 165), (170, 160), (112, 212), (110, 40)]:
    rose(x, y, -20, 38, (rng.uniform(-.4, .4), rng.uniform(-.4, .4)), rng.uniform(0, 6))
lily(108, 82, 15, 58, (-.35, .15), .3)
lily(72, 185, 10, 55, (.3, -.3), 1.0)
lily(165, 205, 0, 50, (.25, .35), .1)

# ---- paper wrap with folds and a ribbon ----
t = np.linspace(0, 1, 500)[:, None]
u = np.linspace(-1, 1, 500)[None]
px = 110 + u * (92 - 72*t)
py = 150 + 108*t + 22*(1 - u**2)*(1 - t) - 8*np.abs(np.sin(u*7))*(1 - t)
paper = np.array((222, 196, 168.)) * (.78 + .22*np.cos(u*7 + t*2))[..., None]
paper[(t[:, 0] > .55) & (t[:, 0] < .64)] = (165, 30, 70)
splat(np.stack([px, py, np.full_like(px, 200)], -1), paper, 3)

# ---- type it out ----
try:
    font = ImageFont.truetype("DejaVuSansMono-Bold.ttf", 9)
except OSError:
    font = ImageFont.load_default()

def glyph(ch):
    im = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(im).text((0, -2), ch, font=font, fill=255)
    return np.array(im) / 255

cache = {ch: glyph(ch) for ch in set("".join(WORDS))}
out = np.zeros((H*CH, W*CW, 3)) + (12, 10, 14)
for y in range(H):
    for x in range(W):
        if kind[y, x] < 0:
            continue
        word = WORDS[kind[y, x]]
        ink = np.clip(.45 + 1.0 * cache[word[(x + 3*y) % len(word)]], 0, 1.3)[..., None]
        out[y*CH:(y+1)*CH, x*CW:(x+1)*CW] = col[y, x] * ink

Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save("bouquet.png")
print("saved bouquet.png")

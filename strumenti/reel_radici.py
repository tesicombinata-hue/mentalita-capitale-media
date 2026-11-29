#!/usr/bin/env python3
"""Reel in inglese "Degree vs Skills" (radici) – 29/11.

Stesso giorno, due semi. DEGREE cresce subito (albero con il tocco da laureato) e ride di SKILLS,
che innaffia una piantina che non cresce. La camera scende sotto terra: le radici di SKILLS sono enormi
(PRACTICE, FAILURES, PROJECTS, REPS, FEEDBACK), quelle di DEGREE quasi niente.
Arriva la tempesta "AI": un fulmine colpisce l'albero di DEGREE, che viene sradicato. La piantina tiene
e diventa l'albero più grande. Finale: SKILLS dà un seme a DEGREE, che lo pianta (loop con l'inizio).
Elemento che fa commentare: la tempesta si chiama AI + "Degree or skills? Pick one. Defend it."
Uso: python3 reel_radici.py contenuto.json uscita.mp4 [secondo -> png]
"""
import json, math, sys, os, random
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import motore_mc as mc
import motore_arch as A
from motore_arch import W, H, WHITE, BLUE, ease, lin, keys

C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
DUR = C["durata"]; T = C["tempi"]
WW, WH = 1080, 2700
GY = 1250
V1 = A.V(1, 540, 960)
DX, DTX = 360, 230            # DEGREE: omino e albero
SX, STX = 730, 860            # SKILLS: omino e piantina
WARM = (255, 150, 130)

# ---------------------------------------------------------------- sfondo fisso
def make_bg():
    a = np.zeros((WH, WW, 3), np.float32)
    ys = np.arange(WH)[:, None]; xs = np.arange(WW)[None, :]
    sky = np.clip(ys / GY, 0, 1)
    for c, (t0, t1) in enumerate(zip((6, 8, 22), (16, 18, 34))):
        a[:, :, c] = t0 + (t1 - t0) * sky
    # luce ambiente: calda a sinistra, fredda a destra
    for cx, col, r in ((250, (70, 22, 20), 520), (830, (12, 34, 80), 560)):
        g = np.exp(-(((xs - cx) ** 2 + (ys - 950) ** 2) / (2 * r * r)))
        for c in range(3): a[:, :, c] += col[c] * g
    under = ys >= GY
    dirt = np.clip((ys - GY) / 1000, 0, 1)
    for c, (t0, t1) in enumerate(zip((34, 25, 20), (12, 9, 8))):
        a[:, :, c] = np.where(under, t0 + (t1 - t0) * dirt, a[:, :, c])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    rg = random.Random(3)
    for _ in range(120):
        x, y = rg.uniform(0, WW), rg.uniform(0, GY - 300); c = rg.randint(60, 150)
        d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(c, c, c + 10))
    for _ in range(90):
        x, y = rg.uniform(0, WW), rg.uniform(GY + 30, WH); r = rg.uniform(3, 9); c = rg.randint(38, 56)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(c, c - 6, c - 10))
    d.rectangle([0, GY, WW, GY + 14], fill=(46, 36, 30)); d.line([(0, GY), (WW, GY)], fill=(90, 74, 60), width=4)
    for x in range(0, WW, 14):
        h = rg.uniform(6, 16); d.line([(x, GY), (x + rg.uniform(-4, 4), GY - h)], fill=(40, 70, 40), width=3)
    return img
BG = make_bg()

# ---------------------------------------------------------------- radici
def gen_roots(x, y, seed, depth, L0, spread):
    rg = random.Random(seed); segs = []
    def rec(x, y, ang, L, dep, t0, w):
        x1 = x + math.cos(ang) * L; y1 = y + math.sin(ang) * L
        dur = L / 260.0
        segs.append((x, y, x1, y1, t0, t0 + dur, w, dep))
        if dep >= depth: return
        n = 2 if dep < 2 else rg.choice((2, 2, 3))
        for k in range(n):
            a2 = ang + rg.uniform(-spread, spread) + (k - (n - 1) / 2) * 0.45
            a2 = max(0.25, min(math.pi - 0.25, a2))
            rec(x1, y1, a2, L * rg.uniform(0.8, 0.9), dep + 1, t0 + dur, max(2, w * 0.7))
    for k, a0 in enumerate((math.pi / 2, math.pi / 2 - 0.55, math.pi / 2 + 0.55)):
        rec(x, y, a0, L0 * (1 if k == 0 else 0.8), 0, 0, 12)
    m = max(s[5] for s in segs)
    return [(a, b, c, d_, t0 / m, t1 / m, w, dep) for a, b, c, d_, t0, t1, w, dep in segs]

ROOTS_S = gen_roots(STX, GY + 6, 11, 6, 235, 0.28)
ROOTS_D = [(x0, y0, x1, y1, t0, t1, w * 0.5, dep) for x0, y0, x1, y1, t0, t1, w, dep in gen_roots(DTX, GY + 6, 4, 2, 34, 0.6)]
# etichette sulle punte profonde, scelte ben distanziate
_tips = sorted([s for s in ROOTS_S if s[7] == 5 and 150 < s[2] < 960], key=lambda s: s[2])
LABELS = []
for word, frac in zip(C["radici"], (0.08, 0.3, 0.52, 0.74, 0.95)):
    s = _tips[int(frac * (len(_tips) - 1))]; LABELS.append((word, s[2], s[3], s[5]))

def roots_p(t):
    return keys(t, [(0.8, 0), (T["giu"], 0.22), (T["su"] - 0.3, 0.85), (T["tempesta"] + 2.5, 0.92), (T["cresce"] + 1.2, 1.0)])

def draw_roots(d, segs, p, col, rot=None):
    for x0, y0, x1, y1, t0, t1, w, dep in segs:
        if p <= t0: continue
        f = min(1, (p - t0) / (t1 - t0)); xe, ye = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        P0, P1 = (x0, y0), (xe, ye)
        if rot: P0, P1 = rot(P0), rot(P1)
        d.line([P0, P1], fill=col, width=int(max(2, w)))

# ---------------------------------------------------------------- alberi e oggetti
def rotp(p, b, a):
    c, s = math.cos(a), math.sin(a); x, y = p[0] - b[0], p[1] - b[1]
    return (b[0] + x * c - y * s, b[1] + x * s + y * c)

CROWN = [(0, 0, 1.0), (-0.62, 0.28, 0.72), (0.62, 0.28, 0.72), (-0.42, -0.5, 0.7), (0.42, -0.5, 0.7), (0, -0.78, 0.66), (-0.85, -0.15, 0.55), (0.85, -0.15, 0.55)]

def tree(d, x, h, R, ang=0.0, cap=0.0, glowcol=None):
    """Albero alto h con chioma di raggio R; ang = inclinazione (radianti) attorno alla base."""
    if h <= 1: return None
    b = (x, GY); tw = max(6, h * 0.06)
    P = lambda px, py: rotp((x + px, GY - py), b, ang)
    d.polygon([P(-tw, 0), P(tw, 0), P(tw * 0.55, h), P(-tw * 0.55, h)], fill=(96, 66, 44))
    d.line([P(0, h * 0.55), P(R * 0.45, h * 0.8)], fill=(96, 66, 44), width=int(tw * 0.6))
    d.line([P(0, h * 0.62), P(-R * 0.4, h * 0.85)], fill=(96, 66, 44), width=int(tw * 0.6))
    if R > 2:
        for dx, dy, r in CROWN:
            c = P(dx * R, h + R * 0.25 - dy * R); rr = r * R * 0.62
            d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(62, 150, 80))
        for dx, dy, r in CROWN:
            c = P(dx * R - r * R * 0.12, h + R * 0.25 - dy * R + r * R * 0.14); rr = r * R * 0.42
            d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(110, 200, 120))
    if cap > 0:                                                          # tocco da laureato in cima
        top = P(0, h + R * 1.08 + 260 * (1 - cap))
        q = lambda dx, dy: (top[0] + dx, top[1] + dy)
        d.polygon([q(-60, 0), q(0, -22), q(60, 0), q(0, 22)], fill=(20, 20, 26), outline=(70, 70, 80))
        d.rectangle([q(-26, 4)[0], q(-26, 4)[1], q(26, 28)[0], q(26, 28)[1]], fill=(20, 20, 26))
        d.line([q(0, 0), q(46, 6), q(46, 40)], fill=(230, 190, 70), width=4)
    return P(0, h + R * 0.4)

def sprout(d, x, h, bend=0.0):
    b = (x, GY); P = lambda px, py: rotp((x + px, GY - py), b, bend)
    d.line([P(0, 0), P(0, h)], fill=(90, 170, 90), width=4)
    for s in (-1, 1):
        c = P(s * 12, h - 2); d.ellipse([c[0] - 11, c[1] - 6, c[0] + 11, c[1] + 6], fill=(110, 200, 120))

def can(d, hx, hy, tilt):
    """Annaffiatoio tenuto per il manico in (hx, hy); tilt 0..1 inclina il beccuccio."""
    a = 0.5 * tilt; P = lambda px, py: rotp((hx + px, hy + py), (hx, hy), a)
    d.polygon([P(-10, 6), P(34, 6), P(34, 50), P(-10, 50)], fill=(110, 150, 200), outline=(170, 200, 240))
    d.line([P(30, 18), P(70, -4)], fill=(170, 200, 240), width=6)
    d.arc([hx - 8, hy - 18, hx + 30, hy + 14], 180, 360, fill=(170, 200, 240), width=4)
    return P(72, -4)

def scroll(d, x, y):
    d.rounded_rectangle([x - 22, y - 7, x + 22, y + 7], radius=6, fill=(235, 230, 210), outline=(170, 160, 130))
    d.line([(x - 4, y - 7), (x - 4, y + 7)], fill=(200, 60, 60), width=3)

# ---------------------------------------------------------------- stato nel tempo
def degree_tree(t):
    g = ease((t - 0.8) / 0.9); over = 1 + 0.12 * math.sin(min(1, max(0, (t - 0.8) / 0.9)) * math.pi)
    h = 400 * g * over; R = 118 * ease((t - 1.0) / 0.8)
    cap = ease((t - 1.7) / 0.35)
    s = storm(t)
    sway = 0.06 * s * math.sin(t * 7) + 0.04 * s
    fall = ease((t - T["fulmine2"] - 0.1) / 0.55)
    ang = sway * (1 - fall) - 1.42 * fall
    if fall >= 1: ang = -1.42 + 0.03 * math.exp(-(t - T["fulmine2"] - 0.65) * 6) * math.sin((t - T["fulmine2"]) * 30)
    return h, R, cap, ang, fall

def skills_tree(t):
    g = ease((t - T["cresce"]) / 1.2)
    return 22 + 470 * g, 135 * ease((t - T["cresce"] - 0.2) / 1.0), 0.18 * storm(t) * math.sin(t * 6)

def storm(t):
    return ease((t - T["tempesta"]) / 0.7) * (1 - ease((t - T["sereno"]) / 0.6))

# ---------------------------------------------------------------- persone
def degree_guy(d, t):
    k = 0.62; x = DX
    if t < 0.9:
        sit = 0.65 * (1 - ease((t - 0.6) / 0.3)); return A.figure(d, V1, x, GY, "focus", WHITE, arms=(0.22, 0.22), sit=sit, k=k), None
    if t < 1.8:
        a = 0.9 * ease((t - 1.3) / 0.3); return A.figure(d, V1, x, GY, "big", WHITE, arms=(a, a), k=k), None
    if t < 3.3:
        b = abs(math.sin(t * 9)) * 10
        return A.figure(d, V1, x, GY - b, "big", WHITE, arms=(0.15, 0.48), sway=4 * math.sin(t * 9), k=k), None
    if t < T["tempesta"]:
        return A.figure(d, V1, x, GY, "smug", WHITE, arms=(0.1, 0.1), k=k), None
    if t < T["fulmine2"] + 0.1:
        kind = "worried" if t < T["fulmine1"] else "scared"
        a = 0.85 if t >= T["fulmine2"] - 0.6 else 0.2
        return A.figure(d, V1, x, GY, kind, WHITE, arms=(a, a), k=k, sway=3 * math.sin(t * 20)), None
    if t < T["seme"]:
        sit = ease((t - T["fulmine2"] - 0.6) / 0.5)
        head = A.figure(d, V1, x, GY, "tired", WHITE, arms=(0.3, 0.1), sit=sit, k=k)
        return head, hand_of(x, 0.3, -1, k, sit)
    if t < T["pianta"]:
        up = 0.4 * ease((t - T["seme"]) / 0.3) * (1 - ease((t - T["seme"] - 0.6) / 0.3))
        sit = 1 - ease((t - T["seme"]) / 0.4)
        return A.figure(d, V1, x, GY, "neutral" if t < T["seme"] + 0.5 else "focus", WHITE, arms=(0.1, up), sit=sit, k=k), None
    sit = 0.65 * ease((t - T["pianta"]) / 0.3)
    return A.figure(d, V1, x, GY, "focus", WHITE, arms=(0.22, 0.22), sit=sit, k=k), None

def hand_of(x, up, side, k, sit=0.0, gy=GY):
    th = math.radians(15 + 140 * up); hipy = -150 + 70 * sit
    return (x + (side * 14 + side * math.sin(th) * 130) * k, gy + (hipy - 135 + math.cos(th) * 130) * k)

def skills_pos(t):
    return keys(t, [(T["cammina"], SX), (T["cammina"] + 0.8, 470)])

def skills_guy(d, t):
    k = 0.62; x = skills_pos(t)
    if t < 0.9:
        sit = 0.65 * (1 - ease((t - 0.6) / 0.3)); A.figure(d, V1, x, GY, "focus", BLUE, arms=(0.22, 0.22), sit=sit, k=k); return None
    if t < T["fulmine1"] - 0.3:
        tilt = 0.5 + 0.5 * math.sin(t * 2.2)
        A.figure(d, V1, x, GY, "focus", BLUE, arms=(0.1, 0.36), k=k)
        h = hand_of(x, 0.36, 1, k); return ("can", h, tilt)
    if t < T["sereno"]:
        A.figure(d, V1, x, GY, "strain", BLUE, arms=(0.55, 0.62), sit=0.7, k=k, sway=4 * math.sin(t * 13)); return None
    if t < T["cammina"]:
        a = 0.85 if T["cresce"] + 1.0 <= t < T["cresce"] + 1.7 else 0.12
        A.figure(d, V1, x, GY, "smile" if a < 0.5 else "big", BLUE, arms=(a, a), k=k); return None
    walking = t < T["cammina"] + 0.8
    up = 0.42 * ease((t - T["seme"] + 0.2) / 0.3) * (1 - ease((t - T["seme"] - 0.5) / 0.3))
    A.figure(d, V1, x, GY, "smile", BLUE, arms=(up, 0.1), legs=0.7 * math.sin(t * 14) if walking else 0, k=k)
    if T["seme"] - 0.2 <= t < T["seme"] + 0.45: return ("seed", hand_of(x, up, -1, k), 0)
    return None

# ---------------------------------------------------------------- scena
def world(t):
    img = BG.copy()
    s = storm(t)
    if s > 0: img = Image.blend(img, Image.new("RGB", (WW, WH), (4, 4, 8)), 0.55 * s)
    d = ImageDraw.Draw(img)
    for xx, s_, col in ((300, "DEGREE", WARM), (790, "SKILLS", (140, 200, 255))):
        fnt = mc.font(44, mc.INTER); d.text((xx - mc.text_w(s_, fnt) / 2, 470), s_, font=fnt, fill=col)
    if s > 0:                                                             # nuvole della tempesta
        drift = (1 - ease((t - T["tempesta"]) / 0.8)) * 700 - ease((t - T["sereno"]) / 0.7) * 900
        rg = random.Random(9)
        for j in range(16):
            cx = 120 + j * 62 + drift + 20 * math.sin(t + j); cy = 330 + rg.uniform(-60, 60); r = rg.uniform(70, 120)
            c = int(38 + 20 * (j % 3))
            d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(c, c, c + 6))
        fnt = mc.font(150, mc.INTER); tw = mc.text_w("AI", fnt)
        d.text((540 - tw / 2 + drift, 245), "AI", font=fnt, fill=(int(230 * s), int(50 * s), int(50 * s)))
    # alberi
    h, R, cap, ang, fall = degree_tree(t)
    tree(d, DTX, h, R, ang, cap)
    sh, sR, bend = skills_tree(t)
    if sR > 3: tree(d, STX, sh, sR, bend * 0.2)
    else: sprout(d, STX, sh, bend)
    # persone
    head, scroll_hand = degree_guy(d, t)
    if scroll_hand: scroll(d, *scroll_hand)
    sk = skills_guy(d, t)
    if sk and sk[0] == "can":
        tip = can(d, sk[1][0] - 8, sk[1][1] - 10, sk[2])
        for j in range(6):                                               # gocce
            ph = (t * 2.4 + j / 6) % 1
            px = tip[0] + (STX - tip[0]) * ph; py = tip[1] + (GY - tip[1]) * ph + 30 * math.sin(ph * math.pi) * 0
            d.ellipse([px - 4, py - 6, px + 4, py + 6], fill=(140, 200, 255))
    if sk and sk[0] == "seed" or (T["seme"] + 0.45 <= t < T["pianta"] + 0.3):
        if sk and sk[0] == "seed": p = sk[1]
        else: p = hand_of(DX, 0.22 if t >= T["pianta"] else 0.1, 1, 0.62, 0.65 * ease((t - T["pianta"]) / 0.3) if t >= T["pianta"] else 0)
        d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=(140, 200, 255), outline=WHITE)
    if t >= T["pianta"] + 0.3:                                           # il seme piantato di DEGREE
        d.ellipse([DX + 62, GY - 8, DX + 78, GY + 8], fill=(140, 200, 255))
    # semi del frame 0
    if t < 0.7:
        for xx in (DTX, STX):
            ph = min(1, max(0, (t - 0.2) / 0.4))
            d.ellipse([xx - 7, GY - 60 + 60 * ph - 7, xx + 7, GY - 60 + 60 * ph + 7], fill=(200, 170, 110))
    # radici (livello luminoso separato)
    lay = Image.new("RGB", (WW, WH), (0, 0, 0)); ld = ImageDraw.Draw(lay)
    draw_roots(ld, ROOTS_S, roots_p(t), (80, 190, 255))
    rot = (lambda P: rotp(P, (DTX, GY), ang * 1.0)) if fall > 0 else None
    draw_roots(ld, ROOTS_D, ease((t - 0.8) / 0.9), (230, 120, 100), rot)
    return img, lay, head

def camera(t):
    tl = [(0, 1.28, 540, 860), (0.8, 1.2, 540, 842), (T["giu"], 1.2, 540, 842), (T["giu"] + 0.8, 1.0, 540, 1520),
          (T["su"], 1.0, 540, 1520), (T["su"] + 0.7, 1.2, 540, 842), (T["fulmine2"] + 0.2, 1.2, 540, 842), (T["fulmine2"] + 0.7, 1.1, 470, 880),
          (T["cresce"], 1.1, 500, 880), (T["cresce"] + 1.2, 1.05, 540, 920), (T["cammina"], 1.05, 540, 920), (DUR, 1.12, 500, 900)]
    return tuple(keys(t, [(r[0], r[i + 1]) for r in tl]) for i in range(3))

def to_screen(p, cam):
    z, cx, cy = cam; return ((p[0] - cx) * z + 540, (p[1] - cy) * z + 960)

def frame(t):
    cam = camera(t); z, cx, cy = cam
    wimg, lay, head = world(t)
    aff = (1 / z, 0, cx - 540 / z, 0, 1 / z, cy - 960 / z)
    img = wimg.transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR, fillcolor=(0, 0, 0))
    lay = lay.transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR, fillcolor=(0, 0, 0))
    img = mc.glow(img, lay, radius=16, strength=1.5)
    d = ImageDraw.Draw(img)
    p = roots_p(t)
    for word, x, y, tt in LABELS:                                        # parole sulle radici
        if p > tt:
            a = min(1, (p - tt) / 0.05); P = to_screen((x, y + 14), cam); fnt = mc.font(34, mc.INTER)
            tx = min(max(P[0] - mc.text_w(word, fnt) / 2, 20), W - 20 - mc.text_w(word, fnt))
            d.text((tx + 2, P[1] + 3), word, font=fnt, fill=(0, 0, 0))
            d.text((tx, P[1]), word, font=fnt, fill=tuple(int(c * a) for c in (200, 240, 255)))
    s = storm(t)
    if s > 0:                                                            # pioggia
        rg = random.Random(int(t * 30))
        for _ in range(int(140 * s)):
            x = rg.uniform(0, W); y = rg.uniform(0, H)
            d.line([(x, y), (x - 10, y + 34)], fill=(120, 130, 150), width=2)
    for tf, target in ((T["fulmine1"], (980, GY - 40)), (T["fulmine2"], (DTX, GY - 420))):
        if 0 <= t - tf < 0.18:
            rg = random.Random(int(tf * 10)); pts = [to_screen((600 + (target[0] - 600) * 0.0, 360), cam)]
            for k in range(1, 9):
                q = k / 8; wx = 600 + (target[0] - 600) * q + rg.uniform(-40, 40); wy = 360 + (target[1] - 360) * q
                pts.append(to_screen((wx, wy), cam))
            d.line(pts, fill=(255, 255, 230), width=7); d.line(pts, fill=(255, 255, 255), width=3)
        if 0 <= t - tf < 0.12:
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.55 * (1 - (t - tf) / 0.12)); d = ImageDraw.Draw(img)
    sh = 0
    for s0, amp in ((T["fulmine2"], 14), (T["fulmine2"] + 0.62, 18)):
        if 0 <= t - s0 < 0.3: sh = amp * math.sin(t * 90) * (1 - (t - s0) / 0.3)
    if sh: img = Image.fromarray(np.roll(np.asarray(img), int(sh), axis=1)); d = ImageDraw.Draw(img)
    for who, s_, a0, b0 in C["fumetti"]:
        if a0 <= t < b0:
            x = DX if who == "d" else skills_pos(t)
            P = to_screen((x, GY - 300), cam)
            al = ease((t - a0) / 0.08) * (1 - ease((t - b0 + 0.08) / 0.08))
            mc.bubble(d, min(max(P[0], 200), W - 200), P[1], s_, size=30, alpha=al)
    grad = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(grad)                # velo scuro dietro i testi
    for y in range(0, 420, 6): gd.rectangle([0, y, W, y + 6], fill=int(150 * (1 - y / 420)))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, grad); d = ImageDraw.Draw(img)
    A.caption(d, C["testi"], t, DUR, y=170, size=62)
    if t >= T["domanda_t"]:
        A.question(d, C["domanda"], t, T["domanda_t"], 170, 70)
        A.question(d, C["domanda2"], t, T["domanda_t"] + 0.4, 265, 44)
    fnt = mc.font(28, mc.INTER); s_ = "@mentality.toons"
    d.text(((W - mc.text_w(s_, fnt)) / 2, 1790), s_, font=fnt, fill=(120, 120, 130))
    return img

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    ev = [(0.0, mc.s_hum(DUR, 0.035)), (0.45, mc.s_tok(260, 0.06, 0.3)), (0.5, mc.s_tok(240, 0.06, 0.3)),
          (0.8, mc.s_rise(0.9, 0.3, 300, 600)), (1.75, mc.s_pop(0.35, 500)), (1.9, mc.s_chime(0.3, 990))]
    for s, a, b in C["testi"]: ev.append((a, mc.s_pop(0.22, 800)))
    for w, s, a, b in C["fumetti"]: ev.append((a, mc.s_pop(0.2, 650)))
    for k in range(7): ev.append((2.0 + k * 0.17, mc.s_clap(0.12)))
    ev += [(T["giu"], mc.s_whoosh(0.8, 0.35, False)), (T["su"], mc.s_whoosh(0.7, 0.35))]
    for word, x, y, tt in LABELS:
        tl = [tt2 / 30 for tt2 in range(int(DUR * 30)) if roots_p(tt2 / 30) > tt]
        if tl: ev.append((tl[0], mc.s_chime(0.25, 660 + 110 * LABELS.index((word, x, y, tt)))))
    ev += [(T["tempesta"], mc.s_whoosh(1.4, 0.4)), (T["fulmine1"], mc.s_crack(1.0)), (T["fulmine1"] + 0.05, mc.s_thud(0.9, 50)),
           (T["fulmine2"], mc.s_crack(1.0)), (T["fulmine2"] + 0.05, mc.s_thud(1.0, 45)), (T["fulmine2"] + 0.62, mc.s_thud(1.0, 60)),
           (T["fulmine2"] + 0.65, mc.s_crack(0.6)), (T["cresce"], mc.s_rise(2.2, 0.45)), (T["seme"], mc.s_pop(0.3, 900)),
           (T["pianta"] + 0.3, mc.s_tok(260, 0.06, 0.3)), (T["domanda_t"], mc.s_chime(0.35, 660))]
    rg = random.Random(1)
    for k in range(int((T["sereno"] - T["tempesta"]) / 0.05)): ev.append((T["tempesta"] + k * 0.05, mc.s_clap(0.03 + 0.02 * rg.random())))
    A.finish(OUT, DUR, frame, ev)

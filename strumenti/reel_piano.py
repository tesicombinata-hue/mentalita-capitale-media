#!/usr/bin/env python3
"""Reel in inglese "Your plan vs God's plan" (la porta) – 29/11.

Sale di corsa le scale verso una casa con la porta "YOUR PLAN" (un obiettivo già grande). Bussa, la porta
si socchiude (luce)... e gli sbatte in faccia: cade nel buio, giù per tutto il precipizio. A terra, seduto,
pensa che sia finita. Dietro di lui, nel buio, c'era un portale enorme: si apre, luce d'oro, una città
di luce ("GOD'S PLAN"). Zoom indietro: la casa del suo piano è minuscola in confronto.
Domanda: "Has a closed door ever saved you?" (storie nei commenti, condivisioni).
Uso: python3 reel_piano.py contenuto.json uscita.mp4 [secondo -> png]
"""
import json, math, sys, os, random
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import motore_mc as mc
import motore_arch as A
from motore_arch import W, H, WHITE, ease, lin, keys

C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
DUR = C["durata"]; T = C["tempi"]
WW, WH = 2000, 4300
OX = 250
LEDGE = 900; FLOOR = 3300
STAIR0, STAIR1 = (OX + 330, 1500), (OX + 760, LEDGE)
DOOR_X = OX + 1000                       # bordo sinistro della porta
GATE = (OX + 150, 2000, OX + 1050, FLOOR)
GOLD = (255, 200, 110)
V1 = A.V(1, 540, 960)

# ---------------------------------------------------------------- sfondo fisso
def jag(rg, pts, amp):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 40))
        for k in range(n):
            q = k / n; out.append((x0 + (x1 - x0) * q + rg.uniform(-amp, amp), y0 + (y1 - y0) * q + rg.uniform(-amp, amp)))
    out.append(pts[-1]); return out

def make_bg():
    a = np.zeros((WH, WW, 3), np.float32); ys = np.arange(WH)[:, None]
    k = np.clip(ys / 2400, 0, 1)
    for c, (t0, t1) in enumerate(zip((10, 14, 30), (6, 6, 9))): a[:, :, c] = t0 + (t1 - t0) * k
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img); rg = random.Random(2)
    for _ in range(220):
        x, y = rg.uniform(0, WW), rg.uniform(0, 1300); c = rg.randint(70, 190) * (1 - y / 1500)
        d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=(int(c), int(c), int(c) + 12))
    m = (OX + 260, 300)
    for r, c in ((90, 18), (60, 30)): d.ellipse([m[0] - r, m[1] - r, m[0] + r, m[1] + r], fill=(c, c, c + 14))
    d.ellipse([m[0] - 34, m[1] - 34, m[0] + 34, m[1] + 34], fill=(225, 225, 210)); d.ellipse([m[0] - 18, m[1] - 40, m[0] + 46, m[1] + 24], fill=(14, 16, 32))
    # pareti di roccia della gola (dietro)
    d.polygon(jag(rg, [(0, 1250), (OX + 60, 1400), (OX + 120, 2200), (OX + 80, FLOOR), (0, FLOOR)], 18) + [(0, FLOOR)], fill=(20, 18, 22))
    d.polygon([(OX + 120, 1600), (OX + 1150, 1500), (OX + 1150, FLOOR), (OX + 80, FLOOR)], fill=(13, 12, 15))
    # sporgenza con la casa + parete di destra
    d.polygon(jag(rg, [(OX + 760, LEDGE), (WW, LEDGE), (WW, FLOOR), (OX + 1150, FLOOR), (OX + 1180, 2100), (OX + 1120, 1300), (OX + 900, LEDGE + 70), (OX + 760, LEDGE + 30)], 14), fill=(30, 27, 30))
    d.line([(OX + 760, LEDGE), (WW, LEDGE)], fill=(80, 74, 76), width=5)
    # pavimento della caverna
    d.rectangle([0, FLOOR, WW, WH], fill=(22, 18, 16)); d.line([(0, FLOOR), (WW, FLOOR)], fill=(70, 60, 52), width=5)
    for _ in range(60):
        x = rg.uniform(0, WW); y = rg.uniform(FLOOR + 20, WH); r = rg.uniform(4, 12)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(34, 28, 24))
    # scala
    n = 14
    for k in range(n):
        x0 = STAIR0[0] + (STAIR1[0] - STAIR0[0]) * k / n; y0 = STAIR0[1] + (STAIR1[1] - STAIR0[1]) * k / n
        x1 = STAIR0[0] + (STAIR1[0] - STAIR0[0]) * (k + 1) / n
        d.rectangle([x0, y0 - (STAIR0[1] - STAIR1[1]) / n, x1 + 2, y0 + 16], fill=(70, 62, 60), outline=(110, 100, 96))
    d.line([STAIR0, STAIR1], fill=(50, 44, 42), width=8)
    # la casa del suo piano
    hx0, hx1, hy = OX + 940, OX + 1360, LEDGE
    d.rectangle([hx0, hy - 300, hx1, hy], fill=(66, 54, 48), outline=(100, 86, 76), width=3)
    d.polygon([(hx0 - 30, hy - 300), ((hx0 + hx1) / 2, hy - 470), (hx1 + 30, hy - 300)], fill=(90, 50, 44))
    d.rectangle([hx1 - 90, hy - 440, hx1 - 50, hy - 360], fill=(80, 60, 54))
    return img
BG = make_bg()

# ---------------------------------------------------------------- l'omino nel tempo
def man(t):
    """(x, y, rot, kind, arms, legs, sit, k)"""
    k = 0.6
    if t < T["cima"]:
        q = t / T["cima"]; x = STAIR0[0] + (STAIR1[0] - STAIR0[0]) * q; y = STAIR0[1] + (STAIR1[1] - STAIR0[1]) * q
        sw = math.sin(t * 13)
        return x, y - 6 * abs(sw), -6, "focus", (0.45 + 0.3 * sw, 0.45 - 0.3 * sw), 0.8 * sw, 0, k
    if t < T["porta"]:
        x = lin(t, T["cima"], T["porta"], STAIR1[0], DOOR_X - 70); sw = math.sin(t * 13)
        return x, LEDGE, 0, "big", (0.3, 0.3), 0.7 * sw, 0, k
    if t < T["socchiude"]:
        knock = max([0] + [max(0, 1 - abs(t - kt) / 0.12) for kt in (T["porta"] + 0.15, T["porta"] + 0.42, T["porta"] + 0.69)])
        return DOOR_X - 70, LEDGE, 0, "neutral", (0.1, 0.42 + 0.12 * knock), 0, 0, k
    if t < T["sbatte"]:
        return DOOR_X - 70, LEDGE, 0, "big", (0.35, 0.35), 0, 0, k
    tf = T["sbatte"] + 0.25
    if t < tf:                                                            # spinto indietro dalla porta
        q = ease((t - T["sbatte"]) / 0.25)
        return lin(q, 0, 1, DOOR_X - 70, STAIR1[0] - 20), LEDGE - 30 * math.sin(q * math.pi), -25 * q, "scared", (0.8, 0.8), 0, 0, k
    if t < T["terra"]:                                                    # caduta
        q = (t - tf) / (T["terra"] - tf)
        x = lin(q, 0, 1, STAIR1[0] - 20, OX + 650); y = LEDGE + (FLOOR - LEDGE) * q * q
        return x, y, -25 - 380 * q, "scared", (0.9, 0.9), 0.5 * math.sin(t * 20), 0, k
    if t < T["seduto"]:
        return OX + 650, FLOOR, -90, "tired", (0.1, 0.1), 0, 0, k
    if t < T["porta_dio"]:
        return OX + 650, FLOOR, 0, "tired", (0.1, 0.1), 0, 1.0, k
    if t < T["alzato"]:
        return OX + 650, FLOOR, 0, "worried", (0.1, 0.1), 0, 1.0, k
    if t < T["cammina"]:
        sit = 1 - ease((t - T["alzato"]) / 0.4); a = 0.85 * ease((t - T["alzato"] - 0.3) / 0.4)
        return OX + 650, FLOOR, 0, "big", (a, a), 0, sit, k
    q = ease((t - T["cammina"]) / 2.2)                                    # entra nel portale (si rimpicciolisce)
    return OX + 650 - 50 * q, FLOOR - 70 * q, 0, "smile", (0.7 - 0.3 * q, 0.7 - 0.3 * q), 0.6 * math.sin(t * 9) * (q < 1), 0, k * (1 - 0.35 * q)

# ---------------------------------------------------------------- portale
def gate_open(t): return ease((t - T["porta_dio"] - 0.5) / 1.1)
def gate_glow(t): return ease((t - T["porta_dio"]) / 0.5)

def draw_gate(d, lay, t):
    x0, y0, x1, y1 = GATE; cx = (x0 + x1) / 2; o = gate_open(t); g = gate_glow(t)
    ar = (x1 - x0) / 2
    # interno: luce e città d'oro
    if o > 0:
        ins = Image.new("RGB", (x1 - x0, y1 - y0), (0, 0, 0)); idr = ImageDraw.Draw(ins)
        h_ = y1 - y0
        for k in range(0, h_, 8):
            q = k / h_; c = (int(200 + 55 * q), int(120 + 80 * q), int(50 + 70 * q))
            idr.rectangle([0, k, x1 - x0, k + 8], fill=c)
        sx = (x1 - x0) / 2; sy = h_ * 0.55
        idr.ellipse([sx - 130, sy - 130, sx + 130, sy + 130], fill=(255, 250, 225))
        rg = random.Random(5)
        for j in range(16):                                               # torri della città di luce
            bx = j * (x1 - x0) / 16 + rg.uniform(-10, 10); bw = rg.uniform(30, 60); bh = rg.uniform(120, 420)
            idr.rectangle([bx, h_ - bh, bx + bw, h_], fill=(150, 88, 30))
            if j % 3 == 0: idr.polygon([(bx, h_ - bh), (bx + bw / 2, h_ - bh - 60), (bx + bw, h_ - bh)], fill=(150, 88, 30))
            for wy in range(int(h_ - bh + 20), h_ - 20, 34):
                idr.rectangle([bx + 8, wy, bx + 14, wy + 10], fill=(255, 245, 200))
        for j in range(10):
            gx = rg.uniform(0, x1 - x0); gy = h_ - rg.uniform(0, 40)
            idr.ellipse([gx - 40, gy - 14, gx + 40, gy + 14], fill=(255, 215, 90))       # mucchi d'oro
        mask = Image.new("L", ins.size, 0); md = ImageDraw.Draw(mask)
        half = ar * o
        md.rectangle([0, ar, 2 * ar, h_], fill=255); md.pieslice([0, 0, 2 * ar, 2 * ar], 180, 360, fill=255)
        md.rectangle([0, 0, ar - half, h_], fill=0); md.rectangle([ar + half, 0, 2 * ar, h_], fill=0)
        return ins, mask
    return None, None

def gate_frame(d, lay, t):
    x0, y0, x1, y1 = GATE; cx = (x0 + x1) / 2; o = gate_open(t); g = gate_glow(t); ar = (x1 - x0) / 2
    base = tuple(int(a + (b - a) * g) for a, b in zip((24, 21, 20), (90, 70, 40)))
    d.rectangle([x0 - 60, y0 + ar - 20, x0, y1], fill=base); d.rectangle([x1, y0 + ar - 20, x1 + 60, y1], fill=base)
    d.arc([x0 - 60, y0 - 60, x1 + 60, y0 + 2 * ar + 60], 180, 360, fill=base, width=60)
    # ante: si aprono verso l'esterno (si stringono)
    lw = ar * (1 - o)
    leaf = tuple(int(a + (b - a) * g) for a, b in zip((20, 18, 18), (70, 52, 30)))
    if lw > 2:
        d.rectangle([x0, y0 + ar, x0 + lw, y1], fill=leaf, outline=(40 + int(80 * g), 34 + int(60 * g), 30))
        d.rectangle([x1 - lw, y0 + ar, x1, y1], fill=leaf, outline=(40 + int(80 * g), 34 + int(60 * g), 30))
        d.pieslice([x0, y0, x1, y0 + 2 * ar], 180, 180 + 90 * (1 - o), fill=leaf)
        d.pieslice([x0, y0, x1, y0 + 2 * ar], 360 - 90 * (1 - o), 360, fill=leaf)
        for k in range(1, 4):
            d.line([(x0 + lw * k / 4, y0 + ar + 20), (x0 + lw * k / 4, y1 - 20)], fill=(30 + int(70 * g), 26 + int(50 * g), 22), width=4)
            d.line([(x1 - lw * k / 4, y0 + ar + 20), (x1 - lw * k / 4, y1 - 20)], fill=(30 + int(70 * g), 26 + int(50 * g), 22), width=4)
    if g > 0 and o < 0.3:                                                 # luce dalle fessure
        ld = ImageDraw.Draw(lay); w_ = int(6 + 30 * o)
        ld.line([(cx, y0 + 20), (cx, y1)], fill=tuple(int(c * g) for c in GOLD), width=w_)
        ld.line([(x0, y1 - 4), (x1, y1 - 4)], fill=tuple(int(c * g * 0.7) for c in GOLD), width=8)
    if t >= T["porta_dio"] + 0.9:                                         # scritta sopra il portale
        a = ease((t - T["porta_dio"] - 0.9) / 0.5); fnt = mc.font(110, mc.INTER); s = "GOD'S PLAN"
        d.text((cx - mc.text_w(s, fnt) / 2, y0 - 220), s, font=fnt, fill=tuple(int(c * a) for c in (255, 214, 130)))
        ImageDraw.Draw(lay).text((cx - mc.text_w(s, fnt) / 2, y0 - 220), s, font=fnt, fill=tuple(int(c * a * 0.5) for c in GOLD))

# ---------------------------------------------------------------- scena
def world(t):
    img = BG.copy(); d = ImageDraw.Draw(img)
    lay = Image.new("RGB", (WW, WH), (0, 0, 0)); ld = ImageDraw.Draw(lay)
    # casa: finestra accesa finché la porta non sbatte, cartello
    lit = 1.0 if t < T["sbatte"] else max(0.0, 1 - (t - T["sbatte"]) / 0.15)
    wx0, wy0 = OX + 1180, LEDGE - 230
    d.rectangle([wx0, wy0, wx0 + 110, wy0 + 100], fill=tuple(int(30 + (b - 30) * lit) for b in (255, 200, 110)), outline=(100, 86, 76), width=4)
    if lit > 0: ld.rectangle([wx0, wy0, wx0 + 110, wy0 + 100], fill=tuple(int(c * 0.6 * lit) for c in GOLD))
    d.line([(wx0 + 55, wy0), (wx0 + 55, wy0 + 100)], fill=(100, 86, 76), width=4)
    fnt = mc.font(40, mc.INTER); s = "YOUR PLAN"
    d.rounded_rectangle([DOOR_X - 40, LEDGE - 330, DOOR_X + 230, LEDGE - 270], radius=8, fill=(40, 34, 30), outline=(200, 160, 90), width=3)
    d.text((DOOR_X + 95 - mc.text_w(s, fnt) / 2, LEDGE - 324), s, font=fnt, fill=(255, 210, 130))
    # porta: si socchiude con la luce, poi sbatte
    crack = 0.0
    if T["socchiude"] <= t < T["sbatte"]: crack = ease((t - T["socchiude"]) / 0.3)
    dw = 140 * (1 - 0.35 * crack)
    if crack > 0:
        d.rectangle([DOOR_X, LEDGE - 250, DOOR_X + 140, LEDGE], fill=(255, 220, 150))
        ld.polygon([(DOOR_X + dw, LEDGE - 250), (DOOR_X + 140, LEDGE - 250), (DOOR_X - 60, LEDGE), (DOOR_X + dw, LEDGE)], fill=tuple(int(c * 0.5 * crack) for c in GOLD))
    d.rectangle([DOOR_X, LEDGE - 250, DOOR_X + dw, LEDGE], fill=(110, 72, 46), outline=(150, 110, 70), width=4)
    d.ellipse([DOOR_X + dw - 30, LEDGE - 130, DOOR_X + dw - 16, LEDGE - 116], fill=(220, 180, 90))
    # portale nel buio (appena visibile)
    ins, mask = draw_gate(d, lay, t)
    if ins is not None:
        img.paste(ins, (GATE[0], GATE[1]), mask)
        glow_ins = ins.point(lambda v: int(v * 0.28)); lay.paste(glow_ins, (GATE[0], GATE[1]), mask)
        o = gate_open(t); cx = (GATE[0] + GATE[2]) / 2
        for j in range(9):                                               # raggi di luce sul pavimento
            a = -0.9 + j * 0.225; L = 1400 * o
            p1 = (cx + math.sin(a) * L, FLOOR + 160 * o); w_ = 70 * o
            ld.polygon([(cx - 40 * o, FLOOR - 200), (cx + 40 * o, FLOOR - 200), (p1[0] + w_, p1[1]), (p1[0] - w_, p1[1])], fill=(int(70 * o), int(50 * o), int(20 * o)))
        rg = random.Random(int(t * 3) % 1000)
        for j in range(60):                                              # polvere d'oro che sale
            r_ = random.Random(j); px = cx + r_.uniform(-700, 700); ph = (t * r_.uniform(0.05, 0.15) + r_.random()) % 1
            py = FLOOR - ph * 1500; s_ = r_.uniform(2, 5) * o
            d.ellipse([px - s_, py - s_, px + s_, py + s_], fill=(255, 220, 140)); ld.ellipse([px - s_, py - s_, px + s_, py + s_], fill=(200, 150, 60))
    gate_frame(d, lay, t)
    # l'omino (con scia durante la caduta)
    x, y, rot, kind, arms, legs, sit, k = man(t)
    if T["sbatte"] + 0.25 < t < T["terra"]:
        for j, dt in enumerate((0.09, 0.06, 0.03)):
            xx, yy, rr, *_ = man(t - dt); c = int(60 + 40 * j)
            A.figure(d, V1, xx, yy, "scared", (c, c, c), rot=rr, arms=(0.9, 0.9), k=k)
    sil = ease((t - T["porta_dio"] - 0.6) / 0.6)                          # controluce davanti al portale
    col = tuple(int(245 + (12 - 245) * sil) for _ in range(3))
    A.figure(d, V1, x, y, kind, col, rot=rot, arms=arms, legs=legs, sit=sit, k=k)
    if T["terra"] <= t < T["terra"] + 0.6:                               # polvere dell'atterraggio
        q = (t - T["terra"]) / 0.6
        for j in range(12):
            a = math.pi * j / 11; r_ = 40 + 160 * q
            px = x + math.cos(a) * r_ * 1.6; py = FLOOR - math.sin(a) * r_ * 0.4; s_ = 14 * (1 - q)
            d.ellipse([px - s_, py - s_, px + s_, py + s_], fill=(90, 80, 70))
    return img, lay

def camera(t):
    x, y, *_ = man(t)
    if t < T["cima"]: return (0.92 + 0.03 * t / T["cima"], OX + 760, 1140)            # campo largo: lui e il suo obiettivo
    if t < T["sbatte"] + 0.25:
        a = (0.95, OX + 760, 1140); b = (1.15, DOOR_X - 20, LEDGE - 60); q = ease((t - T["cima"]) / 0.6)
        return tuple(p + (r - p) * q for p, r in zip(a, b))
    if t < T["terra"] + 0.3:
        q = ease((t - T["sbatte"] - 0.25) / 0.35); a = (1.15, DOOR_X - 20, LEDGE - 60); b = (1.0, x + 80, min(y, FLOOR) - 120)
        return tuple(p + (r - p) * q for p, r in zip(a, b))
    tl = [(T["terra"] + 0.3, 1.0, OX + 730, FLOOR - 120), (T["terra"] + 1.0, 1.2, OX + 650, FLOOR - 200), (T["porta_dio"], 1.2, OX + 650, FLOOR - 200),
          (T["porta_dio"] + 1.4, 0.72, OX + 600, 2600), (T["zoom"], 0.72, OX + 600, 2600), (T["zoom"] + 2.0, 0.5, 1000, 2150), (DUR, 0.49, 1000, 2150)]
    return tuple(keys(t, [(r[0], r[i + 1]) for r in tl]) for i in range(3))

def to_screen(p, cam):
    z, cx, cy = cam; return ((p[0] - cx) * z + 540, (p[1] - cy) * z + 960)

def frame(t):
    cam = camera(t); z, cx, cy = cam
    wimg, lay = world(t)
    aff = (1 / z, 0, cx - 540 / z, 0, 1 / z, cy - 960 / z)
    img = wimg.transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR, fillcolor=(0, 0, 0))
    lay = lay.transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR, fillcolor=(0, 0, 0))
    img = mc.glow(img, lay, radius=30, strength=1.25)
    if T["porta_dio"] + 0.4 <= t < T["porta_dio"] + 0.7:               # lampo quando il portale si apre
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 230, 180)), 0.35 * (1 - (t - T["porta_dio"] - 0.4) / 0.3))
    sh = 0
    for s0, amp in ((T["sbatte"], 16), (T["terra"], 22), (T["porta_dio"], 8)):
        dur = 0.3 if s0 != T["porta_dio"] else 1.0
        if 0 <= t - s0 < dur: sh = amp * math.sin(t * 80) * (1 - (t - s0) / dur)
    if sh: img = Image.fromarray(np.roll(np.asarray(img), int(sh), axis=1))
    d = ImageDraw.Draw(img)
    grad = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(grad)
    for y in range(0, 420, 6): gd.rectangle([0, y, W, y + 6], fill=int(170 * (1 - y / 420)))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, grad); d = ImageDraw.Draw(img)
    for s_, a0, b0 in C["fumetti"]:
        if a0 <= t < b0:
            x, y, *_ = man(t); P = to_screen((x, y - 290), cam)
            al = ease((t - a0) / 0.08) * (1 - ease((t - b0 + 0.08) / 0.08))
            mc.bubble(d, min(max(P[0], 200), W - 200), P[1], s_, size=30, alpha=al)
    A.caption(d, C["testi"], t, DUR, y=170, size=62)
    if t >= T["domanda_t"]:
        bg = Image.new("L", (W, H), 0); ImageDraw.Draw(bg).rectangle([0, 1590, W, 1830], fill=int(200 * ease((t - T["domanda_t"]) / 0.3)))
        img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, bg); d = ImageDraw.Draw(img)
        A.question(d, C["domanda"][0], t, T["domanda_t"], 1605, 64)
        A.question(d, C["domanda"][1], t, T["domanda_t"], 1685, 64)
        fnt = mc.font(38, mc.INTER); s = C["domanda2"]; a = ease((t - T["domanda_t"] - 0.5) / 0.3)
        d.text(((W - mc.text_w(s, fnt)) / 2, 1772), s, font=fnt, fill=tuple(int(c * a) for c in WHITE))
    fnt = mc.font(28, mc.INTER); s = "@mentality.toons"
    d.text(((W - mc.text_w(s, fnt)) / 2, 1862), s, font=fnt, fill=(130, 130, 140))
    return img

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    ev = [(0.0, mc.s_hum(DUR, 0.03))]
    for k in range(int(T["cima"] / 0.16)): ev.append((k * 0.16, mc.s_tok(240, 0.05, 0.25)))
    for s, a, b in C["testi"]: ev.append((a, mc.s_pop(0.2, 800)))
    for s, a, b in C["fumetti"]: ev.append((a, mc.s_pop(0.2, 650)))
    for kt in (0.15, 0.42, 0.69): ev.append((T["porta"] + kt, mc.s_thud(0.7, 160)))
    ev += [(T["socchiude"], mc.s_whoosh(0.4, 0.2)), (T["socchiude"], mc.s_chime(0.25, 1320)),
           (T["sbatte"], mc.s_thud(1.0, 70)), (T["sbatte"] + 0.01, mc.s_crack(0.9)),
           (T["sbatte"] + 0.25, mc.s_whoosh(T["terra"] - T["sbatte"], 0.5, False)), (T["terra"], mc.s_thud(1.0, 50)), (T["terra"] + 0.02, mc.s_crack(0.5)),
           (T["porta_dio"], mc.s_hum(1.2, 0.25, 40)), (T["porta_dio"] + 0.4, mc.s_rise(3.0, 0.5, 260, 520)), (T["porta_dio"] + 0.5, mc.s_chime(0.4, 990)),
           (T["porta_dio"] + 0.9, mc.s_chime(0.35, 1320)), (T["zoom"], mc.s_rise(2.6, 0.35, 330, 660)), (T["domanda_t"], mc.s_chime(0.3, 660))]
    A.finish(OUT, DUR, frame, ev)

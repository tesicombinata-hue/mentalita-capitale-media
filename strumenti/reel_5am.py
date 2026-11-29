#!/usr/bin/env python3
"""Reel in inglese "5:00 AM. Same alarm. 4 people." – 29/11.

Quattro camere (griglia 2x2), la sveglia suona dal frame 0 in tutte.
- MOTIVATION salta giù dal letto il giorno 1, poi snooze, il giorno 10 distrugge la sveglia e dorme.
- EGO non si alza mai: selfie "#5AMCLUB" dal letto, i like salgono mentre dorme.
- OBSESSION non ha mai dormito: caffè che si accumulano, il giorno 60 crolla sulla scrivania.
- DISCIPLINE si alza, flessioni ogni giorno: calendario con le X, libri, pianta che cresce.
Giorno 90: Discipline si sveglia prima della sveglia (4:59) e nella sua finestra sorge il sole.
Finale: le sveglie degli altri suonano di nuovo (loop con il frame 0). Domanda: "Which room is yours?".
Uso: python3 reel_5am.py contenuto.json uscita.mp4 [secondo -> png]
"""
import json, math, sys, os, random
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import motore_mc as mc
import motore_arch as A
from motore_arch import W, H, WHITE, BLUE, RED, ease, lin, keys

C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
DUR = C["durata"]; T = C["tempi"]; NAMES = C["nomi"]
V1 = A.V(1, 540, 960)                                   # identità: disegno direttamente in coordinate mondo
ROOMS = [(30, 530), (550, 530), (30, 1090), (550, 1090)]  # MOTIVATION, EGO, OBSESSION, DISCIPLINE
RW, RH = 500, 540
WALL = [(26, 24, 34), (30, 24, 30), (22, 26, 32), (20, 26, 36)]
BLANKET = [(150, 70, 60), (120, 90, 150), (90, 90, 100), (50, 100, 170)]
DAYK = [(T["ff0"], 1), (T["g10"], 10), (T["g30"], 30), (T["g60"], 60), (T["g90"], 90)]
STARS = [[(random.Random(i * 31 + j).uniform(8, 162), random.Random(i * 17 + j * 3).uniform(8, 140)) for j in range(9)] for i in range(4)]

def dayf(t):
    if t < DAYK[0][0]: return 1.0
    for (a, va), (b, vb) in zip(DAYK, DAYK[1:]):
        if a <= t < b: return va + (vb - va) * (t - a) / (b - a)
    return 90.0
def day(t): return int(dayf(t))
def frac(t): return dayf(t) - day(t)

# ---------------------------------------------------------------- sveglie
def ringing(i, t):
    dd, f = day(t), frac(t)
    if t < T["ff0"]: return t < (0.45, 0.6, 1.9, 0.7)[i]
    if t < T["g90"]:
        if dd > 30: return False
        if i == 0: return dd < 10 and f < 0.25
        if i == 3: return f < 0.12
        return f < 0.3
    if t >= T["loop"]: return i in (1, 2)
    return False

def clock(d, x, y, t, ring, broken=False, smash=0.0, digits=None):
    """Sveglia digitale con base in (x, y) (centro in basso)."""
    sh = 3 * math.sin(t * 85) if ring else 0
    if broken:
        d.polygon([(x - 26, y), (x - 20, y - 12), (x + 4, y - 9), (x + 24, y - 15), (x + 27, y)], fill=(60, 60, 66), outline=(110, 110, 118))
        if int(t * 3) % 4 == 0: d.text((x - 12, y - 30), "--", font=mc.font(16), fill=(120, 30, 30))
        return
    sq = 1 - 0.5 * smash
    top = y - 30 * sq
    if ring:
        g = 40 + int(30 * (0.5 + 0.5 * math.sin(t * 40)))
        d.ellipse([x - 60 + sh, top - 30, x + 60 + sh, y + 20], fill=(g, 12, 14))
        for side in (-1, 1):
            for k in (0, 1):
                r = 34 + 10 * k
                d.arc([x + sh - r, top - 2 - r * 0.6 + 14, x + sh + r, top + r * 0.6 + 14], 200 if side < 0 else -20, 250 if side < 0 else 30, fill=(230, 80, 70), width=3)
    d.rounded_rectangle([x - 26 + sh, top, x + 26 + sh, y], radius=6, fill=(34, 34, 40), outline=(120, 120, 130), width=2)
    s = digits or ("4:59" if T["g90"] <= t < T["sveglio"] else "5:00")
    if not (ring and int(t * 6) % 2): d.text((x - 19 + sh, top + 5 * sq), s, font=mc.font(int(16 * sq) + 1), fill=(255, 70, 60))

# ---------------------------------------------------------------- pezzi d'arredo
def window(d, i, ox, oy, t):
    x0, y0, x1, y1 = ox + 300, oy + 70, ox + 470, oy + 220
    sun = ease((t - T["sveglio"]) / 1.8) if i == 3 else 0.0
    top = tuple(int(a + (b - a) * sun) for a, b in zip((10, 14, 34), (90, 110, 170)))
    bot = tuple(int(a + (b - a) * sun) for a, b in zip((22, 26, 54), (255, 170, 90)))
    for k in range(15):
        c = tuple(int(a + (b - a) * k / 14) for a, b in zip(top, bot))
        d.rectangle([x0, y0 + k * 10, x1, y0 + k * 10 + 10], fill=c)
    if sun < 0.6:
        for j, (sx, sy) in enumerate(STARS[i]):
            tw = 0.5 + 0.5 * math.sin(t * 3 + j * 2.1 + i)
            c = int((90 + 120 * tw) * (1 - sun / 0.6))
            d.ellipse([x0 + sx - 1.5, y0 + sy - 1.5, x0 + sx + 1.5, y0 + sy + 1.5], fill=(c, c, c))
        d.ellipse([x0 + 118, y0 + 18, x0 + 146, y0 + 46], fill=(int(220 * (1 - sun)), int(220 * (1 - sun)), int(200 * (1 - sun))))
    if sun > 0:
        r = 34; cy = y1 + 20 - 70 * sun
        d.ellipse([x0 + 85 - r, cy - r, x0 + 85 + r, cy + r], fill=(255, 220, 140))
        d.rectangle([x0, y1 - 2, x1, y1 + 40], fill=WALL[3])               # il sole sorge dal bordo
        # luce che entra in camera
        lay = Image.new("L", (W, H), 0); ImageDraw.Draw(lay).polygon([(x0, y1), (x1, y1), (x1 - 40, oy + 450), (x0 - 160, oy + 450)], fill=int(60 * sun))
        return lay
    for k in (1,):
        d.line([(x0 + 85, y0), (x0 + 85, y1)], fill=(70, 70, 82), width=4)
        d.line([(x0, y0 + 75), (x1, y0 + 75)], fill=(70, 70, 82), width=4)
    d.rectangle([x0, y0, x1, y1], outline=(90, 90, 104), width=5)
    d.rectangle([x0 - 10, y1, x1 + 10, y1 + 8], fill=(80, 80, 92))
    return None

def bed(d, i, ox, oy, made=False):
    fl = oy + 450
    d.rectangle([ox + 22, oy + 300, ox + 42, fl], fill=(70, 52, 44))                 # testiera
    d.rectangle([ox + 30, oy + 388, ox + 278, oy + 412], fill=(82, 62, 50))           # telaio
    for lx in (ox + 34, ox + 266): d.rectangle([lx, oy + 412, lx + 10, fl], fill=(70, 52, 44))
    d.rounded_rectangle([ox + 42, oy + 366, ox + 278, oy + 392], radius=8, fill=(200, 200, 208))
    d.ellipse([ox + 48, oy + 344, ox + 118, oy + 374], fill=(225, 225, 232), outline=(170, 170, 180))
    if made: blanket(d, i, ox, oy, x0=ox + 120)

def blanket(d, i, ox, oy, x0=None, lift=0):
    x0 = x0 or ox + 112
    d.rounded_rectangle([x0, oy + 348 - lift, ox + 284, oy + 398], radius=12, fill=BLANKET[i])
    c2 = tuple(min(255, c + 25) for c in BLANKET[i])
    for k in range(3): d.line([(x0 + 30 + k * 50, oy + 352 - lift), (x0 + 22 + k * 50, oy + 395)], fill=c2, width=3)

def nightstand(d, ox, oy):
    d.rectangle([ox + 286, oy + 380, ox + 344, oy + 450], fill=(64, 48, 40), outline=(92, 72, 58))
    d.line([(ox + 290, oy + 414), (ox + 340, oy + 414)], fill=(92, 72, 58), width=2)
    d.ellipse([ox + 311, oy + 395, ox + 319, oy + 403], fill=(150, 130, 100))

def lying(d, ox, oy, kind, i, lift=0):
    head = A.figure(d, V1, ox + 225, oy + 368 - lift, kind, BLUE if i == 3 else WHITE, rot=-90, k=0.42)
    return head

def zzz(d, x, y, t, seed=0):
    for k in range(3):
        ph = (t * 0.6 + k / 3 + seed) % 1
        s = mc.font(int(16 + 14 * ph), mc.INTER); c = int(200 * (1 - ph))
        d.text((x + 20 * ph + 8 * math.sin(ph * 6), y - 70 * ph), "z", font=s, fill=(c, c, c + 20))

def heart(d, x, y, r, col):
    d.ellipse([x - r, y - r, x, y]); d.ellipse([x - r, y - r, x, y], fill=col); d.ellipse([x, y - r, x + r, y], fill=col)
    d.polygon([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], fill=col)

def fmt(n):
    return f"{n / 1000:.1f}K" if n >= 1000 else str(int(n))

# ---------------------------------------------------------------- le quattro stanze
def motivation(d, t, ox, oy):
    dd, f = day(t), frac(t); fl = oy + 450
    # poster che si stacca al giorno 10
    tilt = 0 if t < T["g10"] else 28 * ease((t - T["g10"]) / 0.35)
    p = Image.new("RGBA", (130, 150), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
    pd.rectangle([0, 0, 129, 149], fill=(200, 60, 50), outline=(240, 240, 240), width=3)
    fnt = mc.font(26, mc.INTER)
    for k, w in enumerate(("NEVER", "GIVE", "UP")): pd.text(((130 - mc.text_w(w, fnt)) / 2, 18 + k * 38), w, font=fnt, fill=WHITE)
    p = p.rotate(-tilt, expand=True, resample=Image.BICUBIC)
    return ("poster", p, (ox + 110, oy + 80 + int(tilt * 1.4)))

def draw_motivation(img, d, t, ox, oy):
    dd, f = day(t), frac(t); fl = oy + 450
    _, p, pos = motivation(d, t, ox, oy); img.paste(p, pos, p)
    bed(d, 0, ox, oy); nightstand(d, ox, oy)
    d.ellipse([ox + 360, oy + 438, ox + 400, oy + 452], fill=(230, 230, 236)); d.ellipse([ox + 395, oy + 440, ox + 432, oy + 452], fill=(230, 230, 236))  # scarpe nuove
    smash = 0.0 if t < T["g10"] else ease((t - T["g10"]) / 0.12)
    broken = t >= T["g10"] + 0.12
    clock(d, ox + 315, oy + 380, t, ringing(0, t) and not broken, broken=broken, smash=smash)
    up = (t < T["ff0"] and t >= 0.45) or (T["ff0"] <= t and dd < 4)
    if up:
        jt = t - 0.45
        jump = abs(math.sin(jt * 7)) * 30 * (1 if dd < 3 else 0.4)
        if t < 0.75: jump = 90 * math.sin(min(1, (t - 0.45) / 0.3) * math.pi)
        aa = 0.5 + 0.45 * math.sin(jt * 14)
        kind = "big" if dd < 3 else "tired"
        A.figure(d, V1, ox + 200, fl - jump, kind, WHITE, arms=(aa, aa), legs=0.6 * math.sin(jt * 14), k=0.5)
        blanket(d, 0, ox, oy, x0=ox + 170, lift=-14)
        return
    asleep = t >= T["g10"] + 0.4 or (T["ff0"] <= t and dd >= 10)
    lying(d, ox, oy, "sleep" if (asleep or f > 0.4) else "tired", 0)
    blanket(d, 0, ox, oy)
    sh = (ox + 106, oy + 366)
    hand = None
    if T["ff0"] <= t < T["g10"] - 0.3 and 4 <= dd and 0.18 < f < 0.42: hand = (ox + 305, oy + 348)        # snooze
    if T["g10"] - 0.3 <= t < T["g10"]: hand = (ox + 240, oy + 230 + 30 * ease((t - T["g10"] + 0.3) / 0.3))  # carica
    if T["g10"] <= t < T["g10"] + 0.35: hand = (ox + 312, oy + 356)                                       # colpo
    if hand:
        d.line([sh, hand], fill=WHITE, width=7); d.ellipse([hand[0] - 9, hand[1] - 9, hand[0] + 9, hand[1] + 9], fill=WHITE)
    if T["g10"] <= t < T["g10"] + 0.8:                                                                     # schegge
        k = t - T["g10"]; rng = random.Random(5)
        for j in range(14):
            a = rng.uniform(-3.0, -0.1); sp = rng.uniform(150, 380)
            px, py = ox + 315 + math.cos(a) * sp * k, oy + 365 + math.sin(a) * sp * k + 700 * k * k
            if py < fl: d.rectangle([px - 4, py - 3, px + 4, py + 3], fill=(150, 150, 160) if j % 3 else (255, 70, 60))
    if asleep: zzz(d, ox + 80, oy + 330, t)

def draw_ego(img, d, t, ox, oy):
    dd, f = day(t), frac(t)
    bed(d, 1, ox, oy); nightstand(d, ox, oy)
    d.ellipse([ox + 395, oy + 410, ox + 440, oy + 452], outline=(200, 200, 210), width=5)      # ring light
    d.line([(ox + 417, oy + 452), (ox + 417, oy + 470)], fill=(150, 150, 160), width=3)
    clock(d, ox + 315, oy + 380, t, t < T["ff0"] and ringing(1, t))
    posting = (0.55 <= t < 3.0) or (T["ff0"] <= t < T["g30"] and f < 0.4) or t >= T["loop"]
    kind = "smug" if posting and t < T["g90"] else "sleep"
    head = lying(d, ox, oy, kind, 1)
    blanket(d, 1, ox, oy)
    sh = (ox + 106, oy + 366)
    if posting:
        ph = (head[0] + 18, head[1] - 62)
        if t >= T["loop"]: ph = (head[0] + 18 + 2 * math.sin(t * 80), head[1] - 62)
        d.line([sh, ph], fill=WHITE, width=7)
        g = Image.new("L", (W, H), 0)
        d.rounded_rectangle([ph[0] - 13, ph[1] - 22, ph[0] + 13, ph[1] + 22], radius=4, fill=(30, 30, 36), outline=(200, 200, 210), width=2)
        if t >= T["loop"]:
            d.rounded_rectangle([ph[0] - 10, ph[1] - 19, ph[0] + 10, ph[1] + 19], radius=3, fill=(220, 60, 50) if int(t * 6) % 2 else (90, 30, 30))
        fl_t = 1.5 if t < T["ff0"] else None
        if fl_t is not None and 0 <= t - fl_t < 0.18:
            a = 1 - (t - fl_t) / 0.18; r = 40 + 500 * (t - fl_t)
            d.ellipse([ph[0] - r, ph[1] - r, ph[0] + r, ph[1] + r], fill=tuple(int(255 * a) for _ in range(3)))
        if T["ff0"] <= t < T["g30"] and f < 0.1:
            d.ellipse([ph[0] - 40, ph[1] - 40, ph[0] + 40, ph[1] + 40], fill=(200, 200, 200))
    else:
        d.rounded_rectangle([ox + 128, oy + 340, ox + 158, oy + 352], radius=3, fill=(30, 30, 36), outline=(170, 170, 180))
        zzz(d, ox + 80, oy + 330, t, 0.4)
    # il post: like che salgono anche mentre dorme
    if t >= 1.75:
        a = ease((t - 1.75) / 0.25)
        likes = lin(t, 1.8, T["ff0"], 0, 23) if t < T["ff0"] else 18 * dayf(t) ** 1.75
        x0, y0 = ox + 70, oy + 70
        d.rounded_rectangle([x0, y0, x0 + 200, y0 + 205], radius=14, fill=tuple(int(c * a) for c in (240, 240, 244)))
        d.rectangle([x0 + 10, y0 + 10, x0 + 190, y0 + 120], fill=tuple(int(c * a) for c in (40, 40, 50)))
        hx = x0 + 100
        d.ellipse([hx - 16, y0 + 40, hx + 16, y0 + 72], fill=tuple(int(c * a) for c in (210, 210, 215)))       # selfie
        d.rectangle([hx - 30, y0 + 76, hx + 30, y0 + 120], fill=tuple(int(c * a) for c in (210, 210, 215)))
        d.text((x0 + 14, y0 + 128), "#5AMCLUB", font=mc.font(24, mc.INTER), fill=tuple(int(c * a) for c in (20, 20, 26)))
        pop = 1 + 0.25 * max(0, 1 - ((t * 9) % 1) * 3) if T["ff0"] <= t < T["g90"] else 1
        heart(d, x0 + 28, y0 + 175, int(12 * pop), tuple(int(c * a) for c in (230, 50, 70)))
        d.text((x0 + 50, y0 + 160), fmt(likes), font=mc.font(int(26 * min(pop, 1.1)), mc.INTER), fill=tuple(int(c * a) for c in (20, 20, 26)))

def draw_obsession(img, d, t, ox, oy):
    dd, f = day(t), frac(t); fl = oy + 450
    # post-it che si moltiplicano sul muro
    n_post = 2 if t < T["ff0"] else min(22, 2 + dd // 3)
    for j in range(n_post):
        rg = random.Random(j * 13); px = ox + 70 + rg.uniform(0, 180); py = oy + 70 + rg.uniform(0, 150)
        col = [(240, 220, 90), (240, 150, 170), (140, 210, 240)][j % 3]
        d.polygon([(px, py), (px + 34, py + 3), (px + 32, py + 36), (px - 2, py + 33)], fill=col)
        d.line([(px + 5, py + 12), (px + 26, py + 13)], fill=(60, 60, 60), width=2)
    bed(d, 2, ox, oy, made=True)
    crash = ease((t - T["g60"]) / 0.3) if t >= T["g60"] else 0.0
    sway = (4 * math.sin(t * 8) if dd > 40 and t >= T["ff0"] else 0)
    # bagliore dello schermo sul muro
    if t < T["g60"]:
        d.ellipse([ox + 310, oy + 250, ox + 420, oy + 350], fill=(26, 36, 56))
    if t < T["g60"]:
        kind = "focus" if dd < 20 or t < T["ff0"] else ("tired" if dd < 45 else "strain")
        aa = 0.32 + 0.05 * math.sin(t * 30)
        A.figure(d, V1, ox + 420, fl, kind, WHITE, arms=(aa, 0.25 - 0.05 * math.sin(t * 30)), sit=1.0, k=0.55, sway=sway)
    else:
        A.figure(d, V1, ox + 420 - 30 * crash, fl + 18 * crash, "sleep", WHITE, rot=-26 * crash, arms=(0.1, 0.1), sit=1.0, k=0.55)
        if crash >= 1: zzz(d, ox + 330, oy + 290, t, 0.7)
    d.rectangle([ox + 285, oy + 372, ox + 488, oy + 384], fill=(84, 66, 54))                    # scrivania
    for lx in (ox + 292, ox + 474): d.rectangle([lx, oy + 384, lx + 10, fl], fill=(70, 52, 44))
    clock(d, ox + 308, oy + 372, t, ringing(2, t))
    lid = (ox + 336, oy + 326, ox + 392, oy + 372)
    d.rounded_rectangle(lid, radius=4, fill=(60, 60, 68), outline=(130, 130, 140), width=2)
    d.ellipse([ox + 358, oy + 343, ox + 370, oy + 355], fill=(150, 150, 160))
    # caffè (piramide accanto a lui)
    n = min(10, 1 + dd // 5) if t >= T["ff0"] else 1
    rows = [4, 3, 2, 1]
    if crash < 1:
        k = 0
        for row, cnt in enumerate(rows):
            for c in range(cnt):
                if k >= n: break
                cx = ox + 446 + c * 13 + row * 6.5; cy = oy + 372 - row * 22
                if crash > 0: cx += crash * (row * 26 + c * 5); cy += crash * row * 22
                d.rectangle([cx - 6, cy - 19, cx + 6, cy], fill=(235, 235, 240), outline=(140, 120, 100))
                k += 1
    else:
        d.ellipse([ox + 400, oy + 368, ox + 490, oy + 378], fill=(90, 55, 30))
        for c in range(min(n, 5)):
            cx = ox + 410 + c * 16
            d.rectangle([cx - 9, oy + 362, cx + 9, oy + 372], fill=(235, 235, 240), outline=(140, 120, 100))

def plank(d, fx, fy, t, k=0.5):
    h = 40 + 26 * (0.5 + 0.5 * math.sin(t * 9))
    L = 330 * k
    sh = (fx + L, fy - h); hip = (fx + L * 0.55, fy - h * 0.55)
    A.limb(d, V1, (fx, fy - 4), hip, 14 * k, BLUE); A.limb(d, V1, hip, sh, 20 * k, BLUE)
    el = (fx + L + 18, fy - h * 0.45)
    A.limb(d, V1, sh, el, 14 * k, BLUE); A.limb(d, V1, el, (fx + L + 2, fy - 2), 14 * k, BLUE)
    A.face(d, V1, (fx + L + 36 * k * 1.6, fy - h - 22), 36 * k, "focus", BLUE)

def draw_discipline(img, d, t, ox, oy):
    dd = day(t); fl = oy + 450
    if t < T["ff0"]: dd = 1
    # calendario con le X
    x0, y0 = ox + 70, oy + 72
    d.rectangle([x0, y0, x0 + 196, y0 + 186], fill=(230, 230, 236))
    d.rectangle([x0, y0, x0 + 196, y0 + 26], fill=(50, 110, 200))
    d.text((x0 + 10, y0 + 3), f"STREAK {dd}" if t >= 1.2 else "STREAK 0", font=mc.font(18), fill=WHITE)
    for j in range(90):
        cx, cy = x0 + 8 + (j % 10) * 18.2, y0 + 34 + (j // 10) * 16.6
        d.rectangle([cx, cy, cx + 14, cy + 12], outline=(190, 190, 198))
        if j < dd and (t >= 1.2):
            d.line([(cx + 2, cy + 2), (cx + 12, cy + 10)], fill=(40, 100, 210), width=2)
            d.line([(cx + 12, cy + 2), (cx + 2, cy + 10)], fill=(40, 100, 210), width=2)
    # mensola con i libri
    d.rectangle([ox + 296, oy + 252, ox + 476, oy + 258], fill=(110, 84, 64))
    nb = min(14, 1 + dd // 6)
    for b in range(nb):
        hb = 30 + (b * 7) % 14; col = [(180, 70, 60), (60, 120, 180), (200, 170, 80), (90, 150, 100), (150, 100, 170)][b % 5]
        d.rectangle([ox + 300 + b * 12, oy + 252 - hb, ox + 310 + b * 12, oy + 252], fill=col)
    # pianta
    ph = lin(dd, 1, 90, 12, 120)
    d.polygon([(ox + 440, fl), (ox + 476, fl), (ox + 482, fl - 34), (ox + 434, fl - 34)], fill=(170, 90, 60))
    d.line([(ox + 458, fl - 34), (ox + 458, fl - 34 - ph)], fill=(80, 150, 80), width=4)
    for l in range(int(ph / 18)):
        ly = fl - 44 - l * 18; s = 1 if l % 2 else -1
        d.ellipse([ox + 458 + (0 if s > 0 else -26), ly - 8, ox + 458 + (26 if s > 0 else 0), ly + 4], fill=(90, 175, 90))
    bed(d, 3, ox, oy); nightstand(d, ox, oy)
    d.rectangle([ox + 45, fl + 28, ox + 290, fl + 40], fill=(40, 70, 120))                    # tappetino
    clock(d, ox + 315, oy + 380, t, ringing(3, t))
    if t < 0.9:
        lying(d, ox, oy, "neutral" if t > 0.3 else "sleep", 3); blanket(d, 3, ox, oy)
        if 0.55 < t < 0.75: d.line([(ox + 106, oy + 366), (ox + 305, oy + 350)], fill=BLUE, width=7)
    elif t < 2.0:
        blanket(d, 3, ox, oy, x0=ox + 150)
        A.figure(d, V1, ox + 205, fl, "focus", BLUE, arms=(0.1, 0.1), sit=1 - ease((t - 1.3) / 0.4), k=0.5)
    elif t < T["g90"]:
        blanket(d, 3, ox, oy, x0=ox + 150)
        plank(d, ox + 55, fl + 30, t)
    else:
        blanket(d, 3, ox, oy, x0=ox + 150)
        tap = T["sveglio"] - 0.35
        arm = 0.42 * ease((t - tap + 0.3) / 0.3) * (1 - ease((t - tap - 0.25) / 0.3))
        sit = 1 - ease((t - T["sveglio"] - 0.5) / 0.6)
        kind = "focus" if t < T["sveglio"] + 0.8 else "smile"
        A.figure(d, V1, ox + 215, fl, kind, BLUE, arms=(0.1 + 0.4 * ease((t - T["sveglio"] - 1.6) / 0.5), 0.1 + arm), sit=sit, k=0.5)

DRAW = [draw_motivation, draw_ego, draw_obsession, draw_discipline]

def scene(t):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    light = None
    for i, (ox, oy) in enumerate(ROOMS):
        d.rectangle([ox, oy, ox + RW, oy + RH], fill=WALL[i])
        d.rectangle([ox, oy + 450, ox + RW, oy + RH], fill=(16, 15, 20)); d.line([(ox, oy + 450), (ox + RW, oy + 450)], fill=(60, 58, 70), width=3)
        lay = window(d, i, ox, oy, t)
        if lay is not None: light = lay
        DRAW[i](img, d, t, ox, oy)
        d.rectangle([ox, oy, ox + RW, oy + RH], outline=(70, 70, 82), width=4)
        A.label(d, V1, ox + 18 + mc.text_w(NAMES[i], mc.font(28)) / 2, oy + 14, NAMES[i], BLUE if i == 3 else (205, 205, 212))
    if light is not None:
        img = Image.composite(Image.new("RGB", (W, H), (255, 190, 110)), img, light)
    return img

# ---------------------------------------------------------------- camera e HUD
DX = (800, 1360)
def camera(t):
    tl = [(0, 1.06, 540, 1080), (0.5, 1.0, 540, 1080), (T["g90"] - 0.1, 1.0, 540, 1080), (T["g90"] + 0.5, 1.85, DX[0], DX[1]),
          (T["zoomout"], 1.85, DX[0], DX[1]), (T["zoomout"] + 0.7, 1.0, 540, 1080), (DUR, 1.02, 540, 1080)]
    return tuple(keys(t, [(r[0], r[i + 1]) for r in tl]) for i in range(3))

def to_screen(p, cam):
    z, cx, cy = cam; return ((p[0] - cx) * z + 540, (p[1] - cy) * z + 1080)

def counter(d, t):
    dd = day(t); pop = 1.0
    for k in range(1, 6):
        if day(t - k / 30) != dd: pop = 1 + 0.3 * (1 - (k - 1) / 5); break
    col = BLUE if dd == 90 else WHITE
    fnt = mc.font(int(96 * pop), mc.INTER); s = f"DAY {dd}"
    d.text(((W - mc.text_w(s, fnt)) / 2, 318 - (pop - 1) * 40), s, font=fnt, fill=col)
    y = 446; d.rounded_rectangle([190, y, 890, y + 12], radius=6, fill=(45, 45, 55))
    d.rounded_rectangle([190, y, 190 + 700 * dd / 90, y + 12], radius=6, fill=BLUE if dd < 90 else (255, 214, 140))

def frame(t):
    cam = camera(t); z, cx, cy = cam
    img = scene(t).transform((W, H), Image.AFFINE, (1 / z, 0, cx - 540 / z, 0, 1 / z, cy - 1080 / z), resample=Image.BILINEAR, fillcolor=(0, 0, 0))
    if t < 0.45 or (T["g10"] <= t < T["g10"] + 0.2) or (T["g60"] + 0.25 <= t < T["g60"] + 0.45) or t >= T["loop"]:
        img = Image.fromarray(np.roll(np.asarray(img), int(7 * math.sin(t * 90)), axis=1))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 470], fill=(0, 0, 0))
    for i, s, a0, b0 in C["fumetti"]:
        if a0 <= t < b0:
            ox, oy = ROOMS[i]; P = to_screen((ox + RW / 2, oy + 300), cam)
            al = ease((t - a0) / 0.08) * (1 - ease((t - b0 + 0.08) / 0.08))
            mc.bubble(d, min(max(P[0], 190), W - 190), P[1], s, size=26, alpha=al)
    A.caption(d, C["testi"], t, DUR, y=120, size=52)
    if t < T["domanda_t"] - 0.2 or True: counter(d, t)
    if t >= T["domanda_t"]:
        d.rectangle([0, 100, W, 300], fill=(0, 0, 0))
        A.question(d, C["domanda"], t, T["domanda_t"], 150, 62)
        A.question(d, C["domanda2"], t, T["domanda_t"] + 0.4, 232, 40)
    fnt = mc.font(28, mc.INTER); s = "@mentality.toons"
    d.text(((W - mc.text_w(s, fnt)) / 2, 1752), s, font=fnt, fill=(95, 95, 105))
    return img

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    ev = [(0.0, mc.s_hum(DUR, 0.03))]
    for k in range(8): ev.append((k * 0.12, mc.s_chime(0.22, 1900)))                         # sveglie del frame 0
    ev += [(0.45, mc.s_whoosh(0.35, 0.3)), (0.7, mc.s_click(0.5)), (1.5, mc.s_click(0.7))]
    for s, a, b in C["testi"]: ev.append((a, mc.s_pop(0.25, 800)))
    for dd in range(2, 91):
        tt = [x for x in np.arange(T["ff0"], T["g90"], 1 / 60) if day(x) >= dd]
        if tt: ev.append((float(tt[0]), mc.s_tok(420, 0.04, 0.1 if dd > 30 else 0.16)))
        if tt and dd <= 9: ev.append((float(tt[0]), mc.s_chime(0.12, 1900)))
    ev += [(T["g10"] - 0.3, mc.s_whoosh(0.3, 0.3)), (T["g10"], mc.s_thud(0.9, 70)), (T["g10"] + 0.02, mc.s_crack(0.9))]
    ev += [(T["g60"] + 0.25, mc.s_thud(0.9, 55)), (T["g60"] + 0.3, mc.s_crack(0.4))]
    ev += [(T["g90"] - 0.1, mc.s_whoosh(0.6, 0.35)), (T["sveglio"] - 0.1, mc.s_click(0.8)), (T["sveglio"] + 0.2, mc.s_rise(2.4, 0.4))]
    ev += [(T["zoomout"], mc.s_whoosh(0.6, 0.3, False)), (T["domanda_t"], mc.s_chime(0.35, 660))]
    for k in range(int((DUR - T["loop"]) / 0.12)): ev.append((T["loop"] + k * 0.12, mc.s_chime(0.22, 1900)))
    for i, s, a, b in C["fumetti"]: ev.append((a, mc.s_pop(0.2, 650)))
    A.finish(OUT, DUR, frame, ev)

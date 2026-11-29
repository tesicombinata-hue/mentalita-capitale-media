#!/usr/bin/env python3
"""Reel in inglese "5:00 AM. Same alarm. 4 people." – v2 29/11.

Apertura: le 4 camere insieme, sveglie che suonano. Poi la camera entra in una stanza alla volta
e racconta la sua storia per capitoli (giorni), infine torna sulle 4 camere con i risultati.
- MOTIVATION: giorno 1 "LET'S GO!!" e manubrio; giorno 3 lo alza una volta e lo molla ("TOMORROW.");
  giorno 7 snooze due volte; giorno 10 spacca la sveglia, il poster NEVER GIVE UP gli cade addosso.
- EGO: giorno 1 prende il telefono, poi si alza davvero... fascia, ring light, manubrio, posa, flash,
  molla tutto e torna a letto ("...for the photo."); giorno 7 ripubblica la stessa foto; giorno 30 dorme
  mentre i like arrivano a 47K e i commenti dicono "INSPIRING!!".
- OBSESSION: non ha mai dormito; caffè su caffè; si addormenta e si risveglia di scatto; giorno 60 crolla.
- DISCIPLINE: giorno 1 è dura; giorno 15 nessuno guarda; giorno 45 pioggia, resta seduto sul letto...
  e si alza lo stesso; giorno 90 si sveglia alle 4:59 e spegne la sveglia prima che suoni.
Finale: le 4 camere con il risultato di ognuno + "Which room is yours?"; le sveglie ripartono (loop).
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
V1 = A.V(1, 540, 960)
ROOMS = [(30, 530), (550, 530), (30, 1090), (550, 1090)]   # MOTIVATION, EGO, OBSESSION, DISCIPLINE
RW, RH = 500, 540
WALL = [(28, 25, 34), (32, 25, 32), (22, 26, 32), (20, 27, 38)]
BLANKET = [(150, 70, 60), (120, 90, 150), (90, 90, 100), (50, 100, 170)]
START = [T["M"], T["E"], T["O"], T["D"]]
CUTS = {0: [2.6, 4.6, 6.4], 1: [4.4, 6.0], 2: [2.2, 4.4, 6.2], 3: [2.8, 4.8, 7.2]}   # salti di giorno (tempo locale)
LEN = [8.0, 8.0, 8.0, 10.0]
STARS = [[(random.Random(i * 31 + j).uniform(8, 162), random.Random(i * 17 + j * 3).uniform(8, 140)) for j in range(9)] for i in range(4)]

def local(i, t):
    """Tempo locale del capitolo i: None prima, 0..LEN durante, 'fine' dopo."""
    u = t - START[i]
    if u < 0: return None
    if u >= LEN[i]: return "fine"
    return u

def chapter(i, u):
    cs = [0] + CUTS[i]; k = 0
    for j, c in enumerate(cs):
        if u >= c: k = j
    return k, u - cs[k]

# ---------------------------------------------------------------- oggetti
def clock(d, x, y, t, ring, broken=False, smash=0.0, digits="5:00", hop=0.0):
    sh = 3 * math.sin(t * 85) if ring else 0
    y = y - hop
    if broken:
        d.polygon([(x - 26, y), (x - 20, y - 12), (x + 4, y - 9), (x + 24, y - 15), (x + 27, y)], fill=(60, 60, 66), outline=(110, 110, 118))
        return
    sq = 1 - 0.5 * smash; top = y - 30 * sq
    if ring:
        g = 40 + int(30 * (0.5 + 0.5 * math.sin(t * 40)))
        d.ellipse([x - 60 + sh, top - 30, x + 60 + sh, y + 20], fill=(g, 12, 14))
        for side in (-1, 1):
            for k in (0, 1):
                r = 34 + 10 * k
                d.arc([x + sh - r, top - 2 - r * 0.6 + 14, x + sh + r, top + r * 0.6 + 14], 200 if side < 0 else -20, 250 if side < 0 else 30, fill=(230, 80, 70), width=3)
    d.rounded_rectangle([x - 26 + sh, top, x + 26 + sh, y], radius=6, fill=(34, 34, 40), outline=(120, 120, 130), width=2)
    if not (ring and int(t * 6) % 2): d.text((x - 19 + sh, top + 5 * sq), digits, font=mc.font(int(16 * sq) + 1), fill=(255, 70, 60))

def window(d, i, ox, oy, t, mode="night", sun=0.0):
    x0, y0, x1, y1 = ox + 300, oy + 70, ox + 470, oy + 220
    if mode == "rain": top, bot = (34, 38, 46), (52, 56, 66)
    else:
        top = tuple(int(a + (b - a) * sun) for a, b in zip((10, 14, 34), (90, 110, 170)))
        bot = tuple(int(a + (b - a) * sun) for a, b in zip((22, 26, 54), (255, 170, 90)))
    for k in range(15):
        c = tuple(int(a + (b - a) * k / 14) for a, b in zip(top, bot))
        d.rectangle([x0, y0 + k * 10, x1, y0 + k * 10 + 10], fill=c)
    if mode == "rain":
        rg = random.Random(int(t * 20))
        for _ in range(26):
            rx = rg.uniform(x0, x1); ry = rg.uniform(y0, y1 - 20)
            d.line([(rx, ry), (rx - 4, ry + 16)], fill=(150, 160, 180), width=2)
    elif sun < 0.6:
        for j, (sx, sy) in enumerate(STARS[i]):
            tw = 0.5 + 0.5 * math.sin(t * 3 + j * 2.1 + i); c = int((90 + 120 * tw) * (1 - sun / 0.6))
            d.ellipse([x0 + sx - 1.5, y0 + sy - 1.5, x0 + sx + 1.5, y0 + sy + 1.5], fill=(c, c, c))
        m = 1 - sun
        d.ellipse([x0 + 118, y0 + 18, x0 + 146, y0 + 46], fill=(int(220 * m), int(220 * m), int(200 * m)))
    if sun > 0:
        r = 34; cy = y1 + 20 - 70 * sun
        d.ellipse([x0 + 85 - r, cy - r, x0 + 85 + r, cy + r], fill=(255, 220, 140))
        d.rectangle([x0, y1 - 2, x1, y1 + 40], fill=WALL[i])
        lay = Image.new("L", (W, H), 0)
        ImageDraw.Draw(lay).polygon([(x0, y1), (x1, y1), (x1 - 40, oy + 450), (x0 - 160, oy + 450)], fill=int(60 * sun))
        d.rectangle([x0 - 10, y1, x1 + 10, y1 + 8], fill=(80, 80, 92))
        return lay
    d.line([(x0 + 85, y0), (x0 + 85, y1)], fill=(70, 70, 82), width=4)
    d.line([(x0, y0 + 75), (x1, y0 + 75)], fill=(70, 70, 82), width=4)
    d.rectangle([x0, y0, x1, y1], outline=(90, 90, 104), width=5)
    d.rectangle([x0 - 10, y1, x1 + 10, y1 + 8], fill=(80, 80, 92))
    return None

def bed(d, ox, oy):
    fl = oy + 450
    d.rectangle([ox + 22, oy + 300, ox + 42, fl], fill=(70, 52, 44))
    d.rectangle([ox + 30, oy + 388, ox + 278, oy + 412], fill=(82, 62, 50))
    for lx in (ox + 34, ox + 266): d.rectangle([lx, oy + 412, lx + 10, fl], fill=(70, 52, 44))
    d.rounded_rectangle([ox + 42, oy + 366, ox + 278, oy + 392], radius=8, fill=(200, 200, 208))
    d.ellipse([ox + 48, oy + 344, ox + 118, oy + 374], fill=(225, 225, 232), outline=(170, 170, 180))

def blanket(d, i, ox, oy, state="on"):
    """on = sopra la persona; off = buttata in fondo; made = letto rifatto; oppure un numero 0..1 (off->made)."""
    if state == "on": x0, lift, neat = ox + 112, 0, 0
    elif state == "off": x0, lift, neat = ox + 190, -16, 0
    elif state == "made": x0, lift, neat = ox + 120, 0, 1
    else: k = float(state); x0, lift, neat = ox + 190 - 70 * k, -16 * (1 - k), k
    d.rounded_rectangle([x0, oy + 348 - lift, ox + 284, oy + 398], radius=12, fill=BLANKET[i])
    c2 = tuple(min(255, c + 25) for c in BLANKET[i])
    if neat < 0.5:
        for k in range(3): d.line([(x0 + 26 + k * 34, oy + 352 - lift), (x0 + 16 + k * 34, oy + 395)], fill=c2, width=3)
    else:
        d.line([(x0 + 8, oy + 360), (ox + 276, oy + 360)], fill=c2, width=4)

def nightstand(d, ox, oy):
    d.rectangle([ox + 286, oy + 380, ox + 344, oy + 450], fill=(64, 48, 40), outline=(92, 72, 58))
    d.line([(ox + 290, oy + 414), (ox + 340, oy + 414)], fill=(92, 72, 58), width=2)
    d.ellipse([ox + 311, oy + 395, ox + 319, oy + 403], fill=(150, 130, 100))

def lying(d, ox, oy, kind, i):
    return A.figure(d, V1, ox + 225, oy + 368, kind, BLUE if i == 3 else WHITE, rot=-90, k=0.42)

def hand(x, gy, up, side, k, sit=0.0, sway=0.0):
    th = math.radians(15 + 140 * up); hipy = -150 + 70 * sit
    return (x + (sway + side * 14 + side * math.sin(th) * 130) * k, gy + (hipy - 135 + math.cos(th) * 130) * k)

def dumbbell(d, x, y, ang=0.0):
    c, s = math.cos(ang), math.sin(ang)
    P = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    d.line([P(-24, 0), P(24, 0)], fill=(150, 150, 160), width=6)
    for e in (-1, 1):
        d.polygon([P(e * 16, -14), P(e * 28, -14), P(e * 28, 14), P(e * 16, 14)], fill=(70, 70, 80), outline=(140, 140, 150))

def zzz(d, x, y, t, seed=0):
    for k in range(3):
        ph = (t * 0.6 + k / 3 + seed) % 1
        s = mc.font(int(16 + 14 * ph), mc.INTER); c = int(200 * (1 - ph))
        d.text((x + 20 * ph + 8 * math.sin(ph * 6), y - 70 * ph), "z", font=s, fill=(c, c, c + 20))

def heart(d, x, y, r, col):
    d.ellipse([x - r, y - r, x, y], fill=col); d.ellipse([x, y - r, x + r, y], fill=col)
    d.polygon([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], fill=col)

def fmt(n): return f"{n / 1000:.1f}K" if n >= 1000 else str(int(n))

def shards(d, x, y, k, fl, seed=5):
    rng = random.Random(seed)
    for j in range(14):
        a = rng.uniform(-3.0, -0.1); sp = rng.uniform(150, 380)
        px, py = x + math.cos(a) * sp * k, y + math.sin(a) * sp * k + 700 * k * k
        if py < fl: d.rectangle([px - 4, py - 3, px + 4, py + 3], fill=(150, 150, 160) if j % 3 else (255, 70, 60))

def poster_img(tilt):
    p = Image.new("RGBA", (130, 150), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
    pd.rectangle([0, 0, 129, 149], fill=(200, 60, 50), outline=(240, 240, 240), width=3)
    fnt = mc.font(26, mc.INTER)
    for k, w in enumerate(("NEVER", "GIVE", "UP")): pd.text(((130 - mc.text_w(w, fnt)) / 2, 18 + k * 38), w, font=fnt, fill=WHITE)
    return p.rotate(-tilt, expand=True, resample=Image.BICUBIC)

# ---------------------------------------------------------------- MOTIVATION
def room_motivation(img, d, t, ox, oy, intro_ring):
    fl = oy + 450; S = (ox + 390, oy + 505)
    u = local(0, t); fine = u == "fine"
    k, v = (None, 0) if u in (None, "fine") else chapter(0, u)
    fall = 1.0 if fine else (ease((v - 0.9) / 0.4) if k == 3 else 0.0)
    if fall < 1:
        p = poster_img(70 * fall); img.paste(p, (int(ox + 110 + 60 * fall), int(oy + 80 + 250 * fall * fall)), p)
    bed(d, ox, oy); nightstand(d, ox, oy)
    d.ellipse([ox + 360, oy + 438, ox + 400, oy + 452], fill=(230, 230, 236)); d.ellipse([ox + 395, oy + 440, ox + 432, oy + 452], fill=(230, 230, 236))
    db = (ox + 455, oy + 498)
    broken = fine or (k == 3 and v >= 0.72)
    smash = ease((v - 0.65) / 0.07) if k == 3 and v >= 0.65 else 0.0
    ring = intro_ring
    if k in (0, 1): ring = v < 0.4
    if k == 2: ring = v < 0.4 or 1.2 <= v < 1.5
    if k == 3: ring = v < 0.65
    if t >= T["loop"]: ring = False
    hop = 10 * max(0, 1 - abs(v - 1.6) / 0.1) if k == 2 else 0
    clock(d, ox + 315, oy + 380, t, ring and not broken, broken=broken, smash=smash, hop=hop)
    if k == 0 and v >= 0.4:                                               # giorno 1: salta su, manubrio
        jump = 90 * math.sin(min(1, (v - 0.4) / 0.3) * math.pi) if v < 0.7 else 8 * abs(math.sin(v * 8))
        held = v >= 0.9
        if not held: arms = (0.9, 0.9)
        else: c = 0.5 + 0.5 * math.sin((v - 0.9) * 12); arms = (0.3, 0.15 + 0.7 * c)
        A.figure(d, V1, S[0], S[1] - jump, "big", WHITE, arms=arms, legs=0.3 * math.sin(v * 12), k=0.55)
        blanket(d, 0, ox, oy, "off")
        if held: hx, hy = hand(S[0], S[1] - jump, arms[1], 1, 0.55); dumbbell(d, hx, hy)
        else: dumbbell(d, *db)
        return
    if k == 1 and v >= 0.4:                                               # giorno 3: lo alza una volta e lo molla
        lift = ease((v - 0.8) / 0.8) * 0.45 if v < 1.6 else 0
        kind = "tired" if v < 0.8 else ("strain" if v < 1.6 else "tired")
        arms = (0.1, 0.12 + lift)
        A.figure(d, V1, S[0], S[1], kind, WHITE, arms=arms, k=0.55)
        blanket(d, 0, ox, oy, "off")
        if 0.8 <= v < 1.6: hx, hy = hand(S[0], S[1], arms[1], 1, 0.55); dumbbell(d, hx, hy)
        elif v >= 1.6:
            q = min(1, (v - 1.6) / 0.18); hx, hy = hand(S[0], S[1], 0.12, 1, 0.55); dumbbell(d, hx + (db[0] - hx) * q, hy + (db[1] - hy) * q * q)
        else: dumbbell(d, *db)
        return
    dumbbell(d, *db)
    asleep = fine or (k == 3 and v > 1.1) or (k == 2 and v > 1.7)
    kind = "sleep" if (asleep or u is None) else ("angry" if k == 3 else "tired")
    if k is not None and k < 2 and v < 0.4: kind = "sleep"
    lying(d, ox, oy, kind, 0); blanket(d, 0, ox, oy, "on")
    sh = (ox + 106, oy + 366); hnd = None
    if k == 2 and (0.4 <= v < 0.6 or 1.5 <= v < 1.7): hnd = (ox + 305, oy + 350)
    if k == 3 and 0.2 <= v < 0.65: hnd = (ox + 240, oy + 230 + 30 * ease((v - 0.2) / 0.45))
    if k == 3 and 0.65 <= v < 1.0: hnd = (ox + 312, oy + 356)
    if hnd:
        d.line([sh, hnd], fill=WHITE, width=7); d.ellipse([hnd[0] - 10, hnd[1] - 10, hnd[0] + 10, hnd[1] + 10], fill=WHITE)
    if k == 3 and 0.65 <= v < 1.5: shards(d, ox + 315, oy + 365, v - 0.65, fl)
    if fall >= 1:
        p = poster_img(84); img.paste(p, (ox + 150, oy + 322), p)              # il poster gli è caduto addosso
    if asleep: zzz(d, ox + 80, oy + 330, t)

# ---------------------------------------------------------------- EGO
def likes_at(u):
    if u is None: return None
    if u == "fine": return 47300
    if u < 3.6: return None
    if u < 4.4: return lin(u, 3.6, 4.4, 0, 230)
    if u < 6.0: return lin(u, 4.4, 6.0, 230, 1200)
    return 1200 + (47300 - 1200) * min(1, (u - 6.0) / 1.8) ** 2.2

def post_card(d, ox, oy, u, t):
    lk = likes_at(u)
    if lk is None: return
    a = 1.0 if u == "fine" else ease((u - 3.6) / 0.2)
    tag = "#5AMCLUB" if (u != "fine" and u < 4.4) else ("#5AMCLUB DAY 7" if u != "fine" and u < 6.0 else "#5AMCLUB DAY 30")
    x0, y0 = ox + 60, oy + 70
    A_ = lambda c: tuple(int(q * a) for q in c)
    d.rounded_rectangle([x0, y0, x0 + 210, y0 + 205], radius=14, fill=A_((240, 240, 244)))
    d.rectangle([x0 + 10, y0 + 10, x0 + 200, y0 + 120], fill=A_((40, 40, 50)))
    hx = x0 + 105                                                       # la foto: lui in posa col manubrio
    d.ellipse([hx - 14, y0 + 30, hx + 14, y0 + 58], fill=A_((210, 210, 215)))
    d.line([(hx - 14, y0 + 38), (hx + 14, y0 + 38)], fill=A_((220, 60, 60)), width=4)
    d.line([(hx, y0 + 58), (hx, y0 + 105)], fill=A_((210, 210, 215)), width=6)
    d.line([(hx, y0 + 66), (hx + 30, y0 + 40)], fill=A_((210, 210, 215)), width=5)
    d.line([(hx + 22, y0 + 40), (hx + 44, y0 + 40)], fill=A_((150, 150, 160)), width=8)
    d.text((x0 + 12, y0 + 128), tag, font=mc.font(20, mc.INTER), fill=A_((20, 20, 26)))
    pop = 1 + 0.25 * max(0, 1 - ((t * 9) % 1) * 3) if (u != "fine" and u >= 6.0) else 1
    heart(d, x0 + 28, y0 + 176, int(12 * pop), A_((230, 50, 70)))
    d.text((x0 + 50, y0 + 161), fmt(lk), font=mc.font(26, mc.INTER), fill=A_((20, 20, 26)))

def room_ego(img, d, t, ox, oy, intro_ring):
    u = local(1, t); fine = u == "fine"
    k, v = (None, 0) if u in (None, "fine") else chapter(1, u)
    bed(d, ox, oy); nightstand(d, ox, oy)
    rl = (ox + 448, oy + 330)                                            # ring light
    on = k == 0 and 2.2 <= v < 3.8
    d.line([(rl[0], rl[1] + 28), (rl[0], oy + 505)], fill=(150, 150, 160), width=4)
    d.line([(rl[0] - 20, oy + 505), (rl[0] + 20, oy + 505)], fill=(150, 150, 160), width=4)
    if on: d.ellipse([rl[0] - 44, rl[1] - 44, rl[0] + 44, rl[1] + 44], fill=(60, 60, 50))
    d.ellipse([rl[0] - 28, rl[1] - 28, rl[0] + 28, rl[1] + 28], outline=(255, 250, 225) if on else (170, 170, 180), width=7 if on else 4)
    if k == 0 and 2.0 <= v < 3.8:
        d.rounded_rectangle([rl[0] - 9, rl[1] - 15, rl[0] + 9, rl[1] + 15], radius=3, fill=(30, 30, 36), outline=(200, 200, 210), width=2)
    db = (ox + 380, oy + 498)
    ring = intro_ring or (k == 0 and v < 1.6) or (k == 1 and v < 0.5)
    clock(d, ox + 315, oy + 380, t, ring)
    post_card(d, ox, oy, u, t)
    if k == 0 and 1.6 <= v < 3.9:                                         # si alza... per la foto
        X, G = ox + 300, oy + 505
        if v < 2.5: arms, kind = (0.1 + (0.75 if 1.85 <= v < 2.1 else 0), 0.1), "smug"
        elif v < 3.5: arms, kind = (0.12, 0.95), "smug"
        else: arms, kind = (0.1, 0.1), "tired"
        if 3.3 <= v < 3.5: kind = "big"
        head = A.figure(d, V1, X, G, kind, WHITE, arms=arms, k=0.55)
        if v >= 1.95: d.line([(head[0] - 19, head[1] - 9), (head[0] + 19, head[1] - 9)], fill=(220, 60, 60), width=6)
        blanket(d, 1, ox, oy, "off")
        if 2.5 <= v < 3.5: hx, hy = hand(X, G, 0.95, 1, 0.55); dumbbell(d, hx, hy)
        elif v >= 3.5: q = min(1, (v - 3.5) / 0.15); hx, hy = hand(X, G, 0.95, 1, 0.55); dumbbell(d, hx + (db[0] - hx) * q, hy + (db[1] - hy) * q * q)
        else: dumbbell(d, *db)
        if 3.3 <= v < 3.5:
            a = 1 - (v - 3.3) / 0.2; r = 60 + 900 * (v - 3.3)
            d.ellipse([rl[0] - r, rl[1] - r, rl[0] + r, rl[1] + r], fill=tuple(int(255 * a) for _ in range(3)))
        return
    dumbbell(d, *db)
    phone_up = (k == 0 and (v < 1.6 or v >= 3.9)) or k == 1
    kind = "sleep" if (u is None or fine or k == 2) else "smug"
    head = lying(d, ox, oy, kind, 1); blanket(d, 1, ox, oy, "on")
    sh = (ox + 106, oy + 366)
    if phone_up:
        ph = (head[0] + 18 + (2 * math.sin(t * 30) if k == 1 else 0), head[1] - 62)
        d.line([sh, ph], fill=WHITE, width=7)
        d.rounded_rectangle([ph[0] - 13, ph[1] - 22, ph[0] + 13, ph[1] + 22], radius=4, fill=(30, 30, 36), outline=(200, 200, 210), width=2)
        d.rectangle([ph[0] - 9, ph[1] - 17, ph[0] + 9, ph[1] + 17], fill=(120, 170, 230))
    else:
        buzz = k == 2 or t >= T["loop"]
        bz = 2 * math.sin(t * 90) if buzz else 0
        d.rounded_rectangle([ox + 128 + bz, oy + 338, ox + 158 + bz, oy + 350], radius=3, fill=(30, 30, 36), outline=(170, 170, 180))
        if buzz: d.rectangle([ox + 131 + bz, oy + 340, ox + 155 + bz, oy + 348], fill=(120, 170, 230))
        if u is not None: zzz(d, ox + 80, oy + 330, t, 0.4)
    if k == 2 or fine:                                                    # commenti dei follower
        for j, (s, t0) in enumerate((("INSPIRING!!", 0.4), ("HOW DO YOU DO IT??", 0.9), ("TEACH ME KING", 1.4))):
            if fine or v >= t0:
                a = 1.0 if fine else ease((v - t0) / 0.15)
                fnt = mc.font(17, mc.INTER); w = mc.text_w(s, fnt) + 24; x0 = ox + 486 - w; y0 = oy + 232 + j * 34
                d.rounded_rectangle([x0, y0, x0 + w, y0 + 28], radius=14, fill=tuple(int(c * a) for c in (240, 240, 244)))
                d.text((x0 + 12, y0 + 5), s, font=fnt, fill=tuple(int(c * a) for c in (20, 20, 26)))

# ---------------------------------------------------------------- OBSESSION
def room_obsession(img, d, t, ox, oy, intro_ring):
    fl = oy + 450
    u = local(2, t); fine = u == "fine"
    k, v = (None, 0) if u in (None, "fine") else chapter(2, u)
    stage = 3 if fine else (0 if k is None else k)
    n_post = [2, 10, 18, 22][stage]; n_cup = [1, 6, 9, 10][stage]
    for j in range(n_post):
        rg = random.Random(j * 13); px = ox + 70 + rg.uniform(0, 180); py = oy + 70 + rg.uniform(0, 150)
        col = [(240, 220, 90), (240, 150, 170), (140, 210, 240)][j % 3]
        d.polygon([(px, py), (px + 34, py + 3), (px + 32, py + 36), (px - 2, py + 33)], fill=col)
        d.line([(px + 5, py + 12), (px + 26, py + 13)], fill=(60, 60, 60), width=2)
    bed(d, ox, oy); blanket(d, 2, ox, oy, "made")
    crash = 1.0 if fine else (ease((v - 0.4) / 0.3) if k == 3 and v >= 0.4 else 0.0)
    X = ox + 410
    if crash == 0: d.ellipse([ox + 320, oy + 250, ox + 430, oy + 350], fill=(26, 36, 56))
    sway = 4 * math.sin(t * 8) if stage >= 1 and crash == 0 else 0
    if crash == 0:
        kind = ["focus", "strain", "tired", "tired"][stage]
        speed = [30, 40, 18, 8][stage]
        aa = 0.32 + 0.05 * math.sin(t * speed); ab = 0.28 - 0.05 * math.sin(t * speed)
        rot = 0; cup = False
        if k == 1 and (0.3 <= v < 0.7 or 1.1 <= v < 1.5): aa = 0.8; cup = True
        nod = False
        if k == 2:
            for a0, a1 in ((0.4, 0.9), (1.2, 1.6)):
                if a0 <= v < a1: rot = -10 * ease((v - a0) / 0.25); kind = "sleep"
                if a1 <= v < a1 + 0.25: kind = "scared"; nod = True
        if k == 0 and 1.8 <= v < 2.0: ab = 0.5                              # spegne la sveglia senza guardare
        head = A.figure(d, V1, X, fl, kind, WHITE, rot=rot, arms=(aa, ab), sit=1.0, k=0.55, sway=sway)
        if nod: d.text((head[0] + 22, head[1] - 52), "!", font=mc.font(34, mc.INTER), fill=(255, 220, 90))
        if cup:
            hx, hy = hand(X, fl, 0.8, -1, 0.55, sit=1.0, sway=sway)
            d.polygon([(hx - 8, hy - 18), (hx + 8, hy - 20), (hx + 8, hy + 2), (hx - 8, hy + 2)], fill=(235, 235, 240), outline=(140, 120, 100))
    else:
        A.figure(d, V1, X - 30 * crash, fl + 18 * crash, "sleep", WHITE, rot=-26 * crash, arms=(0.1, 0.1), sit=1.0, k=0.55)
        if crash >= 1: zzz(d, ox + 320, oy + 290, t, 0.7)
    d.rectangle([ox + 285, oy + 372, ox + 488, oy + 384], fill=(84, 66, 54))
    for lx in (ox + 292, ox + 474): d.rectangle([lx, oy + 384, lx + 10, fl], fill=(70, 52, 44))
    ring = intro_ring or (k == 0 and v < 1.9) or (k == 3 and v >= 1.0) or t >= T["loop"]
    clock(d, ox + 466, oy + 372, t, ring)
    lid = (ox + 336, oy + 326, ox + 392, oy + 372)
    d.rounded_rectangle(lid, radius=4, fill=(60, 60, 68), outline=(130, 130, 140), width=2)
    d.ellipse([ox + 358, oy + 343, ox + 370, oy + 355], fill=(150, 150, 160))
    if crash < 1:
        j = 0
        for row, cnt in enumerate([4, 3, 2, 1]):
            for c in range(cnt):
                if j >= n_cup: break
                cx = ox + 298 + c * 11 + row * 5.5; cy = oy + 372 - row * 20
                if crash > 0: cx -= crash * (row * 22 + c * 4); cy += crash * row * 20
                d.rectangle([cx - 5, cy - 17, cx + 5, cy], fill=(235, 235, 240), outline=(140, 120, 100))
                j += 1
    else:
        d.ellipse([ox + 260, oy + 368, ox + 345, oy + 378], fill=(90, 55, 30))
        for c in range(5):
            cx = ox + 296 + c * 13; d.rectangle([cx - 8, oy + 363, cx + 8, oy + 372], fill=(235, 235, 240), outline=(140, 120, 100))

# ---------------------------------------------------------------- DISCIPLINE
def plank(d, fx, fy, t, speed=9.0, kind="focus"):
    h = 40 + 26 * (0.5 + 0.5 * math.sin(t * speed)); k = 0.5; L = 330 * k
    sh = (fx + L, fy - h); hip = (fx + L * 0.55, fy - h * 0.55)
    A.limb(d, V1, (fx, fy - 4), hip, 14 * k, BLUE); A.limb(d, V1, hip, sh, 20 * k, BLUE)
    el = (fx + L + 18, fy - h * 0.45)
    A.limb(d, V1, sh, el, 14 * k, BLUE); A.limb(d, V1, el, (fx + L + 2, fy - 2), 14 * k, BLUE)
    A.face(d, V1, (fx + L + 58, fy - h - 22), 36 * k, kind, BLUE)

def room_discipline(img, d, t, ox, oy, intro_ring):
    fl = oy + 450
    u = local(3, t); fine = u == "fine"
    k, v = (None, 0) if u in (None, "fine") else chapter(3, u)
    stage = 3 if fine else k
    dd = {None: 0, 0: 1 if v >= 2.5 else 0, 1: 15, 2: 45, 3: 90}[stage]
    x0, y0 = ox + 70, oy + 72
    d.rectangle([x0, y0, x0 + 196, y0 + 186], fill=(230, 230, 236))
    d.rectangle([x0, y0, x0 + 196, y0 + 26], fill=(50, 110, 200))
    d.text((x0 + 10, y0 + 3), f"STREAK {dd}", font=mc.font(18), fill=WHITE)
    for j in range(90):
        cx, cy = x0 + 8 + (j % 10) * 18.2, y0 + 34 + (j // 10) * 16.6
        d.rectangle([cx, cy, cx + 14, cy + 12], outline=(190, 190, 198))
        if j < dd:
            d.line([(cx + 2, cy + 2), (cx + 12, cy + 10)], fill=(40, 100, 210), width=2)
            d.line([(cx + 12, cy + 2), (cx + 2, cy + 10)], fill=(40, 100, 210), width=2)
    d.rectangle([ox + 296, oy + 252, ox + 476, oy + 258], fill=(110, 84, 64))
    for b in range(min(14, 1 + dd // 6)):
        hb = 30 + (b * 7) % 14; col = [(180, 70, 60), (60, 120, 180), (200, 170, 80), (90, 150, 100), (150, 100, 170)][b % 5]
        d.rectangle([ox + 300 + b * 12, oy + 252 - hb, ox + 310 + b * 12, oy + 252], fill=col)
    ph = lin(dd, 0, 90, 10, 120)
    d.polygon([(ox + 440, fl), (ox + 476, fl), (ox + 482, fl - 34), (ox + 434, fl - 34)], fill=(170, 90, 60))
    d.line([(ox + 458, fl - 34), (ox + 458, fl - 34 - ph)], fill=(80, 150, 80), width=4)
    for l in range(int(ph / 18)):
        ly = fl - 44 - l * 18; s = 1 if l % 2 else -1
        d.ellipse([ox + 458 + (0 if s > 0 else -26), ly - 8, ox + 458 + (26 if s > 0 else 0), ly + 4], fill=(90, 175, 90))
    bed(d, ox, oy); nightstand(d, ox, oy)
    d.rectangle([ox + 45, fl + 28, ox + 290, fl + 40], fill=(40, 70, 120))
    ring = intro_ring or (k in (0, 1, 2) and v < (0.6 if k == 0 else 0.4))
    digits = "4:59" if (k == 3 and v < 1.0) else "5:00"
    clock(d, ox + 315, oy + 380, t, ring, digits=digits)
    def sitting(kind, arm=0.1, sit=1.0):
        A.figure(d, V1, ox + 215, fl, kind, BLUE, arms=(0.1, arm), sit=sit, k=0.5)
    if u is None or (k == 0 and v < 0.3) or (k == 1 and v < 0.3) or (k == 2 and v < 0.3) or (k == 3 and v < 0.6):
        kind = "neutral" if (k == 3 and v >= 0.3) else "sleep"
        lying(d, ox, oy, kind, 3); blanket(d, 3, ox, oy, "on"); return
    if k == 0:
        if v < 1.0:
            blanket(d, 3, ox, oy, "off"); sitting("tired", arm=0.42 if 0.45 <= v < 0.7 else 0.1)
        elif v < 1.6:
            blanket(d, 3, ox, oy, ease((v - 1.1) / 0.4))
            A.figure(d, V1, ox + 360, oy + 505, "focus", BLUE, arms=(0.45 + 0.2 * math.sin(v * 14), 0.45 - 0.2 * math.sin(v * 14)), k=0.55)
        else:
            blanket(d, 3, ox, oy, "made"); plank(d, ox + 55, fl + 30, v - 1.6, speed=4.5, kind="strain")
        return
    if k == 1:
        blanket(d, 3, ox, oy, "made"); plank(d, ox + 55, fl + 30, v, speed=9); return
    if k == 2:
        if v < 1.6:
            blanket(d, 3, ox, oy, "off"); sitting("tired"); return
        if v < 2.1:
            blanket(d, 3, ox, oy, "off"); sitting("focus", sit=1 - ease((v - 1.6) / 0.45)); return
        blanket(d, 3, ox, oy, "made"); plank(d, ox + 55, fl + 30, v, speed=7); return
    blanket(d, 3, ox, oy, "made" if (fine or v >= 2.0) else "off")
    if fine:
        A.figure(d, V1, ox + 215, fl, "smile", BLUE, arms=(0.15, 0.15), k=0.5); return
    if v < 1.4: sitting("focus", arm=0.42 if 0.8 <= v < 1.1 else 0.1)
    elif v < 2.0: sitting("smile", sit=1 - ease((v - 1.4) / 0.5))
    else: plank(d, ox + 55, fl + 30, v, speed=12, kind="focus")

DRAW = [room_motivation, room_ego, room_obsession, room_discipline]
RESULT = C["risultati"]

def scene(t):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    light = None; intro_ring = t < T["intro_ring"]
    for i, (ox, oy) in enumerate(ROOMS):
        d.rectangle([ox, oy, ox + RW, oy + RH], fill=WALL[i])
        d.rectangle([ox, oy + 450, ox + RW, oy + RH], fill=(16, 15, 20)); d.line([(ox, oy + 450), (ox + RW, oy + 450)], fill=(60, 58, 70), width=3)
        mode, sun = "night", 0.0
        if i == 3:
            u = local(3, t)
            if u == "fine": sun = 1.0
            elif u is not None:
                kk, vv = chapter(3, u)
                if kk == 2: mode = "rain"
                if kk == 3: sun = ease((vv - 1.1) / 1.6)
        lay = window(d, i, ox, oy, t, mode, sun)
        if lay is not None: light = lay
        DRAW[i](img, d, t, ox, oy, intro_ring)
        d.rectangle([ox, oy, ox + RW, oy + RH], outline=(70, 70, 82), width=4)
        A.label(d, V1, ox + 18 + mc.text_w(NAMES[i], mc.font(28)) / 2, oy + 14, NAMES[i], BLUE if i == 3 else (205, 205, 212))
        if t >= T["F"]:                                                   # risultato della stanza
            a = ease((t - T["F"] - 0.2 - 0.25 * i) / 0.3)
            if a > 0:
                s, col = RESULT[i]; fnt = mc.font(32, mc.INTER); w = mc.text_w(s, fnt)
                bx = ox + (RW - w) / 2
                d.rounded_rectangle([bx - 16, oy + 470, bx + w + 16, oy + 522], radius=10, fill=tuple(int(c * a) for c in col))
                d.text((bx, oy + 476), s, font=fnt, fill=tuple(int(255 * a) for _ in range(3)))
    if light is not None:
        img = Image.composite(Image.new("RGB", (W, H), (255, 190, 110)), img, light)
    return img

# ---------------------------------------------------------------- camera e HUD
CENT = [(280, 800), (800, 800), (280, 1360), (800, 1360)]
ZR = 2.0
def camera(t):
    tl = [(0, 1.06, 540, 1080), (0.6, 1.0, 540, 1080), (T["M"] - 0.6, 1.0, 540, 1080)]
    for i in range(4):
        tl.append((START[i], ZR, *CENT[i])); tl.append((START[i] + LEN[i], ZR, *CENT[i]))
        if i < 3: tl += [(START[i] + LEN[i] + 0.6, 1.0, 540, 1080), (START[i + 1] - 0.6, 1.0, 540, 1080)]   # di nuovo le 4 camere
    tl += [(T["F"], 1.0, 540, 1080), (DUR, 1.02, 540, 1080)]
    return tuple(keys(t, [(r[0], r[i + 1]) for r in tl]) for i in range(3))

def to_screen(p, cam):
    z, cx, cy = cam; return ((p[0] - cx) * z + 540, (p[1] - cy) * z + 1080)

SHAKE = [START[0] + 6.4 + 0.65, START[0] + 2.6 + 1.6, START[1] + 3.5, START[2] + 6.2 + 0.7]
BLINK = [START[i] + c for i in range(4) for c in CUTS[i]]

def frame(t):
    cam = camera(t); z, cx, cy = cam
    img = scene(t).transform((W, H), Image.AFFINE, (1 / z, 0, cx - 540 / z, 0, 1 / z, cy - 1080 / z), resample=Image.BILINEAR, fillcolor=(0, 0, 0))
    s_ = max(0.0, min(1.0, (z - 1.25) / 0.6))
    if s_ > 0:                                                            # solo la stanza inquadrata, il resto al buio
        j = min(range(4), key=lambda q: (CENT[q][0] - cx) ** 2 + (CENT[q][1] - cy) ** 2)
        ox, oy = ROOMS[j]; A0 = to_screen((ox, oy), cam); B0 = to_screen((ox + RW, oy + RH), cam)
        m = Image.new("L", (W, H), int(255 * (1 - s_))); ImageDraw.Draw(m).rectangle([A0[0], A0[1], B0[0], B0[1]], fill=255)
        img = Image.composite(img, Image.new("RGB", (W, H), (0, 0, 0)), m)
    sh = 0
    if t < 0.45 or t >= T["loop"]: sh = 6 * math.sin(t * 90)
    for s0 in SHAKE:
        if 0 <= t - s0 < 0.25: sh = 12 * math.sin(t * 90) * (1 - (t - s0) / 0.25)
    if sh: img = Image.fromarray(np.roll(np.asarray(img), int(sh), axis=1))
    for b in BLINK:                                                       # stacco tra un giorno e l'altro
        if abs(t - b) < 0.14:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.85 * (1 - abs(t - b) / 0.14))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 520], fill=(0, 0, 0))
    for i, s, a0, b0, lx, ly in C["fumetti"]:
        if a0 <= t < b0:
            ox, oy = ROOMS[i]; P = to_screen((ox + lx, oy + ly), cam)
            al = ease((t - a0) / 0.08) * (1 - ease((t - b0 + 0.08) / 0.08))
            mc.bubble(d, min(max(P[0], 200), W - 200), P[1], s, size=30, alpha=al)
    A.caption(d, C["testi"], t, DUR, y=250, size=60)
    if t >= T["domanda_t"]:
        A.question(d, C["domanda"], t, T["domanda_t"], 250, 66)
        A.question(d, C["domanda2"], t, T["domanda_t"] + 0.4, 340, 42)
    fnt = mc.font(28, mc.INTER); s = "@mentality.toons"
    d.text(((W - mc.text_w(s, fnt)) / 2, 1752), s, font=fnt, fill=(95, 95, 105))
    return img

def beeps(t0, t1, ev, v=0.2):
    """Sveglia discreta: bip doppio morbido, volume basso."""
    k = 0
    while t0 + k * 0.5 < t1:
        for dt in (0.0, 0.13):
            if t0 + k * 0.5 + dt < t1: ev.append((t0 + k * 0.5 + dt, mc.s_chime(v * 0.3, 1050)))
        k += 1

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    M, E, O, D = START
    ev = [(0.0, mc.s_hum(DUR, 0.03))]
    beeps(0, T["intro_ring"], ev, 0.22)
    for s, a, b in C["testi"]: ev.append((a, mc.s_pop(0.25, 800)))
    for f in C["fumetti"]: ev.append((f[2], mc.s_pop(0.2, 650)))
    for i in range(4):
        ev.append((START[i] - 0.6, mc.s_whoosh(0.6, 0.35)))
        if i < 3: ev.append((START[i] + LEN[i], mc.s_whoosh(0.6, 0.3, False)))
        for c in CUTS[i]: ev.append((START[i] + c - 0.1, mc.s_whoosh(0.25, 0.2, False)))
    beeps(M, M + 0.4, ev); beeps(M + 2.6, M + 3.0, ev); beeps(M + 4.6, M + 5.0, ev); beeps(M + 5.8, M + 6.1, ev); beeps(M + 6.4, M + 7.05, ev)
    ev += [(M + 0.45, mc.s_whoosh(0.3, 0.3)), (M + 5.0, mc.s_thud(0.5, 120)), (M + 6.1, mc.s_thud(0.7, 110)),
           (M + 4.2, mc.s_thud(0.9, 60)), (M + 7.05, mc.s_thud(1.0, 70)), (M + 7.07, mc.s_crack(0.9)), (M + 7.7, mc.s_thud(0.6, 90))]
    for k in range(10): ev.append((M + 0.9 + k * 0.17, mc.s_tok(300, 0.05, 0.1)))
    beeps(E, E + 1.6, ev, 0.15); beeps(E + 4.4, E + 4.9, ev, 0.15)
    ev += [(E + 1.6, mc.s_whoosh(0.3, 0.3)), (E + 1.95, mc.s_pop(0.2, 500)), (E + 2.2, mc.s_click(0.5)), (E + 2.6, mc.s_tok(500, 0.05, 0.2)),
           (E + 2.85, mc.s_tok(500, 0.05, 0.2)), (E + 3.1, mc.s_tok(700, 0.05, 0.2)), (E + 3.3, mc.s_click(0.9)), (E + 3.6, mc.s_thud(0.9, 60))]
    for k in range(14): ev.append((E + 6.0 + k * 0.13, mc.s_pop(0.12, 1200 + 40 * k)))
    beeps(O, O + 1.9, ev, 0.15); beeps(O + 7.0, O + 8.0, ev, 0.15)
    for k in range(40): ev.append((O + k * 0.11, mc.s_type(0.12)))
    ev += [(O + 1.9, mc.s_click(0.5)), (O + 2.5, mc.s_tok(200, 0.08, 0.3)), (O + 3.3, mc.s_tok(200, 0.08, 0.3)),
           (O + 5.3, mc.s_click(0.6)), (O + 6.0, mc.s_click(0.6)), (O + 6.95, mc.s_thud(1.0, 55)), (O + 7.0, mc.s_crack(0.5))]
    beeps(D, D + 0.6, ev); beeps(D + 2.8, D + 3.2, ev); beeps(D + 4.8, D + 5.2, ev)
    ev += [(D + 0.55, mc.s_click(0.6)), (D + 8.05, mc.s_click(0.8)), (D + 8.3, mc.s_rise(2.4, 0.4))]
    ev += [(T["F"] - 0.7, mc.s_whoosh(0.7, 0.35, False))]
    for i in range(4): ev.append((T["F"] + 0.2 + 0.25 * i, mc.s_pop(0.3, 600 + 100 * i)))
    ev.append((T["domanda_t"], mc.s_chime(0.35, 660)))
    beeps(T["loop"], DUR, ev, 0.22)
    A.finish(OUT, DUR, frame, ev)

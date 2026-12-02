#!/usr/bin/env python3
"""Reel B in inglese "30 days. Same goal. Who's still standing?" – 3/12.

Meccanica di "Same paycheck" (4 archetipi su una colonna sopra il pericolo, contatore dei giorni,
finale sulla scena) su un tema di sola mentalità: ognuno costruisce la sua torre, un mattone per
ogni giorno in cui si presenta. Sotto c'è la lava, visibile dal primo fotogramma (T19).
- MOTIVATION parte a due mattoni al giorno ("NEW ME!"), si ferma, la torre si sgretola: cade.
- EGO costruisce in fretta con mattoni vuoti (solo il contorno) per farsi vedere: crolla.
- DISCIPLINE un mattone al giorno; il giorno 15 si prende un giorno di riposo ("REST DAY"):
  l'archetipo che tradisce la propria fama (R15).
- OBSESSION non si ferma mai: la torre più alta, poi trema e crolla al giorno 24.
Finale sulla scena, corto (T21): frase + "Team Obsession or Team Discipline?" e fine dopo ~1,8 s.
Tutti i testi e i tempi nel JSON. Uso: python3 reel_torri.py contenuto.json uscita.mp4 [secondo -> png]
"""
import json, math, sys, os, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import motore_mc as mc

C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H = 1080, 1920
DUR = C["durata"]
WHITE = (245, 245, 245); BLUE = (77, 163, 255)
LAVA_Y = 1400
BH = 11                                    # altezza di un mattone
XS = [180, 388, 596, 800]                  # MOTIVATION, EGO, OBSESSION, DISCIPLINE
NAMES = C["nomi"]
T0, DAYLEN = C["t_giorno1"], C["durata_giorno"]
FALLDAY = {int(k): v for k, v in C["cadute"].items()}    # indice -> giorno della caduta
REST = C["giorno_riposo"]

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)
def lin(x, x0, x1, y0, y1):
    if x <= x0: return y0
    if x >= x1: return y1
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
def day(t): return min(30.0, 1 + max(0.0, t - T0) / DAYLEN)
def t_of_day(dd): return T0 + (dd - 1) * DAYLEN
FALL = {i: t_of_day(dd) for i, dd in FALLDAY.items()}

def counts(t):
    """Mattoni di ogni torre. Prima del giorno 1 le torri salgono da 0 a 4 (si parte tutti uguali)."""
    base = lin(t, 0.1, 0.9, 0, 4)
    if t < T0: return [base] * 4
    d = day(t)
    mot = lin(d, 1, 5, 4, 13) if d < 7 else lin(d, 7, FALLDAY[0], 13, 0)
    ego = lin(d, 1, 10, 4, 24) if d < 11 else lin(d, 11, FALLDAY[1], 24, 0)
    obs = lin(d, 1, FALLDAY[2] - 1.2, 4, 40) if d < FALLDAY[2] - 1.2 else lin(d, FALLDAY[2] - 1.2, FALLDAY[2], 40, 0)
    dis = 4 + (d - 1) - (1 if d >= REST + 1 else max(0.0, d - REST))
    return [mot, ego, obs, max(dis, 0)]

class V:
    def __init__(self, t):
        if t < 1.0: self.z = 1.08 + 0.07 * ease(t / 1.0)
        elif t < C["fine0"]: self.z = 1.15
        else: self.z = 1.15 - 0.03 * ease((t - C["fine0"]) / 1.5)
        self.cx, self.cy = 560, 940
    def p(self, x, y): return ((x - self.cx) * self.z + W / 2, (y - self.cy) * self.z + H / 2 - 30)
    def s(self, v): return v * self.z

def limb(d, v, a, b, w, col):
    A, B = v.p(*a), v.p(*b); ww = max(2, v.s(w))
    d.line([A, B], fill=col, width=int(ww))
    for P in (A, B): d.ellipse([P[0] - ww / 2, P[1] - ww / 2, P[0] + ww / 2, P[1] + ww / 2], fill=col)

def face(d, v, c, r, kind, col=WHITE, dark=(0, 0, 0)):
    X, Y = v.p(*c); R = v.s(r)
    d.ellipse([X - R, Y - R, X + R, Y + R], fill=col)
    lw = max(2, int(R * 0.12)); er = R * 0.1; ey = Y - R * 0.12
    lx, rx = X - R * 0.36, X + R * 0.36; my = Y + R * 0.38
    def eye(ex, half=False, closed=False):
        if closed: d.line([(ex - er * 1.4, ey), (ex + er * 1.4, ey)], fill=dark, width=lw)
        elif half:
            d.ellipse([ex - er, ey - er * 0.5, ex + er, ey + er * 1.1], fill=dark)
            d.line([(ex - er * 1.6, ey - er * 0.6), (ex + er * 1.6, ey - er * 0.6)], fill=dark, width=lw)
        else: d.ellipse([ex - er, ey - er * 1.2, ex + er, ey + er * 1.2], fill=dark)
    if kind == "smile":
        eye(lx); eye(rx); d.arc([X - R * 0.4, my - R * 0.35, X + R * 0.4, my + R * 0.15], 20, 160, fill=dark, width=lw)
    elif kind == "big":
        eye(lx); eye(rx); d.chord([X - R * 0.42, my - R * 0.3, X + R * 0.42, my + R * 0.28], 0, 180, fill=dark)
    elif kind == "neutral":
        eye(lx); eye(rx); d.line([(X - R * 0.25, my), (X + R * 0.25, my)], fill=dark, width=lw)
    elif kind == "smug":
        eye(lx, half=True); eye(rx, half=True); d.arc([X - R * 0.1, my - R * 0.3, X + R * 0.45, my + R * 0.1], 20, 150, fill=dark, width=lw)
    elif kind == "tired":
        eye(lx, half=True); eye(rx, half=True); d.arc([X - R * 0.3, my - R * 0.05, X + R * 0.3, my + R * 0.4], 200, 340, fill=dark, width=lw)
    elif kind == "sleep":
        eye(lx, closed=True); eye(rx, closed=True); d.arc([X - R * 0.2, my - R * 0.1, X + R * 0.2, my + R * 0.2], 20, 160, fill=dark, width=lw)
    elif kind == "strain":
        eye(lx, closed=True); eye(rx, closed=True)
        d.line([(lx - er * 2, ey - er * 3.2), (lx + er * 1.6, ey - er * 1.8)], fill=dark, width=lw)
        d.line([(rx - er * 1.6, ey - er * 1.8), (rx + er * 2, ey - er * 3.2)], fill=dark, width=lw)
        d.arc([X - R * 0.3, my - R * 0.05, X + R * 0.3, my + R * 0.4], 200, 340, fill=dark, width=lw)
    elif kind == "scared":
        eye(lx); eye(rx); d.ellipse([X - R * 0.14, my - R * 0.12, X + R * 0.14, my + R * 0.22], fill=dark)

def standing(d, v, x, gy, kind, col=WHITE, arms=0.0, sway=0.0, brick=None):
    """Omino in piedi con i piedi a gy. arms 0..1 = braccia alzate. brick = mattone tenuto sopra la testa."""
    hip = (x + sway * 0.3, gy - 150); sh = (x + sway, gy - 290); head = (x + sway, gy - 330)
    limb(d, v, sh, hip, 20, col)
    for side in (-1, 1):
        hand = (x + sway + side * (30 + 40 * arms), sh[1] + 130 - 230 * arms)
        limb(d, v, (x + sway + side * 14, sh[1] + 5), hand, 14, col)
        limb(d, v, hip, (x + side * 24, gy - 5), 14, col)
    face(d, v, head, 36, kind, col)
    if brick is not None:
        by = sh[1] - 120 * arms - 10
        A_ = v.p(x + sway - 50, by - 22); B_ = v.p(x + sway + 50, by)
        d.rectangle([A_[0], A_[1], B_[0], B_[1]], fill=brick[0], outline=brick[1], width=max(1, int(v.s(3))))

def sitting(d, v, x, gy, col):
    """Seduto sul bordo della torre, gambe giù, occhi chiusi (giorno di riposo)."""
    hip = (x, gy - 8); sh = (x - 8, gy - 140); head = (x - 8, gy - 180)
    limb(d, v, sh, hip, 20, col)
    for side in (-1, 1):
        limb(d, v, (x - 8 + side * 12, sh[1] + 8), (x + side * 34, gy - 30), 14, col)
        limb(d, v, hip, (x + side * 18 + 20, gy + 70), 14, col)
    face(d, v, head, 36, "sleep", col)

BRICK = {0: ((200, 200, 205), (120, 120, 128)), 2: ((200, 200, 205), (120, 120, 128)),
         3: ((90, 165, 245), (40, 100, 190))}

def tower(d, v, i, x, n, t):
    k = int(n); wob = 0.0
    if i == 2 and day(t) > 19 and t < FALL[2]: wob = 5 * math.sin(t * 11) * (day(t) - 19) / 5
    for j in range(k):
        yb = LAVA_Y - 6 - j * BH; dx = wob * j / 40 + (14 if j % 2 else 0) - 7
        A_ = v.p(x - 58 + dx, yb - BH + 1); B_ = v.p(x + 58 + dx, yb)
        if i == 1:                                                 # Ego: mattoni vuoti
            d.rectangle([A_[0], A_[1], B_[0], B_[1]], fill=(0, 0, 0), outline=(230, 200, 120), width=max(1, int(v.s(2))))
        else:
            f, e = BRICK[i]
            d.rectangle([A_[0], A_[1], B_[0], B_[1]], fill=f, outline=e, width=max(1, int(v.s(2))))
    return LAVA_Y - 6 - k * BH - 2, wob * k / 40

def lava(d, v, t):
    top = v.p(0, LAVA_Y + 30)[1]
    d.rectangle([0, top, W, H], fill=(70, 14, 4))
    for k in range(5):                                             # strati che scorrono
        y = top + 40 + k * 70
        for j in range(9):
            x = ((j * 150 + t * (40 + 12 * k) * (1 if k % 2 else -1)) % (W + 300)) - 150
            d.ellipse([x, y - 10, x + 120 + 20 * k, y + 14], fill=(150 + 15 * k, 45 + 8 * k, 8))
    for j in range(7):                                              # bolle
        ph = (t * 0.9 + j * 0.37) % 1.0; x = (j * 173 + 61) % W
        r = 6 + 14 * math.sin(ph * math.pi)
        d.ellipse([x - r, top + 18 - r * 0.6, x + r, top + 18 + r * 0.6], fill=(255, 150, 40))
    d.line([(0, top), (W, top)], fill=(255, 120, 30), width=6)
    for k in range(1, 5):                                           # calore sopra la lava
        d.line([(0, top - 10 * k), (W, top - 10 * k)], fill=(70 - 12 * k, 18 - 3 * k, 6), width=4)

def burst(d, v, x, t, t0):
    k = t - t0
    if k < 0 or k > 1.1: return
    rng = random.Random(int(x) + 3)
    for i in range(22):
        a = rng.uniform(-2.7, -0.45); sp = rng.uniform(250, 600)
        px_ = x + math.cos(a) * sp * k; py_ = LAVA_Y + 40 + math.sin(a) * sp * k + 900 * k * k
        if py_ > LAVA_Y + 45: continue
        P = v.p(px_, py_); r = v.s(rng.uniform(6, 12) * (1 - k * 0.6))
        d.ellipse([P[0] - r, P[1] - r, P[0] + r, P[1] + r], fill=(255, rng.randint(120, 200), 40))
    if k < 0.7:                                                     # fiammata
        h = 260 * math.sin(k / 0.7 * math.pi)
        for dx, s_ in ((-40, 0.7), (0, 1.0), (40, 0.8)):
            P = [v.p(x + dx - 35, LAVA_Y + 30), v.p(x + dx, LAVA_Y + 30 - h * s_), v.p(x + dx + 35, LAVA_Y + 30)]
            d.polygon(P, fill=(255, 140, 30))

def falling_bricks(d, v, i, t):
    """Mattoni che volano via quando una torre perde pezzi."""
    for q in range(16):
        tt = t - q / 30
        a, b = counts(tt)[i], counts(tt - 1 / 30)[i]
        if int(a) < int(b) and tt > T0:
            k = (t - tt) / 0.6
            x0 = XS[i] + (q % 3 - 1) * 30; y0 = LAVA_Y - 6 - int(b) * BH
            P = v.p(x0 + (-1) ** q * 120 * k, y0 + 600 * k * k)
            if P[1] < v.p(0, LAVA_Y + 30)[1]:
                f, e = BRICK.get(i, ((0, 0, 0), (230, 200, 120)))
                d.rectangle([P[0] - v.s(40), P[1] - v.s(9), P[0] + v.s(40), P[1] + v.s(9)], fill=f, outline=e)

def kind_of(i, dd, t):
    if i == 0: return "big" if dd < 6 else ("neutral" if dd < 8 else "scared")
    if i == 1: return "smug" if dd < 11 else "scared"
    if i == 2: return "neutral" if dd < 12 else ("tired" if dd < 19 else "strain")
    return "smile"

def caption(d, t):
    for s, a, b in C["testi"]:
        if not (a <= t < b): continue
        al = (1.0 if a == 0 else ease((t - a) / 0.25)) * ((1 - ease((t - (b - 0.25)) / 0.25)) if b < DUR else 1.0)
        fnt = mc.font(56, mc.INTER); y = 250
        for ln in s.split("|"):
            d.text(((W - mc.text_w(ln, fnt)) / 2, y), ln, font=fnt, fill=tuple(int(c * al) for c in WHITE)); y += 72
    if t >= C["domanda_t"]:
        al = ease((t - C["domanda_t"]) / 0.3); fnt = mc.font(54, mc.INTER)
        s = C["domanda"]; d.text(((W - mc.text_w(s, fnt)) / 2, 420), s, font=fnt, fill=tuple(int(c * al) for c in BLUE))
        fnt2 = mc.font(34, mc.INTER); s2 = C["invito"]
        al2 = ease((t - C["domanda_t"] - 0.25) / 0.3)
        d.text(((W - mc.text_w(s2, fnt2)) / 2, 492), s2, font=fnt2, fill=tuple(int(c * al2) for c in (170, 170, 180)))
    if t >= T0:
        dd = int(day(t)); s = f"DAY {dd}/30"; fnt = mc.font(36)
        al = ease((t - T0) / 0.3)
        d.text(((W - mc.text_w(s, fnt)) / 2, 172), s, font=fnt, fill=tuple(int(c * al) for c in (160, 160, 170)))
    fnt = mc.font(28, mc.INTER); s = "@mentality.toons"
    d.text(((W - mc.text_w(s, fnt)) / 2, 1760), s, font=fnt, fill=(95, 95, 105))

def frame(t):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img); v = V(t)
    cs = counts(t); dd = day(t)
    lava(d, v, t)
    rest = t_of_day(REST) <= t < t_of_day(REST + 1)
    for i, x in enumerate(XS):
        gy, sw = tower(d, v, i, x, cs[i], t)
        if i in FALL and t >= FALL[i]:
            k = t - FALL[i]
            if k < 0.55: standing(d, v, x, gy + 900 * k * k, "scared", WHITE, arms=1.0)
            burst(d, v, x, t, FALL[i] + 0.35)
            continue
        col = BLUE if i == 3 else WHITE
        if i == 3 and rest:
            sitting(d, v, x, gy, col); continue
        arms = 0.0; brick = None
        building = T0 <= t < C["fine0"] and not (i in FALL and t > FALL[i] - 1.2 * DAYLEN * 3)
        if i == 0 and dd >= 7: building = False
        if i == 1 and dd >= 11: building = False
        if building:                                               # alza il mattone del giorno
            ph = ((t - T0) / DAYLEN) % 1.0
            arms = 0.55 + 0.35 * math.sin(ph * math.pi)
            brick = BRICK.get(i, ((0, 0, 0), (230, 200, 120)))
        if t < T0: arms = 0.5 * math.sin(min(1, t / T0) * math.pi)
        if t >= C["fine0"] and i == 3: arms = 0.9 * ease((t - C["fine0"]) / 0.5)
        sway = 0.0
        if i == 2 and dd > 19: sway = sw * 4 + 3 * math.sin(t * 13)
        standing(d, v, x, gy, kind_of(i, dd, t), col, arms, sway, brick)
    for i in range(3): falling_bricks(d, v, i, t)
    fnt = mc.font(28)
    for i, x in enumerate(XS):
        gone = i in FALL and t >= FALL[i] + 0.4
        col = (80, 80, 88) if gone else (BLUE if i == 3 else (215, 215, 220))
        P = v.p(x, LAVA_Y + 105); d.text((P[0] - mc.text_w(NAMES[i], fnt) / 2, P[1]), NAMES[i], font=fnt, fill=col)
    for i, s, a, b in C["fumetti"]:
        if a <= t < b and not (i in FALL and t >= FALL[i]):
            gy = LAVA_Y - 6 - int(cs[i]) * BH - 4
            lift = 300 if (i == 3 and rest) else 450
            P = v.p(XS[i], gy - lift)
            al = ease((t - a) / 0.08) * (1 - ease((t - b + 0.08) / 0.08))
            mc.bubble(d, min(max(P[0], 160), W - 160), P[1], s, size=27, alpha=al)
    caption(d, t)
    return img

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    mc.render(OUT, DUR, frame)
    ev = [(0.0, mc.s_hum(DUR, 0.04, 48)), (0.1, mc.s_tok(160, 0.09, 0.5)), (0.45, mc.s_tok(170, 0.09, 0.5)), (0.8, mc.s_tok(180, 0.09, 0.5))]
    for s, a, b in C["testi"]: ev.append((a, mc.s_pop(0.25, 800)))
    for dd in range(2, 31):
        tt = t_of_day(dd)
        if tt < C["fine0"]: ev.append((tt, mc.s_tok(300 if dd != REST else 220, 0.05, 0.13)))
    for i in range(3):
        last = 0
        for k in range(int(DUR * 30)):
            tt = k / 30
            if int(counts(tt)[i]) < int(counts(tt - 1 / 30)[i]) and tt > T0 and tt - last > 0.15:
                ev.append((tt, mc.s_crack(0.35))); last = tt
    for i, ft in FALL.items():
        ev += [(ft, mc.s_whoosh(0.5, 0.45, False)), (ft + 0.35, mc.s_thud(0.9, 60)), (ft + 0.4, mc.s_whoosh(0.6, 0.35))]
    for i, s, a, b in C["fumetti"]: ev.append((a, mc.s_pop(0.2, 650)))
    ev += [(C["fine0"], mc.s_rise(2.0, 0.4)), (C["domanda_t"], mc.s_chime(0.35, 660))]
    wav = OUT.replace(".mp4", "_audio.wav"); tmp = OUT.replace(".mp4", "_muto.mp4")
    os.rename(OUT, tmp); mc.mixdown(DUR, ev, wav); mc.mux(tmp, wav, OUT); os.remove(tmp); os.remove(wav)
    print("ok", OUT)

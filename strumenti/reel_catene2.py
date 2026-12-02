#!/usr/bin/env python3
"""Reel B in inglese "Chains of habit" v2 – 2/12, lezione di Warren Buffett, omini articolati (motore_omino).

Due corsie, una sopra l'altra, stessi giorni e stesse abitudini piccole che si agganciano alla caviglia
("SNOOZE", "LATER", "JUST ONE"...).
- Sopra (blu): appena un anello si aggancia lo spezza (la prima volta in ginocchio con le mani, poi con un
  colpo di piede) e continua a camminare.
- Sotto (bianco): li lascia lì. La catena si allunga, la palla di ferro cresce, lui rallenta.
Anno 10: si apre un portale "OPPORTUNITY" e la serranda comincia a scendere. Il blu corre e passa;
il bianco scatta, la catena si tende e lo tira giù. Finale sulla scena.
In alto, fissa, la frase di Buffett (UF 1998, trascrizione verificata). Testi e tempi nel JSON.
Uso: python3 reel_catene2.py contenuto.json uscita.mp4 [secondo -> png]
"""
import json, math, sys, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import motore_mc as mc
import motore_omino as M

C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
DUR = C["durata"]; T = C["tempi"]
WHITE = (245, 245, 245); BLUE = (77, 163, 255); GOLD = (255, 196, 100); IRON = (128, 128, 136)
SC = 0.98
GY = {"b": 960, "w": 1500}                  # terreno delle due corsie
SX0 = 360                                   # x sullo schermo di chi cammina (la camera lo segue)
STEP = 66 * SC                              # passo
LINKS = C["anelli"]                         # [tempo, etichetta]
NL = len(LINKS)
TOPP, TCLOSE = T["portale"], T["chiuso"]
DOOR = (600, 720)                           # stipiti del portale (schermo)
DOORH = 360

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)
def lin(x, x0, x1, y0, y1):
    if x <= x0: return y0
    if x >= x1: return y1
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)

# ------------------------------------------------ tempo -> passi (integrazione della cadenza)
def n_links(t): return sum(1 for a, _ in LINKS if a <= t)

def cad_b(t):
    for a, _ in LINKS:
        dur = 1.05 if a == LINKS[0][0] else 0.42
        if a + 0.12 <= t < a + 0.12 + dur: return 0.0        # si ferma per spezzare l'anello
    if t >= TOPP + 0.15: return 6.0 if t < T["blu_arriva"] else 0.0
    return 1.9

def cad_w(t):
    if t >= T["strattone"]: return 0.0
    if t >= TOPP + 0.25: return 2.6
    return 1.9 * (1 - 0.055 * n_links(t))

def integrate(f):
    xs = [0.0]; dt = 1 / 240
    for k in range(int(DUR * 240) + 2): xs.append(xs[-1] + f(k * dt) * dt)
    return lambda t: xs[min(len(xs) - 1, max(0, int(t * 240)))]
SX_B = integrate(cad_b); SX_W = integrate(cad_w)

HOLDS = lambda gy: [(i * STEP, gy) for i in range(400)]
HB, HW = HOLDS(GY["b"]), HOLDS(GY["w"])

def world_x(holds, sx): return M.gait(holds, 1.2 + sx, 1, SC)["hip"][0]

# camera: segue chi cammina fino al portale, poi si ferma
OFF_B0 = world_x(HB, SX_B(TOPP)) - SX0; OFF_W0 = world_x(HW, SX_W(TOPP)) - SX0
def off(lane, t):
    if t >= TOPP: return OFF_B0 if lane == "b" else OFF_W0
    h = HB if lane == "b" else HW; s = SX_B(t) if lane == "b" else SX_W(t)
    return world_x(h, s) - SX0

# ------------------------------------------------ pose
def stand(x, gy, kind="neutral", lean=0.04, arms=None, hands=None):
    hip = (x - 12 * SC, gy - M.LEG * 0.95 * SC)
    return M.build(hip, 1, SC, lean, feet=((x + 6 * SC, gy), (x - 24 * SC, gy)), arms=arms, hands=hands, kind=kind)

def pose_b(t):
    gy = GY["b"]; o = off("b", t)
    for i, (a, _) in enumerate(LINKS):
        if i == 0 and a + 0.12 <= t < a + 1.17:                       # in ginocchio: spezza con le mani
            u = (t - a - 0.12) / 1.05; x = world_x(HB, SX_B(t)) - o
            dn = math.sin(min(1, u / 0.25) * math.pi / 2) if u < 0.8 else 1 - ease((u - 0.8) / 0.2)
            hip = (x - 10 * SC, gy - M.LEG * SC * (0.95 - 0.42 * dn))
            fn = (x + 52 * SC * dn + 6 * SC, gy); ff = (x - 60 * SC * dn - 20 * SC, gy)
            P = M.build(hip, 1, SC, 0.04 + 0.5 * dn, feet=(fn, ff), kind="focus")
            if dn > 0.3:
                ank = P["foot_f"]; jerk = 8 * math.sin(u * 40) if 0.45 < u < 0.6 else 0
                P = M.build(hip, 1, SC, 0.04 + 0.5 * dn, feet=(fn, ff), hands=((ank[0] + 14, ank[1] - 18 + jerk), (ank[0] - 6, ank[1] - 14 - jerk)), kind="focus")
            return P
        if i > 0 and a + 0.12 <= t < a + 0.54:                         # colpo di piede all'indietro
            u = (t - a - 0.12) / 0.42; x = world_x(HB, SX_B(t)) - o; k = math.sin(u * math.pi)
            hip = (x - 12 * SC, gy - M.LEG * 0.95 * SC)
            return M.build(hip, 1, SC, 0.06 + 0.08 * k, feet=((x + 6 * SC, gy), (x - (24 + 50 * k) * SC, gy - 80 * k * SC)),
                           arms=((-0.25 * k, 0.4), (0.3 * k, 0.4)), kind="focus")
    if t >= T["blu_arriva"]:
        x = world_x(HB, SX_B(T["blu_arriva"])) - o; k = ease((t - T["blu_arriva"]) / 0.5)
        return stand(x, gy, "big", lean=0.02, arms=((-2.6 * k, 0.2), (-2.4 * k, 0.3)) if k > 0 else None)
    run = t >= TOPP + 0.15
    P = M.gait(HB, 1.2 + SX_B(t), 1, SC, lean=0.34 if run else 0.1, lift=48 if run else 26, kind="focus" if run else "neutral", arm_amp=0.95 if run else 0.5)
    if run and DOOR[0] - 60 < P["hip"][0] - o < DOOR[1] + 40:            # si abbassa sotto la serranda
        k = math.sin(min(1, (P["hip"][0] - o - DOOR[0] + 60) / 220) * math.pi)
        P = M.build((P["hip"][0], P["hip"][1] + 70 * SC * k), 1, SC, 0.34 + 0.45 * k, feet=(P["foot_n"], P["foot_f"]),
                    arms=((0.9, 0.6), (0.6, 0.7)), kind="focus")
    return M.move_pose(P, (-o, 0))

def pose_w(t):
    gy = GY["w"]; o = off("w", t)
    if t >= T["strattone"]:
        x0 = world_x(HW, SX_W(T["strattone"])) - o
        P = M.build((x0 - 12 * SC, gy - M.LEG * 0.95 * SC), 1, SC, 0.2, feet=((x0 + 6 * SC, gy), (x0 - 30 * SC, gy)),
                    arms=((2.4, 0.3), (2.0, 0.4)), kind="scared")
        k = ease((t - T["strattone"]) / 0.45)
        P = M.rotate_pose(P, -1.42 * k, pivot=(x0 - 10 * SC, gy))
        dy = gy - 14 * SC - min(P["hip"][1], P["sh"][1])
        if k >= 1: P = M.move_pose(P, (0, 0))
        if t >= T["strattone"] + 0.6:                                     # a terra, guarda la serranda
            P = dict(P); P["kind"] = "tired" if t < TCLOSE else "worried"
        return P
    n = n_links(t); run = t >= TOPP + 0.25
    kind = "neutral" if n < 5 else ("tired" if not run else "strain")
    P = M.gait(HW, 1.2 + SX_W(t), 1, SC, lean=0.4 if run else 0.08 + 0.02 * n, lift=40 if run else max(12, 26 - 1.4 * n),
               kind=kind, arm_amp=0.9 if run else max(0.25, 0.5 - 0.02 * n))
    return M.move_pose(P, (-o, 0))

# ------------------------------------------------ catena e palla del bianco
def ball_r(t): return 10 + 62 * ease(n_links(min(t, TOPP)) / NL)
BALL_TOPP = None
def ball_x(t, ank):
    if t < TOPP: return ank[0] - 120 - ball_r(t)
    return BX_TOPP

def draw_chain(d, a, b, n, slack):
    w = 2.5 + 0.9 * n
    L = math.dist(a, b); k = max(4, int(L / (10 + w * 1.6)))
    mid = ((a[0] + b[0]) / 2, max(a[1], b[1]) + slack)
    for i in range(k):
        q = (i + 0.5) / k
        x = (1 - q) ** 2 * a[0] + 2 * (1 - q) * q * mid[0] + q * q * b[0]
        y = (1 - q) ** 2 * a[1] + 2 * (1 - q) * q * mid[1] + q * q * b[1]
        rw, rh = (6 + w, 3 + w * 0.55) if i % 2 else (3 + w * 0.5, 5 + w * 0.8)
        d.ellipse([x - rw, y - rh, x + rw, y + rh], outline=IRON, width=max(2, int(1.5 + w * 0.35)))

# ------------------------------------------------ portale
def draw_door(d, glow_d, t, gy):
    if t < TOPP: return
    a = ease((t - TOPP) / 0.35); x0, x1 = DOOR; top = gy - DOORH
    inner = tuple(int(c * a) for c in (255, 214, 140))
    glow_d.rectangle([x0 - 30, top - 30, x1 + 30, gy], fill=tuple(int(c * a * 0.55) for c in GOLD))
    d.rectangle([x0, top, x1, gy], fill=inner)
    shut = ease((t - TOPP - 0.25) / (TCLOSE - TOPP - 0.25))
    sy = top + DOORH * shut
    for yy in range(int(top), int(sy), 14):
        d.rectangle([x0, yy, x1, min(sy, yy + 12)], fill=(96, 96, 104)); d.line([(x0, yy + 12), (x1, yy + 12)], fill=(60, 60, 66), width=2)
    for xx in (x0 - 14, x1):
        d.rectangle([xx, top - 14, xx + 14, gy], fill=tuple(int(c * a) for c in (150, 150, 160)))
    d.rectangle([x0 - 14, top - 28, x1 + 14, top - 14], fill=tuple(int(c * a) for c in (150, 150, 160)))
    f = mc.font(30); s = C["portale"]
    d.text(((x0 + x1) / 2 - mc.text_w(s, f) / 2, top - 74), s, font=f, fill=tuple(int(c * a) for c in GOLD))

def ground(d, gy, o):
    d.line([(0, gy), (W, gy)], fill=(84, 84, 92), width=4)
    for k in range(-1, 14):
        x = k * 90 - (o % 90)
        d.line([(x, gy + 16), (x + 34, gy + 16)], fill=(44, 44, 50), width=4)
        d.line([(x + 50, gy + 34), (x + 70, gy + 34)], fill=(32, 32, 38), width=3)

# ------------------------------------------------ anelli e etichette
def ring(d, c, r, col, w=5):
    d.ellipse([c[0] - r * 1.2, c[1] - r * 0.7, c[0] + r * 1.2, c[1] + r * 0.7], outline=col, width=w)

def link_fx(d, t, P, lane):
    f = mc.font(26)
    for i, (a, s) in enumerate(LINKS):
        u = t - a
        if u < -0.25 or u > 1.4: continue
        ank = P["foot_f"]
        if u < 0:                                                        # l'anello arriva dall'alto
            q = ease((u + 0.25) / 0.25); c = (ank[0] - 40 * (1 - q), ank[1] - 6 - 120 * (1 - q))
            ring(d, c, 13, IRON)
        elif lane == "b":
            br = 1.17 if i == 0 else 0.42
            if u < br: ring(d, (ank[0], ank[1] - 6), 13, IRON)
            elif u < br + 0.6:                                           # spezzato: due metà che volano
                k = (u - br) / 0.6
                for sgn in (-1, 1):
                    c = (ank[0] - 30 - 160 * k, ank[1] - 10 - 220 * k * (1 - k) * (1.4 if sgn > 0 else 0.9) + 60 * k * k)
                    d.arc([c[0] - 14, c[1] - 9, c[0] + 14, c[1] + 9], 0 if sgn > 0 else 180, 180 if sgn > 0 else 360, fill=IRON, width=5)
        al = ease((u + 0.2) / 0.2) * (1 - ease((u - 0.5) / 0.22))
        if al > 0:
            tx = ank[0] - 30 - mc.text_w(s, f) - (0 if lane == "w" else 0); ty = ank[1] - 70 - 26 * max(0, u)
            col = (205, 205, 212) if lane == "w" else (150, 150, 160)
            d.text((max(16, tx), ty), s, font=f, fill=tuple(int(c * al) for c in col))
            if lane == "b" and u > (1.17 if i == 0 else 0.42):           # barrato quando lo spezza
                d.line([(max(16, tx) - 4, ty + 15), (max(16, tx) + mc.text_w(s, f) + 4, ty + 15)], fill=tuple(int(c * al) for c in BLUE), width=4)

# ------------------------------------------------ testi
def texts(d, t):
    f0 = mc.font(36); s = C["intestazione"]; d.text(((W - mc.text_w(s, f0)) / 2, 150), s, font=f0, fill=BLUE)
    f1 = mc.font(46, mc.INTER); y = 214
    for ln in C["frase"].split("|"):
        d.text(((W - mc.text_w(ln, f1)) / 2, y), ln, font=f1, fill=WHITE); y += 64
    if t < T["fine"]:
        yr = 1 + int(9 * ease(min(1, t / (TOPP - 0.2)))) ; s = f"YEAR {yr}"
        f2 = mc.font(36); al = ease(t / 0.3)
        d.text(((W - mc.text_w(s, f2)) / 2, 380), s, font=f2, fill=tuple(int(c * al) for c in (165, 165, 175)))
    else:
        al = ease((t - T["fine"]) / 0.35); f2 = mc.font(46, mc.INTER); s = C["finale"]
        d.text(((W - mc.text_w(s, f2)) / 2, 372), s, font=f2, fill=tuple(int(c * al) for c in WHITE))
    if t >= T["domanda"]:
        al = ease((t - T["domanda"]) / 0.35); f3 = mc.font(46, mc.INTER); s = C["domanda"]
        d.text(((W - mc.text_w(s, f3)) / 2, 440), s, font=f3, fill=tuple(int(c * al) for c in BLUE))
    f4 = mc.font(28, mc.INTER); s = "@mentality.toons"
    d.text(((W - mc.text_w(s, f4)) / 2, 1760), s, font=f4, fill=(95, 95, 105))

# ------------------------------------------------ fotogramma
_pw = pose_w(TOPP - 1 / FPS); BX_TOPP = _pw["foot_f"][0] - 120 - ball_r(TOPP)

def frame(t):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    gl = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(gl)
    # corsia blu
    ground(d, GY["b"], off("b", t)); draw_door(d, g, t, GY["b"])
    Pb = pose_b(t); M.draw(d, Pb, BLUE, glow=g); link_fx(d, t, Pb, "b")
    # corsia bianca
    ground(d, GY["w"], off("w", t)); draw_door(d, g, t, GY["w"])
    Pw = pose_w(t); ank = Pw["foot_f"]; r = ball_r(t)
    bx = ball_x(t, ank); by = GY["w"] - r
    slack = 26 if t < TOPP + 0.3 else max(0, 26 - 60 * (t - TOPP - 0.3))
    if t >= T["strattone"]: slack = 0 if t < T["strattone"] + 0.25 else 18
    if t < TOPP:                                                         # segni di trascinamento
        for k in range(6): d.line([(bx + 20 + k * 26, GY["w"] + 3), (bx + 34 + k * 26, GY["w"] + 3)], fill=(110, 110, 118), width=2)
    draw_chain(d, (ank[0] - 4, ank[1] - 6), (bx + r * 0.7, by + r * 0.2), n_links(t), slack)
    d.ellipse([bx - r, by - r, bx + r, by + r], fill=(58, 58, 64), outline=IRON, width=4)
    d.ellipse([bx - r * 0.55, by - r * 0.6, bx - r * 0.15, by - r * 0.25], fill=(90, 90, 98))
    M.draw(d, Pw, WHITE, glow=g); link_fx(d, t, Pw, "w")
    gl = gl.filter(ImageFilter.GaussianBlur(18))
    img = Image.fromarray(np.minimum(255, np.asarray(img, np.int16) + np.asarray(gl, np.int16)).astype(np.uint8))
    texts(ImageDraw.Draw(img), t)
    return img

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    mc.render(OUT, DUR, frame)
    ev = [(0.0, mc.s_hum(DUR, 0.035, 50))]
    for i, (a, s) in enumerate(LINKS):
        ev += [(a, mc.s_click(0.45)), (a + 0.02, mc.s_tok(1200, 0.03, 0.18))]
        br = 1.17 if i == 0 else 0.42
        ev += [(a + br, mc.s_crack(0.55)), (a + br + 0.02, mc.s_tok(1500, 0.03, 0.15))]
    for k in range(int(TOPP * 2.2)): ev.append((0.3 + k / 2.2, mc.s_tok(140, 0.05, 0.05 + 0.012 * k)))   # la palla che striscia
    ev += [(TOPP, mc.s_chime(0.4, 990)), (TOPP + 0.05, mc.s_rise(1.2, 0.3, 330, 660))]
    for k in range(int((TCLOSE - TOPP - 0.25) * 12)): ev.append((TOPP + 0.25 + k / 12, mc.s_tok(260, 0.03, 0.1)))  # serranda
    ev += [(TCLOSE, mc.s_thud(1.0, 70)), (T["strattone"], mc.s_crack(0.9)), (T["strattone"] + 0.45, mc.s_thud(0.9, 60)),
           (T["blu_arriva"], mc.s_rise(2.0, 0.4)), (T["fine"], mc.s_pop(0.3, 700)), (T["domanda"], mc.s_chime(0.35, 660))]
    wav = OUT.replace(".mp4", "_audio.wav"); tmp = OUT.replace(".mp4", "_muto.mp4")
    os.rename(OUT, tmp); mc.mixdown(DUR, ev, wav); mc.mux(tmp, wav, OUT); os.remove(tmp); os.remove(wav)
    print("ok", OUT)

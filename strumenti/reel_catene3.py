#!/usr/bin/env python3
"""Reel B in inglese "Chains of habit" v3 – 2/12, lezione di Warren Buffett (UF 1998), omini articolati.

Note del titolare sulla v2: più animazione; le cattive abitudini arrivano in modo visibile e violento;
chi le spezza lo fa in modo spettacolare; chi le tiene rallenta fino a non riuscire più a muoversi e non
arriva nemmeno vicino alla porta (non ci sbatte contro).
- Tutti e due partono di corsa. Ogni pochi secondi, nello stesso istante in entrambe le corsie, una manetta
  con un pezzo di catena arriva da dietro, velocissima, con la scritta dell'abitudine, e si chiude sulla
  caviglia (lampo, scossa della corsia).
- Sopra (blu): un calcio all'indietro mentre corre, la manetta esplode in schegge e scintille, la scritta
  barrata vola via; a ogni anello spezzato accelera (linee di velocità).
- Sotto (bianco): la manetta resta, la catena si allunga, la palla cresce, lui rallenta fino a fermarsi.
- Anno 10: le porte OPPORTUNITY si accendono. Il blu ci entra di corsa e sparisce nella luce; il bianco,
  fermo lontano, allunga la mano mentre la serranda si chiude.
Testi e tempi nel JSON. Uso: python3 reel_catene3.py contenuto.json uscita.mp4 [secondo -> png]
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
WHITE = (245, 245, 245); BLUE = (77, 163, 255); GOLD = (255, 196, 100); IRON = (140, 140, 150)
HOT = (255, 120, 60)
SC = 0.98
GY = {"b": 960, "w": 1500}
LINKS = C["anelli"]; NL = len(LINKS)
TOPP, TIN, TCLOSE = T["porta"], T["dentro"], T["chiuso"]
DOOR = (800, 920); DOORH = 360
STEP = 70 * SC

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)
def n_links(t): return sum(1 for a, _ in LINKS if a <= t)
def clamp_time(a): return a + 0.22                               # la manetta arriva 0,22 s dopo la partenza

# ------------------------------------------------ velocità (px/s nel mondo) e posizione sullo schermo
def v_b(t):
    if t >= TIN: return 0.0
    return 330 + 16 * sum(1 for a, _ in LINKS if clamp_time(a) + 0.35 <= t)
def v_w(t):
    if t >= TOPP: return 6.0 if t < TOPP + 1.0 else 0.0
    n = sum(1 for a, _ in LINKS if clamp_time(a) <= t)
    return 330 * max(0.03, 1 - 0.108 * n) ** 1.15

def integ(f):
    xs = [0.0]; dt = 1 / 240
    for k in range(int(DUR * 240) + 2): xs.append(xs[-1] + f(k * dt) * dt)
    return lambda t: xs[min(len(xs) - 1, max(0, int(t * 240)))]
WB, WWX = integ(v_b), integ(v_w)

def xs_b(t):                                                     # posizione sullo schermo
    if t < TOPP: return 430 + 190 * (t / TOPP) ** 1.25
    return 620 + (WB(t) - WB(TOPP))
def xs_w(t):
    if t < TOPP: return 440 - 140 * (t / TOPP) ** 1.5
    return 300 + (WWX(t) - WWX(TOPP))

HB = [(i * STEP, GY["b"]) for i in range(600)]; HW = [(i * STEP, GY["w"]) for i in range(600)]

def gait_at(holds, wx, run, kind, tired=0.0):
    P = M.gait(holds, 1.2 + wx / STEP, 1, SC, lean=0.34 if run else 0.1 + 0.3 * tired, lift=(48 if run else 26) * (1 - 0.7 * tired),
               kind=kind, arm_amp=(0.95 if run else 0.5) * (1 - 0.6 * tired))
    return P

# ------------------------------------------------ pose
def pose_b(t):
    gy = GY["b"]; wx = WB(t)
    P = gait_at(HB, wx, True, "focus")
    for a, _ in LINKS:                                           # calcio all'indietro che spezza la manetta
        u = (t - clamp_time(a) - 0.05) / 0.32
        if 0 <= u <= 1:
            k = math.sin(u * math.pi)
            hip = P["hip"]
            K = M.build(hip, 1, SC, 0.42, feet=((hip[0] + 30 * SC, gy), (hip[0] - 150 * SC, gy - 120 * SC)),
                        arms=((-0.9, 0.5), (0.9, 0.4)), kind="angry")
            P = M.lerp_pose(P, K, k)
    if t >= TIN - 0.25: P = dict(P); P["kind"] = "big"
    return M.move_pose(P, (xs_b(t) - wx - 1.2 * STEP, 0))

def pose_w(t):
    gy = GY["w"]; wx = WWX(t); n = n_links(t)
    tired = min(1.0, n / NL)
    if t < TOPP:
        run = n < 4
        P = gait_at(HW, wx, run, "focus" if n < 3 else ("tired" if n < 6 else "strain"), tired=0 if run else tired)
    else:                                                        # non riesce più a muoversi: tira, allunga la mano
        x = wx; hip = (x - 30 * SC, gy - M.LEG * 0.88 * SC)
        pull = 0.5 + 0.5 * math.sin((t - TOPP) * 5)
        reach = ease((t - TOPP - 0.8) / 0.8)
        P = M.build(hip, 1, SC, 0.55 + 0.08 * pull, feet=((x + 40 * SC, gy), (x - 40 * SC, gy)),
                    arms=((1.0 + 0.6 * reach, 0.2 - 0.15 * reach), (0.4 + 0.3 * pull, 0.6)), kind="strain" if t < TCLOSE else "worried")
        P = M.move_pose(P, (2.5 * math.sin(t * 31) * (1 - reach * 0.5), 0))
    return M.move_pose(P, (xs_w(t) - wx - (1.2 * STEP if t < TOPP else 0), 0))

# ------------------------------------------------ disegni
def ground(d, gy, o, a=1.0):
    d.line([(0, gy), (W, gy)], fill=(84, 84, 92), width=4)
    for k in range(-1, 16):
        x = k * 80 - (o % 80)
        d.line([(x, gy + 16), (x + 30, gy + 16)], fill=(46, 46, 52), width=4)
        d.line([(x + 44, gy + 36), (x + 62, gy + 36)], fill=(32, 32, 38), width=3)

def speed_lines(d, x, gy, t, amount):
    if amount <= 0: return
    rg = random.Random(int(t * 15))
    for k in range(int(4 + 6 * amount)):
        y = gy - rg.uniform(40, 300) * SC; L = rg.uniform(60, 160) * amount
        x0 = x - rg.uniform(70, 140)
        d.line([(x0 - L, y), (x0, y)], fill=(60, 110, 170), width=3)

def shackle(d, c, r, col=IRON, w=7, tail=0):
    d.ellipse([c[0] - r * 1.15, c[1] - r * 0.75, c[0] + r * 1.15, c[1] + r * 0.75], outline=col, width=w)
    for k in range(tail):                                        # pezzo di catena che segue
        p = (c[0] - r * 1.4 - k * 22, c[1] + 4 + 3 * math.sin(k))
        rw, rh = (11, 6) if k % 2 else (6, 10)
        d.ellipse([p[0] - rw, p[1] - rh, p[0] + rw, p[1] + rh], outline=col, width=4)

def draw_chain(d, a, b, n, slack):
    w = 3 + 0.9 * n
    L = math.dist(a, b); k = max(4, int(L / (10 + w * 1.5)))
    mid = ((a[0] + b[0]) / 2, max(a[1], b[1]) + slack)
    for i in range(k):
        q = (i + 0.5) / k
        x = (1 - q) ** 2 * a[0] + 2 * (1 - q) * q * mid[0] + q * q * b[0]
        y = (1 - q) ** 2 * a[1] + 2 * (1 - q) * q * mid[1] + q * q * b[1]
        rw, rh = (6 + w, 3 + w * 0.55) if i % 2 else (3 + w * 0.5, 5 + w * 0.8)
        d.ellipse([x - rw, y - rh, x + rw, y + rh], outline=IRON, width=max(2, int(1.5 + w * 0.35)))

def ball_r(t): return 12 + 74 * ease(sum(1 for a, _ in LINKS if clamp_time(a) <= t) / NL)

def draw_door(d, g, t, gy, lane):
    if t < TOPP: return
    a = ease((t - TOPP) / 0.4); x0, x1 = DOOR; top = gy - DOORH
    flash = 0.0
    if lane == "b" and TIN - 0.1 <= t < TIN + 0.6: flash = math.sin((t - TIN + 0.1) / 0.7 * math.pi)
    g.rectangle([x0 - 40, top - 40, x1 + 40, gy], fill=tuple(int(c * a * (0.55 + 0.6 * flash)) for c in GOLD))
    d.rectangle([x0, top, x1, gy], fill=tuple(int(c * a) for c in (255, 220, 150)))
    if lane == "w":
        shut = ease((t - TOPP - 1.6) / (TCLOSE - TOPP - 1.6)); sy = top + DOORH * shut
        for yy in range(int(top), int(sy), 14):
            d.rectangle([x0, yy, x1, min(sy, yy + 12)], fill=(96, 96, 104)); d.line([(x0, yy + 12), (x1, yy + 12)], fill=(60, 60, 66), width=2)
    for xx in (x0 - 14, x1):
        d.rectangle([xx, top - 14, xx + 14, gy], fill=tuple(int(c * a) for c in (150, 150, 160)))
    d.rectangle([x0 - 14, top - 28, x1 + 14, top - 14], fill=tuple(int(c * a) for c in (150, 150, 160)))
    f = mc.font(30); s = C["porta_testo"]
    d.text(((x0 + x1) / 2 - mc.text_w(s, f) / 2, top - 74), s, font=f, fill=tuple(int(c * a) for c in GOLD))

def habit_fx(d, t, P, lane, shake):
    """Arrivo della manetta, aggancio; per il blu: esplosione in schegge."""
    fb = mc.font(46, mc.INTER)
    for i, (a, s) in enumerate(LINKS):
        u = t - a; tc = clamp_time(a) - a
        if u < 0 or u > 1.6: continue
        ank = P["foot_f"]; c_end = (ank[0], ank[1] - 8)
        if u < tc:                                               # vola da dietro, con scia
            q = (u / tc) ** 1.6; c = (c_end[0] - 520 * (1 - q), c_end[1] - 260 * (1 - q) * (1 - q))
            for k in range(5):
                qq = max(0, q - 0.06 * (k + 1)); cc = (c_end[0] - 520 * (1 - qq), c_end[1] - 260 * (1 - qq) ** 2)
                d.ellipse([cc[0] - 10, cc[1] - 6, cc[0] + 10, cc[1] + 6], fill=(70 - 10 * k, 50 - 8 * k, 46 - 8 * k))
            shackle(d, c, 18, HOT, 8, tail=4)
        else:
            v = u - tc
            if v < 0.14:                                         # lampo dell'aggancio
                r = 30 + 160 * v
                d.ellipse([c_end[0] - r, c_end[1] - r * 0.6, c_end[0] + r, c_end[1] + r * 0.6], outline=(255, 200, 150), width=5)
            if lane == "w" or v < 0.2:
                if lane == "b": shackle(d, c_end, 16, IRON, 7, tail=2)
            elif lane == "b" and v < 1.1:                        # esplode
                k = (v - 0.2) / 0.9; rg = random.Random(i * 13 + 5)
                for j in range(10):
                    ang = rg.uniform(-3.0, -0.2); sp = rg.uniform(250, 620)
                    p = (c_end[0] - 40 + math.cos(ang) * sp * k, c_end[1] + math.sin(ang) * sp * k + 700 * k * k)
                    if p[1] > GY["b"] + 30: continue
                    rot = rg.uniform(0, 6) + 14 * k
                    L = rg.uniform(9, 18)
                    d.line([(p[0] - L * math.cos(rot), p[1] - L * math.sin(rot)), (p[0] + L * math.cos(rot), p[1] + L * math.sin(rot))],
                           fill=IRON, width=6)
                for j in range(16):                              # scintille
                    ang = rg.uniform(-3.1, 0.1); sp = rg.uniform(300, 900)
                    p = (c_end[0] - 30 + math.cos(ang) * sp * k * 0.7, c_end[1] + math.sin(ang) * sp * k * 0.7 + 300 * k * k)
                    if k < 0.6 and p[1] < GY["b"] + 30: d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=(255, 220, 120))
        # scritta dell'abitudine, grande, sopra la testa che arriva con la manetta
        al = ease(u / 0.12) * (1 - ease((u - (0.62 if lane == "w" else 0.75)) / 0.2))
        if al <= 0: continue
        hx = P["head"][0]; hy = P["head"][1] - 120
        x = min(max(30, hx - mc.text_w(s, fb) / 2 - 60), W - 30 - mc.text_w(s, fb)); y = hy
        if lane == "b" and u > tc + 0.2:
            k = ease((u - tc - 0.2) / 0.55); x -= 260 * k; y -= 120 * k
            col = tuple(int(c * al) for c in (200, 200, 210))
            d.text((x, y), s, font=fb, fill=col)
            d.line([(x - 6, y + 30), (x + mc.text_w(s, fb) + 6, y + 26)], fill=tuple(int(c * al) for c in BLUE), width=7)
        else:
            d.text((x, y), s, font=fb, fill=tuple(int(c * al) for c in HOT))

def texts(d, t):
    f0 = mc.font(36); s = C["intestazione"]; d.text(((W - mc.text_w(s, f0)) / 2, 150), s, font=f0, fill=BLUE)
    f1 = mc.font(46, mc.INTER); y = 214
    for ln in C["frase"].split("|"):
        d.text(((W - mc.text_w(ln, f1)) / 2, y), ln, font=f1, fill=WHITE); y += 64
    if t < T["fine"]:
        yr = 1 + int(9 * min(1, t / TOPP)); s = f"YEAR {yr}"; f2 = mc.font(36)
        d.text(((W - mc.text_w(s, f2)) / 2, 380), s, font=f2, fill=(165, 165, 175))
    else:
        al = ease((t - T["fine"]) / 0.35); f2 = mc.font(46, mc.INTER); s = C["finale"]
        d.text(((W - mc.text_w(s, f2)) / 2, 372), s, font=f2, fill=tuple(int(c * al) for c in WHITE))
    if t >= T["domanda"]:
        al = ease((t - T["domanda"]) / 0.35); f3 = mc.font(46, mc.INTER); s = C["domanda"]
        d.text(((W - mc.text_w(s, f3)) / 2, 440), s, font=f3, fill=tuple(int(c * al) for c in BLUE))
    f4 = mc.font(28, mc.INTER); s = "@mentality.toons"
    d.text(((W - mc.text_w(s, f4)) / 2, 1760), s, font=f4, fill=(95, 95, 105))

def lane_shake(t):
    for a, _ in LINKS:
        v = t - clamp_time(a)
        if 0 <= v < 0.2: return 9 * math.sin(v * 90) * (1 - v / 0.2)
    return 0.0

_p = pose_w(TOPP - 1 / FPS); BALL_X = _p["foot_f"][0] - 110 - ball_r(TOPP)

def frame(t):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    gl = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(gl)
    sh = lane_shake(t)
    # ---------------- corsia blu
    ob = WB(t) - xs_b(t) if t < TOPP else WB(TOPP) - xs_b(TOPP)
    ground(d, GY["b"], ob); draw_door(d, g, t, GY["b"], "b")
    Pb = pose_b(t)
    boost = 0.0
    for a, _ in LINKS:
        v = t - clamp_time(a) - 0.35
        if 0 <= v < 0.9: boost = max(boost, 1 - v / 0.9)
    if t < TIN: speed_lines(d, Pb["hip"][0], GY["b"], t, 0.35 + 0.65 * boost)
    if t < TIN + 0.35:
        if t < TIN - 0.05:
            M.draw(d, Pb, BLUE, glow=g)
        else:                                                    # entra nella luce
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); M.draw(ImageDraw.Draw(lay), Pb, BLUE)
            al = 1 - ease((t - TIN + 0.05) / 0.4)
            lay.putalpha(lay.getchannel("A").point(lambda v_: int(v_ * al)))
            img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img)
    habit_fx(d, t, Pb, "b", 0)
    # ---------------- corsia bianca
    ow = WWX(t) - xs_w(t) if t < TOPP else WWX(TOPP) - xs_w(TOPP)
    ground(d, GY["w"], ow); draw_door(d, g, t, GY["w"], "w")
    Pw = pose_w(t); Pw = M.move_pose(Pw, (sh, 0)); ank = Pw["foot_f"]
    r = ball_r(t); n = sum(1 for a, _ in LINKS if clamp_time(a) <= t)
    if n > 0:
        bx = ank[0] - 110 - r if t < TOPP else BALL_X; by = GY["w"] - r
        if t < TOPP:
            for k in range(7): d.line([(bx + 18 + k * 24, GY["w"] + 3), (bx + 30 + k * 24, GY["w"] + 3)], fill=(110, 110, 118), width=2)
        draw_chain(d, (ank[0] - 4, ank[1] - 6), (bx + r * 0.75, by + r * 0.2), n, 22 if t < TOPP else 4)
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=(58, 58, 64), outline=IRON, width=4)
        d.ellipse([bx - r * 0.55, by - r * 0.6, bx - r * 0.15, by - r * 0.25], fill=(90, 90, 98))
        shackle(d, (ank[0], ank[1] - 8), 16, IRON, 7)
    M.draw(d, Pw, WHITE, glow=g)
    habit_fx(d, t, Pw, "w", sh)
    gl = gl.filter(ImageFilter.GaussianBlur(18))
    img = Image.fromarray(np.minimum(255, np.asarray(img, np.int16) + np.asarray(gl, np.int16)).astype(np.uint8))
    texts(ImageDraw.Draw(img), t)
    return img

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    mc.render(OUT, DUR, frame)
    ev = [(0.0, mc.s_hum(DUR, 0.035, 50))]
    for k in range(int(TIN * 4.6)): ev.append((k / 4.6, mc.s_tok(190, 0.04, 0.07)))          # passi di corsa
    for i, (a, s) in enumerate(LINKS):
        tc = clamp_time(a)
        ev += [(a, mc.s_whoosh(0.22, 0.4)), (tc, mc.s_thud(0.7, 90)), (tc + 0.01, mc.s_tok(1300, 0.04, 0.35)),
               (tc + 0.2, mc.s_crack(0.8)), (tc + 0.22, mc.s_tok(1700, 0.03, 0.2))]
    for k in range(int(TOPP * 1.5)): ev.append((0.6 + k / 1.5, mc.s_tok(120, 0.06, 0.05 + 0.012 * k)))  # la palla che striscia
    ev += [(TOPP, mc.s_chime(0.4, 990)), (TOPP + 0.05, mc.s_rise(1.4, 0.3, 330, 660)), (TIN, mc.s_rise(2.0, 0.45, 440, 880))]
    for k in range(int((TCLOSE - TOPP - 1.6) * 12)): ev.append((TOPP + 1.6 + k / 12, mc.s_tok(260, 0.03, 0.1)))
    ev += [(TCLOSE, mc.s_thud(1.0, 70)), (T["fine"], mc.s_pop(0.3, 700)), (T["domanda"], mc.s_chime(0.35, 660))]
    wav = OUT.replace(".mp4", "_audio.wav"); tmp = OUT.replace(".mp4", "_muto.mp4")
    os.rename(OUT, tmp); mc.mixdown(DUR, ev, wav); mc.mux(tmp, wav, OUT); os.remove(tmp); os.remove(wav)
    print("ok", OUT)

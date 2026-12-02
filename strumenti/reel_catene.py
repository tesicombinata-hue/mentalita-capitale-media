#!/usr/bin/env python3
"""Reel B in inglese "The chains of habit" – 2/12, il giorno dopo la morte di Warren Buffett.

Metafora della frase di Buffett agli studenti della University of Florida (15/10/1998, trascrizione
verificata): "The chains of habit are too light to be felt until they are too heavy to be broken."
Due compagni di classe a 20 anni, il contatore degli anni corre fino a 40.
- A sinistra (bianco): ogni giorno un anello sottile alla caviglia ("SNOOZE", "LATER", "JUST ONE").
  Non lo sente; la palla di ferro cresce, lui rallenta, a 40 anni non riesce più a muoversi.
- A destra (blu): gli anelli sono abitudini buone ("READ", "SHOW UP") che diventano i pioli di una
  scala: lui sale.
Finale sulla scena: la frase di Buffett, la firma e la domanda. Testi e tempi nel JSON.
Uso: python3 reel_catene.py contenuto.json uscita.mp4 [secondo -> png]
"""
import json, math, sys, os, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import motore_mc as mc

C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H = 1080, 1920
DUR = C["durata"]; TQ = C["frase_t"]; TSTOP = C["fermo_t"]; TSIT = C["seduto_t"]
WHITE = (245, 245, 245); BLUE = (77, 163, 255); GREY = (120, 120, 130); IRON = (150, 150, 158)
GY = 1380                                   # terreno
XL, XR = 300, 760                           # i due compagni
TICK = C["ogni"]                            # un anello ogni TICK secondi
T1 = C["inizio"]

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)
def links(t): return 0 if t < T1 else int((min(t, TQ) - T1) / TICK) + 1
def age(t): return int(20 + 20 * ease(min(1.0, max(0.0, (t - T1) / (TQ - 0.4 - T1)))) + 1e-6)
def speed(t):                               # velocità del passo di chi ha la catena
    return max(0.0, 1.0 - max(0.0, t - T1) / (TSTOP - T1)) ** 1.3

def line(d, a, b, w, col):
    d.line([a, b], fill=col, width=int(w))
    for P in (a, b): d.ellipse([P[0] - w / 2, P[1] - w / 2, P[0] + w / 2, P[1] + w / 2], fill=col)

def head(d, c, r, kind, col):
    X, Y = c; d.ellipse([X - r, Y - r, X + r, Y + r], fill=col)
    k = (0, 0, 0); lw = 4; ey = Y - r * 0.12; er = r * 0.11
    for ex in (X - r * 0.36, X + r * 0.36):
        if kind in ("strain", "sad"): d.line([(ex - er * 1.4, ey), (ex + er * 1.4, ey)], fill=k, width=lw)
        else: d.ellipse([ex - er, ey - er * 1.2, ex + er, ey + er * 1.2], fill=k)
    my = Y + r * 0.38
    if kind == "smile": d.arc([X - r * 0.4, my - r * 0.35, X + r * 0.4, my + r * 0.15], 20, 160, fill=k, width=lw)
    elif kind in ("strain", "sad"): d.arc([X - r * 0.3, my - r * 0.05, X + r * 0.3, my + r * 0.4], 200, 340, fill=k, width=lw)
    else: d.line([(X - r * 0.25, my), (X + r * 0.25, my)], fill=k, width=lw)

def walker(d, x, gy, phase, amp, col, kind, lean=0.0):
    """Omino che cammina sul posto. amp 0 = fermo. Restituisce la caviglia sinistra."""
    hip = (x + lean * 0.4, gy - 150); sh = (x + lean, gy - 290)
    line(d, sh, hip, 20, col)
    ank = None
    for s in (-1, 1):
        sw = math.sin(phase + (0 if s < 0 else math.pi)) * amp
        foot = (x + sw * 45, gy - 6 - max(0, math.cos(phase + (0 if s < 0 else math.pi))) * 18 * amp)
        line(d, hip, foot, 14, col)
        if s < 0: ank = foot
        hand = (x + lean + -sw * 40, sh[1] + 125)
        line(d, (x + lean, sh[1] + 6), hand, 14, col)
    head(d, (x + lean, gy - 330), 36, kind, col)
    return ank

def sitter(d, x, gy, col, kind):
    hip = (x, gy - 40); sh = (x - 10, gy - 175)
    line(d, sh, hip, 20, col)
    for s in (-1, 1):
        line(d, hip, (x + 70 + s * 8, gy - 50), 14, col); line(d, (x + 70 + s * 8, gy - 50), (x + 78 + s * 8, gy - 6), 14, col)
        line(d, (x - 10, sh[1] + 6), (x + 30 + s * 6, gy - 70), 14, col)
    head(d, (x - 14, gy - 215), 36, kind, col)
    return (x + 70, gy - 10)

def climber(d, x, gy, phase, col, kind, arms_up=0.0):
    """Omino sulla scala, di fronte: braccia ai pioli, gambe alternate."""
    hip = (x, gy - 150); sh = (x, gy - 290)
    line(d, sh, hip, 20, col)
    for s in (-1, 1):
        lift = max(0, math.sin(phase + (0 if s < 0 else math.pi))) * 30
        line(d, hip, (x + s * 32, gy - 6 - lift), 14, col)
        hy = sh[1] - 40 - 60 * lift / 30 if arms_up <= 0 else sh[1] + 120 - 260 * arms_up
        line(d, (x + s * 12, sh[1] + 6), (x + s * (48 + 30 * arms_up), hy), 14, col)
    head(d, (x, gy - 330), 36, kind, col)

def chain(d, a, b, n):
    """Catena dalla caviglia alla palla: anelli che si ispessiscono con n."""
    w = 2 + min(10, n * 0.35)
    L = math.dist(a, b); k = max(3, int(L / (12 + w)))
    for i in range(k):
        p = (a[0] + (b[0] - a[0]) * (i + 0.5) / k, a[1] + (b[1] - a[1]) * (i + 0.5) / k)
        rw, rh = (7 + w, 4 + w * 0.6) if i % 2 else (4 + w * 0.6, 7 + w)
        d.ellipse([p[0] - rw, p[1] - rh, p[0] + rw, p[1] + rh], outline=IRON, width=max(2, int(w * 0.5)))

TAGS_L = C["anelli_sx"]; TAGS_R = C["anelli_dx"]

def frame(t):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    n = links(t); sp = speed(t)
    # terreno che scorre sotto chi cammina (sinistra) e scala a destra
    d.line([(0, GY), (W, GY)], fill=(70, 70, 78), width=4)
    off = (t * 140 * (0.3 + 0.7 * sp)) if t < TSTOP else (TSTOP * 140 * 0.3)
    for k in range(12):
        x = (k * 110 - off) % (W // 2 + 120) - 60
        d.line([(x, GY + 14), (x + 40, GY + 14)], fill=(45, 45, 52), width=4)
    # ---------- sinistra: palla e catena ----------
    r = 6 + 84 * ease(min(1.0, n / max(1, links(TQ))))
    ball = (XL - 150 - r * 0.3, GY - r)
    phase = t * 7 * (0.25 + 0.75 * sp)
    if t < TSIT:
        kind = "neutral" if t < TSTOP - 2.5 else "strain"
        lean = 0 if t < TSTOP else 22 * math.sin(min(1, (t - TSTOP) / 0.4) * math.pi / 2)
        amp = 0.9 * sp if t < TSTOP else 0.35 * abs(math.sin((t - TSTOP) * 9))
        ank = walker(d, XL, GY, phase, amp, WHITE, kind, lean)
    else:
        ank = sitter(d, XL, GY, WHITE, "sad")
    chain(d, ank, (ball[0] + r * 0.6, ball[1] + r * 0.4), n)
    d.ellipse([ball[0] - r, ball[1] - r, ball[0] + r, ball[1] + r], fill=(60, 60, 66), outline=IRON, width=4)
    # ---------- destra: scala blu che cresce ----------
    RUNG = 36; top = GY - n * RUNG * 0.33
    rails = [(XR - 70, GY), (XR + 70, GY)]
    if n > 0:
        for rx in (XR - 70, XR + 70): d.line([(rx, GY), (rx, top)], fill=BLUE, width=8)
        for k in range(int(n * 0.33) + 1):
            y = GY - k * RUNG
            if y >= top: d.line([(XR - 70, y), (XR + 70, y)], fill=BLUE, width=7)
    climb = 0 if t < T1 + 0.6 else 1
    feet = GY if not climb else max(top + 20, GY - (n * RUNG * 0.33) + 20)
    feet = min(GY, feet)
    if t >= TQ: climber(d, XR, feet, 0, BLUE, "smile", arms_up=ease((t - TQ) / 0.5))
    elif climb: climber(d, XR, feet, t * 6, BLUE, "smile")
    else: walker(d, XR, GY, t * 7, 0.9, BLUE, "smile")
    # etichette degli anelli appena aggiunti
    fnt = mc.font(26)
    if T1 <= t < TQ:
        i = n - 1; u = (t - T1) - i * TICK
        if u < TICK * 0.9:
            al = ease(u / 0.08) * (1 - ease((u - TICK * 0.6) / 0.2))
            sL = TAGS_L[i % len(TAGS_L)]; sR = TAGS_R[i % len(TAGS_R)]
            d.text((max(24, ank[0] - 70 - mc.text_w(sL, fnt)), ank[1] - 110 - 30 * u), sL, font=fnt, fill=tuple(int(c * al) for c in (190, 190, 198)))
            d.text((XR + 90, top - 20 - 30 * u), sR, font=fnt, fill=tuple(int(c * al) for c in BLUE))
    # nomi sotto
    fnt2 = mc.font(28)
    for x, s, col in ((XL, C["nomi"][0], (215, 215, 220)), (XR, C["nomi"][1], BLUE)):
        d.text((x - mc.text_w(s, fnt2) / 2, GY + 40), s, font=fnt2, fill=col)
    # testa: intestazione, didascalie, età
    fh = mc.font(40); s = C["intestazione"]
    d.text(((W - mc.text_w(s, fh)) / 2, 140), s, font=fh, fill=BLUE)
    for s, a, b in C["testi"]:
        if not (a <= t < b): continue
        al = (1.0 if a == 0 else ease((t - a) / 0.25)) * ((1 - ease((t - (b - 0.25)) / 0.25)) if b < DUR else 1.0)
        f = mc.font(54, mc.INTER); y = 220
        for ln in s.split("|"):
            d.text(((W - mc.text_w(ln, f)) / 2, y), ln, font=f, fill=tuple(int(c * al) for c in WHITE)); y += 70
    if t < TQ:
        f = mc.font(40); s = f"AGE {age(t)}"; al = ease(t / 0.3)
        d.text(((W - mc.text_w(s, f)) / 2, 420), s, font=f, fill=tuple(int(c * al) for c in (170, 170, 180)))
    else:
        al = ease((t - TQ) / 0.35); f = mc.font(46, mc.INTER); y = 220
        for ln in C["frase"].split("|"):
            d.text(((W - mc.text_w(ln, f)) / 2, y), ln, font=f, fill=tuple(int(c * al) for c in WHITE)); y += 62
        f2 = mc.font(36, mc.INTER); s = C["firma"]; al2 = ease((t - TQ - 0.3) / 0.3)
        d.text(((W - mc.text_w(s, f2)) / 2, y + 12), s, font=f2, fill=tuple(int(c * al2) for c in BLUE))
        f3 = mc.font(44, mc.INTER); s = C["domanda"]; al3 = ease((t - C["domanda_t"]) / 0.3)
        d.text(((W - mc.text_w(s, f3)) / 2, y + 80), s, font=f3, fill=tuple(int(c * al3) for c in BLUE))
    f = mc.font(28, mc.INTER); s = "@mentality.toons"
    d.text(((W - mc.text_w(s, f)) / 2, 1760), s, font=f, fill=(95, 95, 105))
    return img

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    mc.render(OUT, DUR, frame)
    ev = [(0.0, mc.s_hum(DUR, 0.04, 50))]
    for i in range(links(TQ - 0.01)):
        tt = T1 + i * TICK
        ev.append((tt, mc.s_click(0.18 + 0.5 * i / max(1, links(TQ)))))
        ev.append((tt + 0.02, mc.s_tok(900, 0.03, 0.08)))
    for s, a, b in C["testi"]: ev.append((a, mc.s_pop(0.25, 800)))
    ev += [(TSTOP, mc.s_thud(0.9, 55)), (TSTOP + 0.45, mc.s_thud(0.7, 60)), (TSIT, mc.s_thud(0.8, 50)),
           (TQ, mc.s_rise(2.2, 0.4)), (C["domanda_t"], mc.s_chime(0.35, 660))]
    wav = OUT.replace(".mp4", "_audio.wav"); tmp = OUT.replace(".mp4", "_muto.mp4")
    os.rename(OUT, tmp); mc.mixdown(DUR, ev, wav); mc.mux(tmp, wav, OUT); os.remove(tmp); os.remove(wav)
    print("ok", OUT)

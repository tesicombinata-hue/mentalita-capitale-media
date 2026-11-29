#!/usr/bin/env python3
"""Omino articolato di profilo (29/11): ginocchia e gomiti, IK delle gambe, passo vero (anche sulle scale),
arti affusolati con contorno, scarpe, collo, viso di profilo con espressioni, alone luminoso.

Una posa è un dizionario di punti (coordinate mondo): hip, sh, head, knee_n/foot_n/toe_n (gamba vicina),
knee_f/foot_f/toe_f (lontana), elb_n/hand_n, elb_f/hand_f + facing (+1 destra, -1 sinistra) + ang (rotazione
del corpo, radianti) + s (scala). Le pose si possono mescolare con lerp_pose() per transizioni morbide.
"""
import math
from PIL import ImageDraw

THIGH, SHIN, TORSO, NECK, HEAD, UPARM, FOREARM, SHOE = 92, 90, 112, 12, 29, 66, 62, 26
LEG = THIGH + SHIN

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def lerp(a, b, k): return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
def rot(v, a): c, s = math.cos(a), math.sin(a); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)
def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])

def ik(a, c, l1, l2, sign):
    """Ginocchio/gomito tra a e c; se c è troppo lontano il punto finale viene avvicinato (arto teso)."""
    d = dist(a, c); dx, dy = sub(c, a)
    if d < 1e-6: return add(a, (0, l1)), c
    u = (dx / d, dy / d)
    if d > l1 + l2 - 0.5:
        d = l1 + l2 - 0.5; c = add(a, mul(u, d))
    cosA = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    return add(a, mul(rot(u, sign * math.acos(cosA)), l1)), c

def build(hip, facing, s=1.0, lean=0.0, feet=None, hands=None, arms=None, kind="neutral", head_tilt=0.0, knee_up=False):
    """Costruisce una posa. feet = (vicino, lontano) punti di appoggio; hands = (vicina, lontana) bersagli, oppure
    arms = ((spalla, gomito) vicino, (spalla, gomito) lontano) angoli in radianti (0 = giù, + = avanti)."""
    f = facing
    sh = add(hip, mul((f * math.sin(lean), -math.cos(lean)), TORSO * s))
    hl = lean + head_tilt
    head = add(sh, mul((f * math.sin(hl), -math.cos(hl)), (NECK + HEAD) * s))
    P = {"hip": hip, "sh": sh, "head": head, "facing": f, "ang": 0.0, "s": s, "kind": kind, "lean": lean}
    if feet is None: feet = (add(hip, (f * 10 * s, LEG * 0.97 * s)), add(hip, (-f * 6 * s, LEG * 0.97 * s)))
    for tag, ft in zip(("n", "f"), feet):
        kn, fo = ik(hip, ft, THIGH * s, SHIN * s, -f)
        P["knee_" + tag] = kn; P["foot_" + tag] = fo; P["toe_" + tag] = add(fo, (f * SHOE * s, 0))
    if hands is not None:
        for tag, hd in zip(("n", "f"), hands):
            el, ha = ik(sh, hd, UPARM * s, FOREARM * s, f)
            P["elb_" + tag] = el; P["hand_" + tag] = ha
    else:
        arms = arms or ((0.1, 0.3), (-0.1, 0.3))
        for tag, (a1, a2) in zip(("n", "f"), arms):
            el = add(sh, mul((f * math.sin(a1 + lean * 0.5), math.cos(a1 + lean * 0.5)), UPARM * s))
            ha = add(el, mul((f * math.sin(a1 + a2 + lean * 0.5), math.cos(a1 + a2 + lean * 0.5)), FOREARM * s))
            P["elb_" + tag] = el; P["hand_" + tag] = ha
    return P

POINTS = ("hip", "sh", "head", "knee_n", "foot_n", "toe_n", "knee_f", "foot_f", "toe_f", "elb_n", "hand_n", "elb_f", "hand_f")

def rotate_pose(P, a, pivot=None):
    pv = pivot or P["hip"]; Q = dict(P)
    for k in POINTS: Q[k] = add(pv, rot(sub(P[k], pv), a))
    Q["ang"] = P["ang"] + a; return Q

def move_pose(P, d):
    Q = dict(P)
    for k in POINTS: Q[k] = add(P[k], d)
    return Q

def lerp_pose(A, B, k):
    Q = dict(B if k >= 0.5 else A)
    for p in POINTS: Q[p] = lerp(A[p], B[p], k)
    Q["ang"] = A["ang"] + (B["ang"] - A["ang"]) * k; Q["s"] = A["s"] + (B["s"] - A["s"]) * k
    return Q

# ---------------------------------------------------------------- disegno
def _limb(d, a, b, wa, wb, col):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    d.polygon([(a[0] + nx * wa / 2, a[1] + ny * wa / 2), (b[0] + nx * wb / 2, b[1] + ny * wb / 2),
               (b[0] - nx * wb / 2, b[1] - ny * wb / 2), (a[0] - nx * wa / 2, a[1] - ny * wa / 2)], fill=col)
    for p, w in ((a, wa), (b, wb)): d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=col)

def _part(d, segs, col, edge, ow):
    for a, b, wa, wb in segs: _limb(d, a, b, wa + ow, wb + ow, edge)
    for a, b, wa, wb in segs: _limb(d, a, b, wa, wb, col)

def _shade(c, k): return tuple(int(v * k) for v in c)

def face(d, P, col, dark):
    s = P["s"]; f = P["facing"]; a = P["ang"] + P["lean"] * 0.3; c = P["head"]; R = HEAD * s; kind = P["kind"]
    def at(px, py): v = rot((f * px * R, py * R), a); return (c[0] + v[0], c[1] + v[1])
    lw = max(2, int(R * 0.12))
    e = at(0.42, -0.12); er = R * 0.11
    if kind in ("strain", "sleep"):
        d.line([at(0.28, -0.12), at(0.56, -0.12)], fill=dark, width=lw)
    elif kind == "tired":
        d.ellipse([e[0] - er, e[1] - er * 0.4, e[0] + er, e[1] + er * 1.1], fill=dark)
        d.line([at(0.26, -0.2), at(0.6, -0.16)], fill=dark, width=lw)
    else:
        big = 1.45 if kind == "scared" else 1.0
        d.ellipse([e[0] - er * big, e[1] - er * 1.25 * big, e[0] + er * big, e[1] + er * 1.25 * big], fill=dark)
    if kind in ("focus", "strain", "angry"): d.line([at(0.24, -0.38), at(0.62, -0.3)], fill=dark, width=lw)
    if kind == "worried": d.line([at(0.24, -0.3), at(0.6, -0.4)], fill=dark, width=lw)
    if kind in ("big", "smile"):
        pts = [at(0.32, 0.3), at(0.5, 0.48), at(0.74, 0.3)] if kind == "big" else [at(0.38, 0.36), at(0.56, 0.44), at(0.74, 0.32)]
        if kind == "big": d.polygon(pts, fill=dark)
        else: d.line(pts, fill=dark, width=lw)
    elif kind == "scared":
        m = at(0.56, 0.4); d.ellipse([m[0] - R * 0.13, m[1] - R * 0.16, m[0] + R * 0.13, m[1] + R * 0.16], fill=dark)
    elif kind in ("tired", "worried", "strain"):
        d.line([at(0.4, 0.44), at(0.56, 0.38), at(0.72, 0.44)], fill=dark, width=lw)
    else:
        d.line([at(0.42, 0.4), at(0.7, 0.4)], fill=dark, width=lw)
    n1 = at(0.98, -0.02); n2 = at(1.1, 0.12); n3 = at(0.95, 0.16)                       # naso
    d.polygon([n1, n2, n3], fill=col)

def draw(d, P, col=(245, 245, 245), edge=None, glow=None):
    """Disegna l'omino. glow = ImageDraw del livello luminoso (alone)."""
    s = P["s"]; edge = edge or _shade(col, 0.55); far = _shade(col, 0.78); ow = 3.5 * s
    th, tw = 17 * s, 13 * s
    if glow is not None:
        g = (46, 46, 52)
        for a, b in ((P["hip"], P["sh"]), (P["hip"], P["knee_n"]), (P["knee_n"], P["foot_n"]), (P["sh"], P["elb_n"]), (P["elb_n"], P["hand_n"])):
            _limb(glow, a, b, 34 * s, 34 * s, g)
        h = P["head"]; r = HEAD * s * 1.6; glow.ellipse([h[0] - r, h[1] - r, h[0] + r, h[1] + r], fill=g)
    _part(d, [(P["sh"], P["elb_f"], tw, tw * 0.9), (P["elb_f"], P["hand_f"], tw * 0.9, tw * 0.75)], far, edge, ow)
    _part(d, [(P["hip"], P["knee_f"], th, th * 0.85), (P["knee_f"], P["foot_f"], th * 0.85, th * 0.7), (P["foot_f"], P["toe_f"], th * 0.8, th * 0.6)], far, edge, ow)
    neck = lerp(P["sh"], P["head"], 0.45)
    _part(d, [(P["hip"], P["sh"], 26 * s, 33 * s), (P["sh"], neck, 12 * s, 12 * s)], col, edge, ow)
    _part(d, [(P["hip"], P["knee_n"], th, th * 0.85), (P["knee_n"], P["foot_n"], th * 0.85, th * 0.7), (P["foot_n"], P["toe_n"], th * 0.8, th * 0.6)], col, edge, ow)
    h = P["head"]; R = HEAD * s
    d.ellipse([h[0] - R - ow / 2, h[1] - R - ow / 2, h[0] + R + ow / 2, h[1] + R + ow / 2], fill=edge)
    d.ellipse([h[0] - R, h[1] - R, h[0] + R, h[1] + R], fill=col)
    face(d, P, col, (16, 16, 20) if sum(col) > 200 else (120, 110, 90))
    _part(d, [(P["sh"], P["elb_n"], tw, tw * 0.9), (P["elb_n"], P["hand_n"], tw * 0.9, tw * 0.75)], col, edge, ow)
    for hd in ("hand_n",):
        p = P[hd]; r = 7.5 * s; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col, outline=edge)

# ---------------------------------------------------------------- camminata su appoggi (anche scale)
def gait(holds, sx, facing=1, s=1.0, lean=0.12, lift=40, kind="focus", arm_amp=0.55):
    """holds = lista di punti d'appoggio alternati; sx = indice continuo del passo (1 .. len-1).
    Al passo n il piede d'appoggio è holds[n] e l'altro va da holds[n-1] a holds[n+1]."""
    N = len(holds)
    if sx >= N - 1:
        a, b = holds[-1], holds[-2]
        hip = (a[0] - facing * 14 * s, min(a[1], b[1]) - LEG * 0.95 * s)
        return build(hip, facing, s, lean * 0.3, feet=(a, b), arms=((0.05, 0.2), (-0.05, 0.2)), kind=kind)
    n = max(1, int(sx)); fr = sx - n
    S, A, B = holds[n], holds[n - 1], holds[n + 1]
    e = ease(fr)
    sw = (A[0] + (B[0] - A[0]) * e, A[1] + (B[1] - A[1]) * (1 - (1 - fr) ** 3) - lift * s * math.sin(math.pi * fr))
    rise = S[1] - B[1]
    hip = (S[0] + (B[0] - S[0]) * e * 0.9 - facing * 8 * s, S[1] - 0.82 * LEG * s - rise * e - 8 * s * math.sin(math.pi * fr))
    near_is_swing = (n % 2 == 0)
    feet = (sw, S) if near_is_swing else (S, sw)
    ph = math.pi * (n + fr)
    sg = 1 if near_is_swing else -1
    sgn = sg * math.cos(math.pi * fr)
    arms = ((-arm_amp * sgn, 0.35 + 0.2 * (sgn > 0)), (arm_amp * sgn, 0.35 + 0.2 * (sgn < 0)))
    return build(hip, facing, s, lean, feet=feet, arms=arms, kind=kind)

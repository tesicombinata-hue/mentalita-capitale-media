#!/usr/bin/env python3
"""Reel tipo D (clip con sottotitoli dinamici) – nostra veste grafica su una clip verticale già montata.

Prende dalla clip sorgente solo il riquadro del video (crop dal JSON), lo mette su fondo nero con:
- in alto una riga di intestazione (blu, monospazio) e una frase fissa (bianca);
- sotto il video la fonte in piccolo;
- sottotitoli dinamici: le parole compaiono una alla volta nel tempo della frase, la parola detta è blu;
- dal secondo "domanda_t" una domanda in blu sotto i sottotitoli.
I tempi delle frasi vengono dai sottotitoli della clip (letti con OCR, corretti a mano, nel JSON).
Uso: python3 reel_clip.py contenuto.json sorgente.mp4 uscita.mp4 [secondo -> png]
"""
import json, sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import motore_mc as mc

C = json.load(open(sys.argv[1])); SRC = sys.argv[2]; OUT = sys.argv[3]
W, H, FPS = 1080, 1920, 30
DUR = C["durata"]; CX, CY, CW, CH = C["crop"]; VY = C["y_video"]
WHITE = (245, 245, 245); BLUE = (77, 163, 255); GREY = (130, 130, 140)
F_SUB = mc.font(66, mc.INTER); F_TOP = mc.font(60, mc.INTER); F_HEAD = mc.font(38); F_SRC = mc.font(26, mc.INTER)
F_Q = mc.font(48, mc.INTER)

def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)

def words_timed():
    out = []
    for a, b, s in C["sottotitoli"]:
        ws = s.split(); tot = sum(len(w) + 1 for w in ws); acc = 0
        span = min(b - a, 0.28 * len(ws) + 0.4)               # le parole escono al ritmo del parlato
        for w in ws:
            out.append((a + span * acc / tot, w, a, b)); acc += len(w) + 1
    return out
WT = words_timed()

def wrap(ws, fnt, maxw=940):
    lines = [[]]
    for w in ws:
        test = " ".join(x[1] for x in lines[-1] + [w])
        if lines[-1] and mc.text_w(test, fnt) > maxw: lines.append([w])
        else: lines[-1].append(w)
    return lines

def overlay(img, t):
    d = ImageDraw.Draw(img)
    s = C["intestazione"]; d.text(((W - mc.text_w(s, F_HEAD)) / 2, 200), s, font=F_HEAD, fill=BLUE)
    y = 270
    for ln in C["frase"].split("|"):
        d.text(((W - mc.text_w(ln, F_TOP)) / 2, y), ln, font=F_TOP, fill=WHITE); y += 76
    s = C["fonte"]; d.text(((W - mc.text_w(s, F_SRC)) / 2, VY + CH + 14), s, font=F_SRC, fill=GREY)
    cur = [w for w in WT if w[2] <= t < w[3] and w[0] <= t]
    if cur:
        y = VY + CH + 70
        for ln in wrap(cur, F_SUB):
            text = " ".join(x[1] for x in ln); x = (W - mc.text_w(text, F_SUB)) / 2
            for k, w in enumerate(ln):
                last = w is cur[-1]
                pop = ease((t - w[0]) / 0.12)
                col = BLUE if last else WHITE
                col = tuple(int(c * (0.35 + 0.65 * pop)) for c in col)
                for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                    d.text((x + dx, y + dy + (1 - pop) * 10), w[1], font=F_SUB, fill=(0, 0, 0))
                d.text((x, y + (1 - pop) * 10), w[1], font=F_SUB, fill=col)
                x += mc.text_w(w[1] + " ", F_SUB)
            y += 82
    if t >= C["domanda_t"]:
        al = ease((t - C["domanda_t"]) / 0.35); s = C["domanda"]
        d.text(((W - mc.text_w(s, F_Q)) / 2, VY + CH + 250), s, font=F_Q, fill=tuple(int(c * al) for c in BLUE))
    s = "@mentality.toons"; f = mc.font(28, mc.INTER)
    d.text(((W - mc.text_w(s, f)) / 2, 1760), s, font=f, fill=(95, 95, 105))

def frames():
    cmd = ["ffmpeg", "-loglevel", "error", "-i", SRC, "-t", str(DUR), "-vf", f"crop={CW}:{CH}:{CX}:{CY},fps={FPS}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE); n = CW * CH * 3; i = 0
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n: break
        yield i / FPS, Image.fromarray(np.frombuffer(buf, np.uint8).reshape(CH, CW, 3)); i += 1

def compose(t, vid):
    img = Image.new("RGB", (W, H), (0, 0, 0)); img.paste(vid, ((W - CW) // 2, VY)); overlay(img, t); return img

if __name__ == "__main__":
    if len(sys.argv) > 4:
        T = float(sys.argv[4])
        for t, v in frames():
            if t >= T: compose(t, v).save(OUT); break
        sys.exit()
    tmp = OUT.replace(".mp4", "_muto.mp4")
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "veryfast", tmp],
                           stdin=subprocess.PIPE)
    for t, v in frames(): enc.stdin.write(compose(t, v).tobytes())
    enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-i", SRC, "-map", "0:v", "-map", "1:a", "-t", str(DUR),
                    "-af", f"afade=t=out:st={DUR - 0.4}:d=0.4", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", OUT], check=True)
    os.remove(tmp); print("ok", OUT)

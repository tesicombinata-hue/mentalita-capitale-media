#!/usr/bin/env python3
"""Reel in inglese "5:00 AM. Same alarm. 4 people." – versione corta (v4, 2/12).

Test T21 (ANALISI.md): stesso contenuto della v3 del 29/11 (47,6 s, skip 40%, -26 punti negli
ultimi 4 s sulla griglia ferma dei risultati), rimontato in ~20 s:
- le sveglie suonano dal primo fotogramma (nessun movimento di camera iniziale);
- di ogni stanza restano solo il primo giorno e il momento decisivo;
- niente griglia finale dei risultati: il video finisce sulla scena "Day 90. He wakes up before it."
  e riparte (loop) con le sveglie.
Usa i disegni di reel_5am.py: SEGMENTI dice quali secondi della v3 tenere, nell'ordine.
Uso: python3 reel_5am_corto.py contenuto.json uscita.mp4 [secondo -> png]
"""
import sys, os, textwrap, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SRC = open(os.path.join(HERE, "reel_5am.py")).read()
head, main = SRC.split('if __name__ == "__main__":')
ns = {"__name__": "reel_5am_lib", "__file__": os.path.join(HERE, "reel_5am.py")}
exec(compile(head, "reel_5am.py", "exec"), ns)
mc, A, C = ns["mc"], ns["A"], ns["C"]
OUT = sys.argv[2]

# secondi della v3 da tenere, nell'ordine (dal JSON, così si rigenera identico)
SEG = [tuple(s) for s in C["segmenti"]]
OFF = []; acc = 0.0
for a, b in SEG: OFF.append(acc); acc += b - a
DUR = round(acc, 2)

def src_time(t):
    for (a, b), o in zip(SEG, OFF):
        if t < o + (b - a): return a + (t - o)
    a, b = SEG[-1]; return b - 1 / 30

def frame(t): return ns["frame"](src_time(t))

def events():
    body = textwrap.dedent(main)
    body = body.replace("if len(sys.argv) > 3:\n    frame(float(sys.argv[3])).save(OUT); sys.exit()", "")
    body = body.replace("A.finish(OUT, DUR, frame, ev)", "")
    exec(compile(body, "reel_5am.py:main", "exec"), ns)
    out = [(0.0, mc.s_hum(DUR, 0.03))]
    for s, snd in ns["ev"]:
        if s == 0.0 and len(snd) > mc.SR * 10: continue            # il ronzio lungo della v3
        for (a, b), o in zip(SEG, OFF):
            if a <= s < b - 0.05: out.append((o + s - a, snd)); break
    for o in OFF[1:]: out.append((max(0.0, o - 0.08), mc.s_whoosh(0.25, 0.22, False)))   # copre gli stacchi
    ns["beeps"](DUR - 0.35, DUR, out, 0.22)                       # le sveglie ripartono: aggancio al loop
    return out

if __name__ == "__main__":
    if len(sys.argv) > 3:
        frame(float(sys.argv[3])).save(OUT); sys.exit()
    A.finish(OUT, DUR, frame, events())

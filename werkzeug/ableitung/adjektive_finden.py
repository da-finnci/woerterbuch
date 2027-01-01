"""Schlägt Adjektive vor -> bau/adjektive.tsv (Regeln A1-A6)"""
import re, sys, os
DATEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten", "")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from formen import *; from quellen import *
T = trennmuster(); U = set(T)
low = {w for w in U if w[0].islower()}
vf = set(); part = set()
for z in open("bau/verben.tsv", encoding="utf-8"):
    w, vor, kv, k, ge, p, zu, st = z.rstrip("\n").split("\t")
    for g in ([True, False] if ge == "b" else [not ge]):
        f, pp = verb(vor, kv, k, pp2=bool(p), zu2=bool(zu), ge=g, stumm_e=bool(st)); vf |= f; part |= set(pp)
    part.add(w+"d")
def fl(b): return sum((b+e) in low for e in ADJ_END)
SUF = re.compile(r"(bar|ig|lich|isch|los|sam|haft|reich|fähig|al|ell|iv|ös|arm|frei|voll|wert|würdig|abel|ibel|artig|förmig|mäßig|ant|ent|när|är|oid|gen|phil|phob|log|weit|nah|fern|fest|dicht|sicher|farben|stark|schwach|leer|treu|müde|fertig|bereit|echt|breit|lang|hoch|tief|groß|klein|rund|schwer|leicht|wund|krank|warm|kalt|rot|grün|blau|gelb|schwarz|weiß|braun|grau|satt|scharf|süß|sauer|feindlich)$")
# nur gebeugt belegte Adjektive: immunologischen -> immunologisch
erg = set()
for w in low:
    m = re.match(r"(.+?)e[mnrs]?$", w)
    if m and SUF.search(m.group(1)) and len(m.group(1)) > 6 and m.group(1) not in low and w not in vf and re.search(r"(isch|lich|bar|los|haft|ig|sam|ell|iv|ös|mäßig|artig|förmig|weit)$", m.group(1)): erg.add(m.group(1))
zeilen = {}
for w in low | erg:
    if w.endswith(("em","es")) and w[:-2]+"en" in low and w[:-2]+"er" in low: continue
    b = w[:-1] if w.endswith("e") and len(w) > 3 else w
    art = ""; n = fl(b)
    if n < 4 and SUF.search(b) and len(b) > 5 and (n >= 1 or re.search(r'(bar|los|isch|lich|haft|mäßig|förmig|artig|fähig|frei)$', b)) and b not in vf and b == w: n = 4
    if n < 4 and b.endswith("el") and fl(b[:-2]+"l") >= 4: n = 5; stem = b[:-2]+"l"
    elif n < 4 and b.endswith("er") and fl(b[:-2]+"r") >= 4: n = 5; art = "F"; stem = b[:-2]+"r"
    else: stem = b
    if n < 4: continue
    if w.endswith("e") and b in low: continue                       # schöne: Form von schön
    if w.endswith(("er","en")) and fl(w[:-2]) >= 4 and (w[:-2] in low or w[:-1] in low) : continue   # schöner als Form
    if art != "F":
        if b.endswith("er") and fl(b[:-2]+"r") >= 4: art = "r" if (b+"n") in low or (b+"m") in low else "f"
        elif b.endswith("en") and fl(b[:-2]+"n") >= 4: art = "n"
        elif b.endswith("el") and stem == b: art = "x"
    st = ""
    for flag, g in (("k", b), ("u", umlaut(b))):
        if flag == "u" and g == b: continue
        c = [g+"er"] if not (b.endswith("el") and art != "x" or art == "F") else [g[:-2]+stem[-1]+"er"]
        if any((x+"e") in low and (x+"en") in low for x in c) or any((x+"e") in low for x in superlativ(g)): st += flag
    zeilen[w] = (w, st, art)
# Steigerungsstufen sind keine eigenen Grundformen
alle = set()
for w,(x,st,art) in zeilen.items():
    f = adj(w, st, art) - {w}; alle |= {y for y in f if y in zeilen and not (y in zeilen and zeilen[y][1] and zeilen[w][1] == "")}
for y in alle: 
    zeilen.pop(y, None)
with open("bau/adjektive.tsv","w") as f:
    for w in sorted(zeilen):
        x, st, art = zeilen[w]
        if w in vf and not st: continue                             # Partizip, schon beim Verb
        f.write(f"{w}\t{st}\t{art}\t{'P' if w in part else ''}\n")
af = set()
for w,(x,st,art) in zeilen.items(): af |= adj(x, st, art)
rest = sorted(low - vf - af)
open("bau/rest_klein.txt","w").write("\n".join(rest))
print("Adjektive", len(zeilen), "Rest", len(rest))

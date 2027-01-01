"""Zweiter Durchgang: ordnet kleingeschriebene Wörter der Quelle zu, die der erste nicht erklärt hat -> bau/zusatz_verben.tsv, bau/zusatz_adjektive.tsv

Der erste Durchgang verlangt für ein Verb mehrere belegte Formen. Hier genügt weniger, wenn die Teile schon bekannt sind:
trennbarer Teil oder feste Vorsilbe + bekanntes Verb; belegter Infinitiv + eine weitere Form; Adjektiv mit belegter Endung -em oder -es.
"""
import collections, re, sys
from pathlib import Path
HIER = Path(__file__).resolve().parent; WURZEL = HIER.parent.parent
sys.path[:0] = [str(WURZEL), str(HIER)]
from quellen import trennmuster
from woerterbuch import grammatik as G
from woerterbuch.bauen import adjektivformen, tabelle
from woerterbuch.klassen import alle
D = HIER / "daten"
def woerter(n): return {w for z in (D / n).read_text(encoding="utf-8").splitlines() if not z.startswith("#") for w in z.split()}
T = trennmuster(); low = {w for w in T if w[0].islower()}
PART = sorted(woerter("partikeln.txt") - {"zu", "allzu", "aller", "all", "allein"}, key=len, reverse=True) + ["zu"]
FEST = ("be", "ent", "er", "ver", "zer")
NIE = woerter("luecken_streichen.txt") | woerter("verben_streichen.txt") | woerter("unveraenderlich.txt"); NIEADJ = woerter("adjektive_streichen.txt")
STREICH = woerter("luecken_streichen.txt")
SEIN = woerter("sein_verben.txt")
verb, da = {}, {f for _, f, *_ in ()}
def formen(z):
    w, vor, kv, ge, p, zu, e, u = z[:8]
    return {f for f, _ in G.verb(w, vor, kv, ge=bool(ge), passiv=bool(p), zu=bool(zu), stummes_e=bool(e), unpersoenlich=bool(u))}
zeilen = [z for z in tabelle("abgeleitet/verben.tsv")]
for z in zeilen: da |= formen(z)
for z in tabelle("abgeleitet/adjektive.tsv"): da |= {f for f, _ in adjektivformen(*z[:5])}
da |= {z[0] for z in tabelle("abgeleitet/unveraenderlich.tsv")} | {w for _, w, _ in alle()}
rest = low - da
einf = {z[0]: z for z in zeilen if not z[1]}                       # Verben ohne trennbaren Teil
nach_form = collections.defaultdict(set)
def merke(z):
    for f in formen(z):
        if f[0].islower(): nach_form[f].add(z[0])
    nach_form["zu" + z[0]].add(z[0])
for z in einf.values(): merke(z)
neu = {}
def stark(w):                                                     # Infinitivstamm für die Belegsuche
    return w[:-1] if w.endswith(("eln", "ern")) else w[:-2]
def adjektivisch(s): return s + "em" in low or s + "es" in low
# 1. einfache schwache Verben: Infinitiv oder mindestens zwei Personalformen belegt
def schwach(inf):
    s = stark(inf); e = "e" if G._braucht_e(s) else ""
    return {inf, s + e + "t", s + e + "te", s + e + "st", "ge" + s + e + "t", s + e + "ten", s + "end", s + "e"}
def merk_neu(w, ge, p, vor=""): neu[w] = [w, vor, "", ge, p, "z" if vor and p else "", "", ""]
def fuge(w): return "=" in T.get(w, "")
for w in G.starke_verben():                                       # laden, saufen: der erste Durchgang hatte zu wenige Belege
    if w in rest and w not in einf: merk_neu(w, "ge", "p" if any(adjektivisch(x) for x in G.starke_verben()[w][3]) else ""); einf[w] = neu[w]; merke(neu[w])
kand = {w for w in rest if re.search("(en|eln|ern)$", w)}
for w in rest:
    m = re.match(r"(?:ge)?(.{2,}?)(e?t|e?te|e?ten|st|end)$", w)
    if m and not fuge(w) and m[1][-1] != "e": kand.add(m[1] + ("n" if re.search("(el|[^i]er)$", m[1]) else "en"))
def tauglich(w):
    if w in da or w in NIE or w in einf or w in nach_form or len(w) < 5 or not re.search("(en|eln|ern)$", w) or re.search("(iern|[^i]eren|elen|tuen|eten|een)$", w): return False
    if re.search("(ten|sen)$", w) and any(x in low or x in einf for x in (w[:-3] + "en", w[:-3] + "n")): return False
    return not (fuge(w) or adjektivisch(stark(w)) or adjektivisch(w) or any(w.startswith(p + "ge") for p in PART) or re.match("ge[^bflns]", w))
for w in sorted(kand):
    if not tauglich(w) or re.match("(be|ent|er|ver|zer|un)", w) or any(w.startswith(p) and (w[len(p):] in einf or w[len(p):] in nach_form) for p in PART): continue
    s = stark(w); e = "e" if G._braucht_e(s) else ""; b = schwach(w) & low
    if len(b) >= (2 if w in low else 3) and s + e + "t" in b and b & rest:
        ge = "" if w.endswith("ieren") else "ge"
        if ge and s + e + "t" in low and ge + s + e + "t" not in low and re.search("ieren$", w): ge = ""
        merk_neu(w, ge, "p" if adjektivisch(ge + s + e + "t") else "")
for z in list(neu.values()): einf[z[0]] = z; merke(z)
# 2. feste Vorsilbe + bekanntes Verb
def pruefe(w, inf, zeile, menge):
    menge[inf][0] = zeile; menge[inf][1].add(w)
fest = collections.defaultdict(lambda: [None, set()])
for w in rest:
    for v in FEST:
        if w.startswith(v) and len(w) > len(v) + 2:
            r = w[len(v):]
            for k in nach_form.get(r, set()) | nach_form.get("ge" + r, set()):
                k0 = einf[k]
                if k0[2] or re.match("(be|er|ver|ent|zer|miss)", k) or v + k in einf or v + k in NIE: continue
                pruefe(w, v + k, [v + k, "", v, "", "p", "", k0[6], ""], fest)
for inf, (z, b) in fest.items():
    if inf in low and inf not in nach_form or len(b) >= 3 and inf not in nach_form:
        neu[inf] = z; einf[inf] = z; merke(z)
# 3. trennbarer Teil + bekanntes Verb
WEICH = set("wohl heiß leicht hoch blau rot dünn tief lieb schwer farb stock gut lang frei selbst neu halb voll dicht stark weit warm gleich schutz liebreich hart kalt viel".split())
partizip = set()
for z in einf.values(): partizip |= {f for f, b in G.verb(z[0], z[1], z[2], ge=bool(z[3]), passiv=True, stummes_e=bool(z[6])) if b.startswith("Partizip")}
tr = collections.defaultdict(lambda: [None, set()])
for w in rest:
    if w in neu: continue
    gefunden = False
    for p in PART:
        if not w.startswith(p) or len(w) < len(p) + 2: continue
        r = w[len(p):]
        for k in nach_form.get(r, ()):
            inf = p + k; k0 = einf[k]
            if k in ("tuten", "zeihen") or k in NIE or p in WEICH and inf not in low and r in partizip: continue   # wohlbehütet ist ein Adjektiv
            if inf in da or inf in NIE or inf in neu: continue
            pp = {inf_pp for inf_pp in (p + x for x in formen(k0) if x.startswith("ge") or k0[2] or not k0[3])}
            beugbar = k0[4] == "p" or any(x + "em" in low or x + "es" in low for x in pp)
            zup = any(p + "zu" + k + "d" + e in low for e in ("e", "em", "en", "er", "es"))
            pruefe(w, inf, [inf, p, k0[2], k0[3], "p" if beugbar else "", "z" if zup or beugbar and k not in SEIN else "", k0[6], ""], tr); gefunden = True
        if gefunden: break
for inf, (z, b) in tr.items(): neu[inf] = z
for z in neu.values(): da |= formen(z)
rest -= da
# 3b. trennbarer Teil + Verb, das allein nicht belegt ist: abbeizen, abgebeizt
for w in sorted(rest):
    if w in da or w in neu or w in NIE or not re.search("(en|eln|ern)$", w): continue
    for p in PART:
        k = w[len(p):]
        if not w.startswith(p) or len(k) < 5 or k in nach_form or re.match("(ge|be|ver|er|ent|zu)", k): continue
        s = stark(k); pp = p + "ge" + s + ("e" if G._braucht_e(s) else "") + "t"
        if pp in low: merk_neu(w, "ge", "p", p); da |= formen(neu[w])
        break
rest -= da
# 4. Adjektive mit eindeutig adjektivischer Endung oder als letzter Teil bekannt
def h2(w, e): return re.sub('[^a-zäöüß]', '', T[w].split('=')[-1])[:-len(e)]
bekannt = {z[0]: z for z in tabelle("abgeleitet/adjektive.tsv")}; adj = {}
for w in sorted(rest):
    m = re.match("(.{2,}?)(em|es|er|en|e|)$", w); staemme = {w, m[1]}
    for s in staemme:
        if re.search("hundert|tausend", s) or s in da and s.endswith("t") or s in STREICH or s.endswith("innt") or s.endswith("e") and not s.endswith(("nahe", "müde", "leise", "weise", "böse")): continue
        if s in bekannt or s in NIEADJ or s in NIE or s in adj or s.endswith(("er", "st")) and any(x in bekannt or x in adj or x in low for x in (s[:-2], s[:-3], s[:-1])) : continue
        h = re.sub("[^a-zäöüß]", "", T.get(s, T.get(s + "e", T.get(s + "en", ""))).split("=")[-1])
        if s in low and adjektivisch(s): adj[s] = [s, "k" if s + "er" + "e" in low or s + "eren" in low or s + "ste" in low or s + "sten" in low else "", ""]
        elif "=" in T.get(s, "") and h in bekannt: adj[s] = [s, "", bekannt[h][2]]
        elif s in low and re.search("(ig|lich|isch|bar|sam|los|haft|ell|iert|end)$", s): adj[s] = [s, "", ""]
        elif s not in low and fuge(w) and m[2] and s == m[1] and (h2(w, m[2]) in bekannt or h2(w, m[2]) in partizip): adj[s] = [s, "", bekannt.get(h2(w, m[2]), [""] * 3)[2]]
        elif s not in low and sum(s + e in low for e in ("em", "es", "er", "en", "e")) >= 3 and s + "em" in low and len(s) > 3: adj[s] = [s, "", ""]
def schreib(n, zz): (WURZEL / "bau" / n).write_text("".join("\t".join(z) + "\n" for z in sorted(zz)), encoding="utf-8")
schreib("zusatz_verben.tsv", neu.values()); schreib("zusatz_adjektive.tsv", adj.values())
for z in adj.values(): da |= {f for f, _ in G.adjektiv(*z)}
rest -= da
(WURZEL / "bau" / "rest_klein.txt").write_text("\n".join(sorted(rest)), encoding="utf-8")
print("Lücken: Verben", len(neu), "Adjektive", len(adj), "weiter ohne Zuordnung", len(rest))

"""Schlägt Substantive samt Genitiv und Mehrzahl vor -> bau/substantive.tsv (Regeln S1-S8)

Erst werden nur einfache Wörter und die letzten Teile der Zusammensetzungen betrachtet (Nacht=tisches belegt "Tisches").
Zusammensetzungen übernehmen dann die Beugung ihres letzten Teils.
"""
import re, sys, os, collections
HIER = os.path.dirname(os.path.abspath(__file__)); DATEN = os.path.join(HIER, "daten", "")
sys.path.insert(0, HIER)
from formen import *; from quellen import *
T = trennmuster()
def rein(s): return re.sub(r"[^A-Za-zäöüßÄÖÜàâçéèêëíîñóôûåø]", "", s)
def glatt(t): return re.sub(r"\[([^/\]]*)/[^\]]*\]", r"\1", re.sub(r"\{([^/}]*)/[^}]*\}", r"\1", t))
def gross(w): return w[:1].upper() + w[1:].lower()
def teile(t):
    v, h = t.rsplit("=", 1); return rein(v), rein(h)
def lies(n, trenner="\t"):
    return [(z.rstrip("\n").split(trenner) + [""] * 4)[:4] for z in open(DATEN + n, encoding="utf-8") if z.strip() and z[0] != "#"]
KURZ = {w: (set(g.split(",")) - {""}, set(p.split(",")) - {""}) for w, g, p, _ in lies("kurze_substantive.tsv")}
HAND = {w: (g, p) for w, g, p, _ in lies("substantive_beugung.tsv")}
NURHINTEN = {w for w, _, _, z in lies("substantive_beugung.tsv") if z == "z"}      # Rechts|händer, Frei|berufler: kein Wort für sich
NAMEN = {w for z in open(DATEN + "eigennamen.txt", encoding="utf-8") if z[0] != "#" for w in z.split()}
VERBEN = {z.split("\t")[0] for z in open("bau/verben.tsv", encoding="utf-8")}
ZUS = {}; ANZ = collections.Counter(); direkt = set(); VORN = {}
for w, t in T.items():
    if not (w[0].isupper() and w[1:].islower() and len(w) > 1): continue
    t = glatt(t)
    if "=" in t:
        v, h = teile(t); ZUS[w] = (v, gross(h)); ANZ[gross(h)] += 1
    else:
        direkt.add(w)
        if "<" in t: VORN[w] = gross(rein(t.rsplit("<", 1)[1]))
cap = direkt | set(ANZ)
for w, (g, p) in KURZ.items(): cap |= subst(w, g, p)
def attest(x): return x in cap
GRIECH = [("um","a"),("um","en"),("us","en"),("us","i"),("us","ora"),("us","era"),("a","en"),("on","a"),("is","en"),("ma","men"),("ma","mata"),
          ("o","i"),("e","i"),("ex","izes"),("ix","izes"),("ax","azes"),("yx","yzes"),("ex","ices"),("os","oi"),("on","onten"),("as","anten"),("a","ae"),("y","ies"),("man","men"),("ns","ntia"),("ens","enzien"),("mann","leute")]
def plurale(x):
    """belegte Mehrzahlformen von x"""
    p = set(); u = umlaut(x)
    for b in {x, u}:
        c = b + "e"
        if attest(c) and attest(c + "n") and (b == x or not attest(c + "s")): p.add(c)
        c = b + "er"
        if attest(c) and attest(c + "n") and not attest(c + "s") and not attest(c + "in"): p.add(c)
        if b != x and attest(b) and (b.endswith(("el", "er")) and attest(b + "n") or b.endswith("en")) and not attest(b + "s"): p.add(b)
    if x.endswith(("el", "er")) and attest(x + "n"): p.add(x if attest(x + "s") else x + "n")
    if x.endswith("e") and attest(x + "n"): p.add(x + "n")
    if attest(x + "en") and not attest(x + "ens") and x + "e" not in p: p.add(x + "en")
    if x.endswith("in") and attest(x + "nen"): p.add(x + "nen")
    if re.search("(nis|[^aeo]us|is|os|as)$", x) and attest(x + "se") and attest(x + "sen"): p.add(x + "se")
    if attest(x + "s") and x[-1] not in "sßxz": p.add("+s")
    for a, b in GRIECH:
        if x.lower().endswith(a) and len(x) > len(a) + 2 and attest(x[:-len(a)] + b) and not (a == "e"): p.add(x[:-len(a)] + b)
    return p
def genitive(x):
    g = set()
    if attest(x + "s") and x[-1] not in "sßxz": g.add("s")
    if attest(x + "es") and not x.endswith("e"): g.add("es")
    if attest(x + "ses") and x[-1] == "s": g.add("ses")
    if attest(x + "ns") and x.endswith("e"): g.add("ns")
    return g
def adjsubst(x): return x.endswith("e") and sum(attest(x[:-1] + e) for e in ("er", "en", "em", "es")) >= 3 and not attest(x[:-1])
ENDUNG = [  # S8: Endungen, die Geschlecht und Beugung festlegen: (Endung, Genitiv, Mehrzahl-Endung oder None = nur wenn belegt)
    ("chen", "s", ""), ("lein", "s", ""), ("ung", "", "en"), ("schaft", "", "en"), ("tion", "", "en"), ("sion", "", "en"), ("erei", "", "en"), ("elei", "", "en"),
    ("heit", "", None), ("keit", "", None), ("ität", "", None), ("ling", "s", "e"), ("ismus", "", None), ("ist", "en", "en"), ("loge", "n", "n"), ("graf", "en", "en"), ("graph", "en", "en"),
    ("ologie", "", "n"), ("grafie", "", "n"), ("graphie", "", "n"), ("ierung", "", "en")]
def laut_endung(x):
    for e, g, p in ENDUNG:
        if x.endswith(e) and len(x) > len(e) + 2 and not (e == "tion" and False): return {g} - {""}, None if p is None else {x + p}
    if x.endswith("in") and len(x) > 4 and (attest(x + "nen") or attest(x[:-2]) or attest(x[:-2] + "e")): return set(), {x + "nen"}
    return None
def einfache():
    roh = {}
    for x in cap | set(HAND):
        if x not in HAND and (x in NAMEN or x[-1] == "s" and x[:-1] in NAMEN): continue
        if x not in HAND and x.lower() in VERBEN or x not in HAND and x.endswith("s") and x[:-1].lower() in VERBEN: continue
        if x in KURZ: roh[x] = KURZ[x]; continue
        g, p = genitive(x), plurale(x); e = laut_endung(x)
        if e: g, p = e[0], p - {"+s"} if e[1] is None else e[1]
        roh[x] = (g, p)
    formen = collections.defaultdict(set)
    for x, (g, p) in roh.items():
        for e in g: formen[x + e].add(x)
        if "es" in g and attest(x + "e"): formen[x + "e"].add(x)
        for q in p:
            if q == "+s": formen[x + "s"].add(x); continue
            if q != x: formen[q].add(x)
            if re.search(r"(e|el|er)$", q) and q + "n" != x: formen[q + "n"].add(x)
    adjs = {x for x in roh if adjsubst(x)}
    for x in adjs:
        for e in ADJ_END:
            if x[:-1] + e != x: formen[x[:-1] + e].add(x)
    lemma = set()
    for x in sorted(roh, key=lambda x: (len(x), x)):
        if x in HAND or x in KURZ: lemma.add(x); continue
        v = [y for y in formen.get(x, ()) if y in lemma]
        if v:
            g, p = roh[x]; eigene = {x + e for e in g} | {q for q in p if q != "+s"} | {q + "n" for q in p if q != "+s"}; fremd = set()
            for y in v:
                gy, py = roh.get(y, KURZ.get(y))
                fremd |= {y, y + "e", y + "n"} | {y + e for e in gy} | {q if q != "+s" else y + "s" for q in py} | {q + "n" for q in py} | ({y[:-1] + e for e in ADJ_END} if y in adjs else set())
            if not (eigene & cap) - fremd - {x}: continue
        lemma.add(x)
    r = {}
    for x in lemma:
        if x in HAND:
            g, p = HAND[x]
            if g == "-": continue
            r[x] = ("adj", set(), "hand") if g == "adj" else (set(g.split(",")) - {""}, set(p.split(",")) - {""}, "hand"); continue
        if x in KURZ: r[x] = KURZ[x] + ("hand",); continue
        if x in adjs: r[x] = ("adj", set(), "belegt"); continue
        g, p = set(roh[x][0]), set(roh[x][1])
        if "es" in g and x[-1] not in "sßxz": g.add("s")
        q = p - {"+s"}
        if "+s" in p and not g: q.add(x + "s")
        r[x] = (g, q, "belegt")
    return r
def vererben(r):
    """Vor<zug beugt sich wie Zug, wenn für Vorzug selbst keine Mehrzahl belegt ist."""
    for x, h in VORN.items():
        if x in r and h in r and r[x][0] != "adj" and r[x][2] != "hand" and r[h][0] != "adj" and not r[x][1] and (not r[x][0] or r[h][0]):
            v = x[:len(x) - len(h)]
            r[x] = (r[x][0] | r[h][0], {v + q.lower() for q in r[h][1]}, "Vorsilbe")
def formen_von(x, g, p): return subst_adj(x) if g == "adj" else subst(x, g, p)
if __name__ == "__main__":
    r = einfache(); vererben(r)
    zu = collections.defaultdict(set)
    for x, (g, p, _) in r.items():
        for f in formen_von(x, g, p): zu[f].add(x)
    aus = {}
    for x, (g, p, _) in r.items():
        if x in NURHINTEN: continue
        if x in T or x in KURZ or x in HAND or formen_von(x, g, p) & direkt: aus[x] = ("", g, p)
    weg = collections.Counter()
    for w, (v, h) in ZUS.items():
        if w in HAND and HAND[w][0] != "-" or any(w[:-len(e)] in HAND and HAND[w[:-len(e)]][0] != "-" for e in ("s", "es") if w.endswith(e)): continue
        if w in NAMEN or w[-1] == "s" and w[:-1] in NAMEN or h in NAMEN and h not in r: weg["Name"] += 1; continue
        if h in r: ziel = {h}
        elif h in zu: ziel = zu[h]
        elif h.lower() in VERBEN or h[-1] == "s" and h[:-1].lower() in VERBEN:
            i = h.rstrip("s") if h.lower() not in VERBEN else h; aus[v + i.lower()] = (i, {"s"}, set()); continue
        else: weg[h] += 1; continue
        if len(ziel) > 1 and h[-2:] == "en" and h[:-1] in ziel and ANZ[h[:-1]] * 2 >= max(ANZ[y] for y in ziel): ziel = {h[:-1]}   # Flaschen: Flasche vor Flasch
        if len(ziel) > 1: ziel = {max(ziel, key=lambda y: (ANZ[y], y))}
        for y in ziel:
            if v + y.lower() in NAMEN:                                                            # Offenbacher bleibt, Offenbach nicht
                e = re.match(r"(.*er)(s|n|in|innen)?$", w)
                if e and e[1][:-2] in NAMEN: aus[e[1]] = ("", {"s"}, {e[1]}); continue
                weg["Name"] += 1; continue
            g, p, _ = r[y]; aus[v + y.lower()] = (y, g, {v + q.lower() for q in p})
    with open("bau/substantive.tsv", "w", encoding="utf-8") as f:
        for x, (h, g, p) in sorted(aus.items()):
            f.write("\t".join([x, h, "adj" if g == "adj" else ",".join(sorted(g)), ",".join(sorted(p))]) + "\n")
    print("Substantive", len(aus), "einfache", len(r), "ohne Zuordnung", sum(weg.values()), weg.most_common(60))
    ohne = sorted(x for x, (g, p, a) in r.items() if a == "belegt" and not p and g != "adj" and not re.search("(heit|keit|ität|ismus)$", x))
    with open("bau/ohne_mehrzahl.txt", "w", encoding="utf-8") as f:
        for x in ohne: f.write(f"{x}\t{','.join(sorted(r[x][0]))}\t{ANZ[x]}\n")
    print("ohne Mehrzahl", len(ohne))

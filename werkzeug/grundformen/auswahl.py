"""Wählt die Grundformen aus Regeln und Google Books aus und schreibt grundformen/grundformen_gesammelt.csv"""
from kandidaten import *
C = speicher("kandidaten", kandidaten); POOL = {K(g) for g, _ in L}; ART = speicher("artikel", artikel); W = {}; ZAHL = collections.Counter()

# Lesefehler, Reste und Namen ---------------------------------------------------------------------------------------------
ALT = (("th", "t"), ("c", "k"), ("c", "z"), ("y", "i"), ("ß", "ss"), ("ss", "ß"), ("iren", "ieren"), ("ph", "f"), ("aa", "a"), ("ey", "ei"), ("niß", "nis"), ("dt", "t"), ("ue", "ü"), ("ae", "ä"), ("oe", "ö"))


def alt(w):
    """alte oder fremde Schreibung eines Worts, das wir kennen oder das häufiger ist"""
    for a, c in ALT:
        x = re.sub(a, c, w, flags=re.I)
        if x == w: continue
        if w[0].isupper(): x = x[0].upper() + x[1:]
        if K(x) != K(w) and (K(x) in POOL or b(x) > b(w)) or K(x) == K(w) and b(x) > 3 * b(w): return True
    return False


def reste():
    """Bände des häufigsten Worts, das vorn (lektisch: dialektisch) oder hinten (Dienstlei: Dienstleistung) länger ist"""
    ziel = {klein_an(x[0]) for x in C} | {klein_an(x[0]) for d in REG.values() for x in d if x[0] in B}
    vor = collections.Counter(); nach = collections.Counter()
    for w, e in B.items():
        if e[0] < 600: continue
        v = klein_an(w)
        for i in range(1, len(v) - 3):
            if v[i:] in ziel: vor[v[i:]] = max(vor[v[i:]], e[0])
            if v[:-i] in ziel and i <= 5 and v[-i:] not in ("s", "es", "n", "en", "e", "er", "ern", "nen"): nach[v[:-i]] = max(nach[v[:-i]], e[0])
    return vor, nach


VOR_, NACH_ = speicher("reste", reste)
def rest(w): v = klein_an(w); return VOR_[v] >= (8 if len(v) < 9 else 40) * b(w) or NACH_[v] >= 15 * b(w)
def sauber(w): return not alt(w) and not lesefehler(w, b(w)) and not rest(w)


FAMILIE = {w for (w, _), (k, _) in ART.items() if k & {"Q5", "Q101352", "Q202444", "Q12308941", "Q11879590", "Q3409032"}}
NACHNAME = re.compile(".+(hofer|huber|müller|maier|meier|mayer|meyer|bauer|berger|hausen|schmidt|schmid|burger|egger|inger|gruber|brunner|bacher|becker|schneider|hold|hart|mann|bert|wig)$").match
FAMILIE |= {w for (w, _), (k, o) in ART.items() if k == {"Q4167410"} and not o}                       # nur Begriffsklärung: meist ein Name
ORTSNAME = re.compile(".+(berg|burg|dorf|bach|thal|tal|stein|feld|heim|hof|haus|hagen|wald|kirchen|kirch|stadt|stedt|au|born|furt|brunn|see|holz|horst|loh|han|hain|hol|rath|roth)$").match


def namhaft(w):
    """Namen haben kaum belegte Mehrzahl oder weibliche Form"""
    mehr = max([b(w + f) for f in ("n", "en", "e", "nen")] + [b(um(w) + f) for f in ("e", "er")])
    person = b(w[:-4] + "männer") if w.endswith("mann") else b(w + ("innen" if w.endswith("er") else "e"))
    return w in FAMILIE or bool(NACHNAME(w)) and person < 5 or bool(ORTSNAME(w)) and mehr < .02 * b(w)


EINZELN = einzeln_geprueft()


def nimm(gruppe, art, woerter_, q="RG"):
    """woerter_: Wort -> Herkunft; schon vorhandene Schreibungen bleiben weg"""
    for w, h in woerter_.items():
        if K(w) not in POOL and (w, art) not in W and spielbar(K(w)): W[w, art] = (q, h, gruppe); ZAHL[gruppe] += 1


def aus(regel): return [(w, h, C.get((w, a))) for (w, a), h in REG[regel].items()]


# Kurze Wörter nach den Regeln W1 bis W6: einzeln geprüft, ohne Einzelbeleg -----------------------------------------------
ARTEN = {"S": "Substantiv", "V": "Verb", "A": "Adjektiv", "U": "Unveränderlich"}
for z in open(ABL / "kurze_woerter.txt", encoding="utf-8"):
    if z[0] != "#" and z.strip(): f = z.split(";"); nimm("Kurze Wörter", ARTEN[f[1].strip()], {f[0].strip(): (h := EINZELN.get((f[0].strip(), ARTEN[f[1].strip()]), ""))}, "GW" if h else "KI")
for z in open(ABL / "kurze_substantive.tsv", encoding="utf-8"):
    if z[0] != "#" and z.strip(): nimm("Kurze Wörter", "Substantiv", {z.split("\t")[0].strip(): ""}, "KI")

# Weibliche Formen. Personen erkennen wir daran, dass zum Wort oder zu seinem letzten Teil eine weibliche Form belegt ist --
FEM = {g for g, a in L if a == "Substantiv" and g.endswith("in") and sicher_(g, a) and len(g) > 5}
stamm = lambda m: m[:-2] if m.endswith("erer") else m[:-1] if m.endswith("e") else m
PERSON = {}
for m in sorted(S):
    for f in (stamm(m) + "in", um(stamm(m)) + "in"):
        if f in FEM and sicher_(m, "Substantiv") and b(f + "nen") >= 60 and b(f + "nen") > .02 * b(f) and not m.endswith(("flugzeug", "ase", "isch")): PERSON[klein_an(m)] = f
for m in list(PERSON):                                                          # Zeugin gehört zu Zeuge, nicht zu Zeug
    if PERSON.get(m + "e") == PERSON[m]: del PERSON[m]
geprueft, fraglich = {}, {}
for m in haeufig(S):
    w = klein_an(m)
    for i in range(2, len(w) - 3):
        if w[i:] in PERSON and vorn(w[:i]):
            (geprueft if sicher_(m, "Substantiv") else fraglich).setdefault(m[:i] + PERSON[w[i:]].lower(), "weiblich: " + m); break
nimm("Weibliche Formen", "Substantiv", geprueft); nimm("Weibliche Formen", "Substantiv", {f: h for f, h in fraglich.items() if b(f) >= 30})
nimm("Weibliche Formen", "Substantiv", {w: "weiblich: " + m for w, m, _ in aus("weiblich") if b(w) >= 120 and b(w + "nen") >= 30 and sicher_(m, "Substantiv") and re.search("(er|ist|ent|ant|or|oge|eur|är|at|ast)$", m) and sauber(w)})
for z in sorted(woerter(ABL / "weibliche_formen.txt")):                         # Personenbezeichnungen, von Claude Opus 5.6 ausgewählt
    m, _, f = z.partition("=")
    if m in S: nimm("Weibliche Formen", "Substantiv", {f or stamm(m) + "in": "weiblich: " + m})

# Einwohner, Völker, Sprachen, Währungen und ihre Adjektive ---------------------------------------------------------------
ORTE = {w for (w, _), (k, _) in ART.items() if k & {"Q515", "Q6256", "Q1549591", "Q3624078", "Q42744322", "Q448801", "Q35657", "Q5119"}}
nimm("Einwohner", "Substantiv", {w: "Einwohner: " + h for w, h, _ in aus("Einwohner (Wikidata)")})
nimm("Einwohner", "Substantiv", {w + "in": "weiblich: " + w for w in sorted(S) if w.endswith("er") and len(w) > 5 and w != "Hunger" and w != "Bretter" and sicher_(w, "Substantiv") and any(z in ORTE for z in (w[:-2], w[:-2] + "en", w[:-2] + "e", w[:-2] + "ien", w[:-1]))})
nimm("Einwohner", "Substantiv", {w: "Einwohnerin: " + o for w, o, _ in aus("Einwohnerin") if w.endswith(("erin", "esin")) and b(w) >= 30 and b(w + "nen") >= 5 and b(w + "nen") > .03 * b(w) and w[:-2] not in FAMILIE and (w[:-2] in S or (w[:-2], "Substantiv") in C) and sauber(w)})
nimm("Einwohner", "Substantiv", {w: "Einwohner: " + o for w, o, c in aus("Einwohner") if c and w.endswith(("er", "ese")) and c[2] >= 250 and o in ORTE and not namhaft(w) and b(re.sub("e$", "", w) + "innen") >= 3 and sauber(w)})
eigen = lambda w, c, n: c and c[2] >= n and c[5] >= 4 and len(w) > 6 and sauber(w)
nimm("Adjektive zu Orten, Völkern, Sprachen", "Adjektiv", {w: "zu " + o for w, o, c in aus("Ort -isch") if eigen(w, c, 60) and o in ORTE} | {w: "zu " + o for w, o, c in aus("Volk -isch") if eigen(w, c, 60)} | {w: "zu " + o for w, o, c in aus("Sprache -isch") if c and c[2] >= 30 and sauber(w)})
nimm("Völker", "Substantiv", {w: "Volk" for w, _, c in aus("Volk") if c and c[2] >= 120 and c[6] >= 5 and w.endswith(("er", "e")) and w not in FAMILIE and b(w + "n") + b(w + "s") > .1 * b(w) and sauber(w)})
nimm("Völker", "Substantiv", {w: "weiblich: " + o for w, o, c in aus("Volk weiblich") if c and c[2] >= 60 and b(w + "nen") >= 5 and w not in FAMILIE and sauber(w)})
nimm("Sprachen", "Substantiv", {w: "Sprache" for w, _, _ in aus("Sprache") if b(w) >= 15})
nimm("Währungen", "Substantiv", {w: "Währung" for w, _, _ in aus("Währung") if b(w) >= 60})

# Ableitungen, die in Büchern belegt sind: Mindestzahl der Bände ----------------------------------------------------------
BAENDE = {"-ung": 250, "-keit": 60, "-heit": 60, "-ität": 60, "-isch": 120, "Un-": 250, "-er": 500, "-erei": 250, "-chen": 250, "-lein": 500, "-bar": 250, "-los": 250, "-haft": 250, "-frei": 250, "-voll": 250, "-reich": 250, "-artig": 250, "-förmig": 250, "-mäßig": 250, "-haltig": 30, "-farben": 30, "-farbig": 15, "-ähnlich": 250}
for regel, n in BAENDE.items():
    x = {(w, C[w, a][1]): f"{regel}: {h}" for (w, a), h in REG[regel].items() if (w, a) in C and C[w, a][2] >= n and not C[w, a][7] and len(w) > 6 and any(sicher_(h, y) for y in ("Substantiv", "Adjektiv", "Verb"))
         and (C[w, a][5] >= 3 if a == "Adjektiv" else C[w, a][5] >= 5 or C[w, a][6] >= 5) and sauber(w)}
    for (w, a), h in x.items(): nimm("Ableitungen", a, {w: h})
for g, a in sorted(L.keys() | W.keys()):
    if a == "Adjektiv" and len(g) > 8 and g.endswith(("haltig", "farbig")): nimm("Ableitungen", a, {g[:-5] + ("ältig" if g.endswith("haltig") else "ärbig"): "Nebenform: " + g})

# Google Books: Zusammensetzungen aus bekannten Teilen --------------------------------------------------------------------
TEIL = set(ST) | AT | STAMM
def bekannt(t): return t in TEIL or any(t.endswith(f) and t[:-len(f)] in TEIL for f in ("s", "es", "n", "en", "er", "e"))
for (w, a), c in sorted(C.items()):
    if not c[3] or c[7]: continue
    gut = {"Substantiv": c[2] >= 1000 and (c[5] >= 5 or c[6] >= 5) and all(map(bekannt, c[3][:2])) and not namhaft(w), "Adjektiv": c[2] >= 250 and c[5] >= 4, "Verb": c[2] >= 250 and c[5] >= 3}[a]
    if gut and sauber(w): nimm("Google Books: " + a, a, {w: "+".join(c[3][:2])}, "BU")


if __name__ == "__main__":
    n = 0
    with open(WURZEL / "grundformen/grundformen_gesammelt.csv", "w", encoding="utf-8-sig", newline="") as f:
        aus_ = csv.writer(f, delimiter=";", lineterminator="\n"); aus_.writerow(["Grundform", "Wortart", "Quellen", "Herkunft", "Bände"])
        alle = {(g, a): (",".join(q + (":" + nr if nr and q != "RG" else "") for q, nr in s.items()), s.get("RG", "")) for (g, a), s in L.items()} | {x: (q, h) for x, (q, h, _) in W.items()}
        for (g, a), (q, h) in sorted(alle.items(), key=lambda x: (K(x[0][0]), x[0])):
            if spielbar(K(g)): aus_.writerow([g, a, q, h, b(g) or ""]); n += 1
    print(n, "Grundformen, davon aus Quellen", len(L)); print(*(f"{z:7} {g}" for g, z in ZAHL.most_common()), sep="\n")

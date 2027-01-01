"""Wählt aus den deutschen Wikidata-Lexemen (quellen/wikidata/, siehe wikidata_holen.sh) Grundformen, die uns fehlen.

Verglichen wird mit der Liste ohne Wikidata (Argument 1). Ergebnis: werkzeug/ableitung/daten/wikidata_*.tsv, je Zeile mit Lexem-ID.
"""
import collections, csv, glob, pathlib, re, sys
WURZEL = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WURZEL))
from woerterbuch import grammatik as G
from woerterbuch.bauen import gueltig
from woerterbuch.klassen import alle
ABL = WURZEL / "werkzeug/ableitung/daten"
SG, PL, NOM, GEN, DAT = "Q110786", "Q146786", "Q131105", "Q146233", "Q145599"
KOMP, SUP, PZ2, ZUINF = "Q14169499", "Q1817208", "Q12717679", "Q100952920"
ART = {"Q1084": "S", "Q24905": "V", "Q34698": "A", "Q380057": "U", "Q83034": "U", "Q147276": "N", "Q184943": "U", "Q36484": "U", "Q4833830": "U", "Q63116": "Z", "Q102786": "N3", "Q956030": "U", "Q468801": "P"}
K = G.spielform


def woerter(n):
    return {w for z in (ABL / n).read_text(encoding="utf-8").splitlines() if not z.startswith("#") for w in z.split()}


def lexeme():
    L = {}
    for f in sorted(glob.glob(str(WURZEL / "quellen/wikidata/f*.csv"))):
        for z in csv.DictReader(open(f, encoding="utf-8", newline="")):
            e = L.setdefault(z["l"].rsplit("/", 1)[1], (ART.get(z["c"].rsplit("/", 1)[1], ""), z["w"].strip(), []))
            if z["rr"]: e[2].append((z["rr"].strip(), set(z["gg"].split())))
    return L


ENDUNGEN = {"", "s", "es", "ses", "en", "n", "ens", "ns"}


def substantiv(w, fs):
    """-> Genitivendungen, Mehrzahl, wie Adjektiv"""
    g = lambda *m: list(dict.fromkeys(f for f, x in fs if x >= set(m)))
    if w.endswith("e") and w + "r" in g(SG, NOM): return "", "", "a"
    gen = [f[len(w):] for f in g(SG, GEN) if f.startswith(w) and f[len(w):] in ENDUNGEN]
    pl = [f for f in g(PL, NOM) if re.fullmatch(r"[^\W\d_]+", f)]
    if len(pl) > 1: pl = [f for f in pl if not re.search("manne$", f)]          # nur Männer, nicht Manne
    if "n" in gen and w.endswith("e") and "ns" not in gen: gen = ["n"]
    return ",".join(sorted(set(gen) - {""}, key=len)), ",".join(pl), ""


def verb(w, fs):
    """-> trennbarer Teil, feste Vorsilbe, ge; None, wenn die Formen nicht zu unserer Formenbildung passen"""
    lose = collections.Counter(f.split()[-1] for f, _ in fs if " " in f and not f.startswith("zu "))
    vor = next((t for t, _ in lose.most_common() if w.startswith(t)), "")
    if not vor and w.endswith("ieren") and len(w) > 7: return "", "", ""
    if lose and not vor: return None
    haben = {f.split()[0] if " " in f else f for f, x in fs if ZUINF not in x and not f.startswith("zu ")}
    rest = w[len(vor):]; best = None
    for kv in [""] + [v for v in ("be", "ge", "er", "ver", "zer", "ent", "emp", "miss", "über", "unter", "um", "durch", "wider", "hinter", "voll", "wieder") if rest.startswith(v) and len(rest) > len(v) + 2]:
        for ge in ((True, False) if not kv else (False,)):
            try: a = {x for x, _ in G.verb(w, vor, kv, ge=ge, passiv=False, zu=False)} | ({x for x, _ in G.verb(rest, "", kv, ge=ge)} if vor else set())
            except Exception: continue
            punkte = (len(haben & a), -len(a - haben), not kv)
            if best is None or punkte > best[0]: best = (punkte, kv, ge)
    if rest.endswith("ieren") and len(rest) > 7: return vor, "", ""
    if best is None or best[0][0] < 0.65 * len(haben): return None
    return vor, best[1], "1" if best[2] else ""


def ohne_formen(w):
    """Verb ohne Formen bei Wikidata: nur Partikel + bekanntes Verb"""
    p = next((p for p in sorted(woerter("partikeln.txt"), key=len, reverse=True) if w.startswith(p) and w[len(p):] in VERBEN), "")
    return (p, VERBEN[w[len(p):]], "" if VERBEN[w[len(p):]] or w.endswith("ieren") else "1") if p else None


VON_HAND = {"updaten": ("up", "", "1"), "outsourcen": ("out", "", "1"),       # Wikidata nennt upgedatet, outgesourct
            "auspreisen": ("aus", "", "1"), "einpreisen": ("ein", "", "1"), "herauspulen": ("heraus", "", "1"), "hineinfließen": ("hinein", "", "1"), "einringen": ("ein", "", "1"),
            "ausbojen": ("aus", "", "1"), "aufheißen": ("auf", "", "1"), "beischlafen": ("bei", "", "1"), "anempfinden": ("an", "emp", ""), "dortbehalten": ("dort", "be", "")}
VERBEN = {z[0]: z[2] for z in (x.split("\t") for x in open(WURZEL / "daten/abgeleitet/verben.tsv", encoding="utf-8")) if not z[1]}


def nach_endung(w, g):
    """Beugung ohne jede Angabe: nur, was Endung und Geschlecht sicher hergeben"""
    if re.search("(erei|heit|keit|ung|schaft|tät|ion|sis)$", w): return "", "" if w.endswith("sis") else w + "en"
    if re.search("ie$", w) and g == "Q1775415": return "", w + "n"
    if g == "Q1775415" or re.search("[sxzß]$", w) or not g: return "", ""
    return "s", ""


def kopf(w, bekannt):
    """Beugung nach dem letzten Teil: Kieferchirurg wie Chirurg"""
    for i in range(3, len(w) - 3):
        h = w[i:].capitalize()
        if h in bekannt and not w[:i] in ("Ge", "Auf"):
            g, p, a = bekannt[h][:3]; l = len(h)
            return g, ",".join(w[:i] + x.lower() for x in p.split(",") if x), a, h
    return None


def belege():
    """Grundformen, die nicht in der Trennmuster-Wortliste stehen, aber bei Wikidata: Wikidata ist dann die Quelle"""
    lemma, form = {}, {}
    for i, (a, w, fs) in sorted(LEX.items(), key=lambda x: int(x[0][1:])):
        if w[:1] == "-" or w[-1:] == "-": continue
        lemma.setdefault((a, w), i)
        if a in "PZU" or a == "": [form.setdefault(f, i) for f, _ in fs]
    r = []
    for t, art, klassen in (("verben", "Verb", "V"), ("adjektive", "Adjektiv", "A"), ("substantive", "Substantiv", "S"), ("unveraenderlich", "Unveränderlich", "UPZ")):
        for z in (WURZEL / "daten/abgeleitet" / (t + ".tsv")).read_text(encoding="utf-8").splitlines():
            z = z.split("\t")
            if z[0][0] == "#" or z[-1] != "K": continue
            i = next((lemma[a, z[0]] for a in (*klassen, *([""] if t == "unveraenderlich" else [])) if (a, z[0]) in lemma), None)
            if i: r.append((z[0], art, i))
    for art, w, _ in alle():
        i = next((lemma[a, w] for a in (*("PZU" if art in ("Pronomen", "Zahl") else "S"), "") if (a, w) in lemma), None) or art in ("Pronomen", "Zahl") and form.get(w)
        if i: r.append((w, art, i))
    return sorted(set(r))


UNGEBEUGT = woerter("wikidata_ungebeugt.txt")


def main():
    W = set(open(sys.argv[1], encoding="utf-8").read().split())
    namen = woerter("eigennamen.txt") - woerter("wikidata_erlaubt.txt"); weg = woerter("wikidata_streichen.txt") if (ABL / "wikidata_streichen.txt").exists() else set()
    global LEX; LEX = lexeme()
    aus = collections.defaultdict(dict); raus = {}; schlecht = []; beugung = {}
    da = {z[0]: z for z in (x.rstrip("\n").split("\t") for x in open(WURZEL / "daten/abgeleitet/substantive.tsv", encoding="utf-8")) if not z[4]}
    for i, (a, w, fs) in sorted(LEX.items(), key=lambda x: int(x[0][1:])):
        k = K(w)
        if not gueltig(k): continue
        if a in ("N", "N3") or a == "S" and (w in namen or w[1:] != w[1:].lower()):
            if k not in W: raus.setdefault(k, (w, "N3" if a == "N3" or w[1:] != w[1:].lower() else "N1", i))
            continue
        if w in weg or not re.fullmatch(r"[^\W\d_]+", w) or len(k) <= 3 and w != "hüf": continue
        neu = lambda formen: any(K(f) not in W and gueltig(K(f)) for f in formen)
        if a == "S" and w[0].isupper() and w not in aus["substantive"]:
            gen, pl, wa = substantiv(w, fs)
            if w in da and fs and not wa and w not in beugung:      # weitere Endungen für vorhandene Wörter (Bundes, Bunds)
                g0, p0 = da[w][1].split(","), da[w][2].split(",")
                if set(filter(None, gen.split(","))) - set(g0) or set(filter(None, pl.split(","))) - set(p0): beugung[w] = (gen, pl, i)
            if neu([w] + pl.split(",") + ([] if w in da else [w + e for e in gen.split(",")])) or wa and neu([w]): aus["substantive"][w] = (gen, pl, wa, i, "" if fs else "?")
        elif a == "A" and w[0].islower() and (k not in W or w[-1] not in "aeiouy" and w not in UNGEBEUGT and neu([w + "e"])) and w not in aus["adjektive"]:
            ko = [f for f, x in fs if KOMP in x]
            aus["adjektive"][w] = ("u" if any(re.search("[äöü]", f) and not re.search("[äöü]", w) for f in ko) else "k" if ko else "", i)
        elif a == "V" and w not in aus["verben"]:
            v = VON_HAND.get(w) or (verb(w, fs) if fs else ohne_formen(w))
            if v and (k not in W or neu(f for f, _ in G.verb(w, *v))): aus["verben"][w] = (*v, i)
            elif fs and not v: schlecht.append(w)
        elif a == "U" and k not in W and w not in aus["unveraenderlich"]: aus["unveraenderlich"][w] = (i,)
    bekannt = {z[0]: (z[1], z[2], z[4]) for z in (x.rstrip("\n").split("\t") for x in open(WURZEL / "daten/abgeleitet/substantive.tsv", encoding="utf-8")) if z[0][0] != "#"}
    geschlecht = dict(z.split(",") for z in (WURZEL / "quellen/wikidata/geschlecht.csv").read_text().split())
    bekannt |= {w: z for w, z in aus["substantive"].items() if z[4] != "?"}
    for w, z in list(aus["substantive"].items()):
        if z[4] == "?":
            b = kopf(w, bekannt)
            if b: aus["substantive"][w] = (*b[:3], z[3], "wie " + b[3])
            else: aus["substantive"][w] = (*nach_endung(w, geschlecht.get(z[3])), "", z[3], "nach Endung")
    for n, d in aus.items():
        with open(ABL / f"wikidata_{n}.tsv", "w", encoding="utf-8") as f: f.writelines("\t".join((w, *z)) + "\n" for w, z in sorted(d.items()))
        print(n, len(d))
    with open(ABL / "wikidata_beugung.tsv", "w", encoding="utf-8") as f: f.writelines("\t".join((w, *z)) + "\n" for w, z in sorted(beugung.items()))
    print("weitere Beugung", len(beugung)); bel = belege()
    with open(ABL / "wikidata_belege.tsv", "w", encoding="utf-8") as f: f.writelines("\t".join(z) + "\n" for z in bel)
    print("bisher ohne Trennmuster-Beleg, jetzt Wikidata", len(bel))
    with open(ABL / "wikidata_ausschluss.tsv", "w", encoding="utf-8") as f: f.writelines("\t".join((k, *z)) + "\n" for k, z in sorted(raus.items()))
    print("ausgeschlossen", len(raus), "Verben ohne passendes Muster", len(schlecht), " ".join(schlecht[:150]))


if __name__ == "__main__":
    main()

"""Pfade, Zwischenspeicher und Einlesen der Quellen"""
import collections, csv, functools, glob, gzip, importlib.util, pathlib, pickle, re, sys
WURZEL = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WURZEL))
from woerterbuch import grammatik as G
HIER = pathlib.Path(__file__).resolve().parent
QUELLEN = WURZEL / "quellen/grundformen"; BAU = WURZEL / "bau/grundformen"; ABL = WURZEL / "werkzeug/ableitung/daten"
BAU.mkdir(parents=True, exist_ok=True); csv.field_size_limit(10**9)
K = functools.lru_cache(None)(G.spielform)
spielbar = re.compile("[A-ZÄÖÜ]{2,15}").fullmatch
einzelwort = re.compile("[A-ZÄÖÜ][a-zäöüß]+").fullmatch
um = lambda s: re.sub("(au|[aou])(?=[^aeiouäöüy]*$)", lambda m: {"au": "äu", "a": "ä", "o": "ö", "u": "ü"}[m[0]], s, count=1)
klein_an = lambda w: w[0].lower() + w[1:]


def speicher(name, f):
    p = BAU / f"{name}.pkl"
    if p.exists(): return pickle.loads(p.read_bytes())
    r = f(); p.write_bytes(pickle.dumps(r, 4)); return r


def tabelle(p): return csv.DictReader(open(p, encoding="utf-8", newline=""))
def woerter(p): return {w for z in open(p, encoding="utf-8") if z[0] != "#" for w in z.split()}
def spalte(name, s): return {z[s] for p in glob.glob(str(QUELLEN / f"wikidata/{name}.csv")) for z in tabelle(p) if z[s]}


def artikel():
    """(Artikelname, Q-Nummer) -> [Klassen, ist selbst eine Klasse]"""
    d = {}
    for f in sorted(glob.glob(str(QUELLEN / "wikidata/artikel_*.csv"))):
        for z in tabelle(f):
            if not spielbar(K(z["w"])): continue
            e = d.setdefault((z["w"], z["i"].rsplit("/", 1)[1]), [set(), False])
            if z["k"]: e[0].add(z["k"])
            e[1] |= z["o"] == "true"
    return d


def klassen():
    """Bezeichnung einer Klasse -> Q-Nummer"""
    d = {}
    for f in sorted(glob.glob(str(QUELLEN / "wikidata/klassen_*.csv"))):
        for z in tabelle(f):
            if spielbar(K(z["w"])): d.setdefault(z["w"], z["i"].rsplit("/", 1)[1])
    return d


def normdatei():
    """Nummer -> (Arten, Bezeichnungen ohne Zusatz in Klammern)"""
    art = collections.defaultdict(set); name = collections.defaultdict(set)
    for b in gzip.open(QUELLEN / "normdatei.ttl.gz", "rt", encoding="utf-8").read().split(" .\n\n"):
        m = re.match(r"\s*<https://d-nb.info/gnd/([^>/]+)>", b)
        if not m: continue
        art[m[1]] |= set(re.findall(r"\ba gndo:(\w+)", b))
        for _, x in re.findall(r'gndo:(preferred|variant)NameForTheSubjectHeading\s+((?:"(?:[^"\\]|\\.)*"(?:@\w+)?\s*,?\s*)+)', b):
            for y in re.findall(r'"((?:[^"\\]|\\.)*)"', x): name[m[1]].add(re.sub(r"\s*<.*?>|\s*\(.*?\)", "", y))
    return {i: (art[i], name[i]) for i in name}


def books():
    """Schreibweise -> (Bände, als Substantiv, Adjektiv, Verb, Adverb, anderes), mindestens 15 Bände ab 1970"""
    d = {}; platz = {"NOUN": 1, "ADJ": 2, "VERB": 3, "ADV": 4}
    for i in range(8):
        mit = []
        for z in open(QUELLEN / f"books/{i}.tsv", encoding="utf-8"):
            w, n, v = z.rstrip("\n").split("\t"); g, _, p = w.partition("_")
            if not p:
                if int(v) >= 15 and spielbar(K.__wrapped__(g)): d[g] = [int(v), 0, 0, 0, 0, 0]
            elif int(v) >= 5: mit.append((g, p, int(n)))
        for g, p, n in mit:
            if g in d: d[g][platz.get(p, 5)] += n
    return {w: tuple(e) for w, e in d.items()}


def bestand():
    """Formen und Grundformen der abgeleiteten Tabellen, sie dienen nur zum Zerlegen und Zurückführen"""
    sp = importlib.util.spec_from_file_location("bestand", WURZEL / "werkzeug/ableitung/bestand.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.bestand()


def einzeln_geprueft():
    """(Grundform, Wortart) -> Herkunft der Wörter aus daten/einzeln_geprueft.tsv"""
    z = [x.rstrip("\n").split("\t") for x in open(HIER / "daten/einzeln_geprueft.tsv", encoding="utf-8") if x[0] != "#"]
    return {(w, a): "einzeln geprüft: " + g for w, a, g in z}

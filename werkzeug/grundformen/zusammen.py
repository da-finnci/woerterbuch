"""Führt die fünf Quellen zu Grundformen zusammen: (Grundform, Wortart) -> {Quelle: Nummer}"""
import importlib.util, random
from formen import *
from german_wordlist import enz
gross = re.compile("[A-ZÄÖÜ][a-zäöüßéèêáàâóòôíìîúùûçñëïåæøœ]+").fullmatch
klein_ = re.compile("[a-zäöüßéèêáàâóòôíçñëï]{2,}").fullmatch
ADJEKTIV = re.compile("(isch|ig|lich|bar|haft|los|sam|ell|al|iv|ös|är|ant|ent|frei|förmig)$").search
ND_ARTEN = {"SubjectHeadingSensoStricto", "NomenclatureInBiologyOrChemistry", "CharactersOrMorphemes"}
L = collections.defaultdict(dict)


def dazu(g, art, q, nr=""): L[g, art].setdefault(q, nr)


def lexeme():
    sp = importlib.util.spec_from_file_location("wf", WURZEL / "werkzeug/ableitung/wikidata_finden.py"); wf = importlib.util.module_from_spec(sp); sp.loader.exec_module(wf)
    return [(nr, w, a) for nr, (a, w, _) in wf.lexeme().items()]


def bezeichnung(w, q, nr):
    """Einwortige Bezeichnung (meist Einzahl) auf ihre Grundform zurückführen"""
    if gross(w):
        k = K(w)
        if (w, "Substantiv") in L: dazu(w, "Substantiv", q, nr); return
        if k in NF:
            for g, _ in NF[k]: dazu(g, "Substantiv", q, nr)
            return
        g, art = substantiv(w, lambda x: (x, "Substantiv") in L)
        if art == "Kopf" and w not in g:
            for x in g: dazu(x, "Substantiv", q, nr)
        elif art == "Infinitiv": return
        elif art == "weiblich": dazu(w[:-3], "Substantiv", q, nr)
        elif art == "Endung" and any(w.startswith(x) and w[len(x):] in ("s", "n", "en", "nen", "e") for x in g):
            for x in g: dazu(x, "Substantiv", q, nr)
        else: dazu(w, "Substantiv", q, nr)
    elif klein_(w):
        k = K(w)
        if k in KF:
            for g, a in KF[k]: dazu(g, a, q, nr)
        elif ADJEKTIV(w): dazu(w, "Adjektiv", q, nr)
        elif w in VERBEN or re.search("(ieren|eln|ern)$", w): dazu(w, "Verb", q, nr)


def zusammen():
    # 1. Trennmuster-Wortliste und Wikidata-Lexeme. Was bisher nur aus Sprachkenntnis kam, zählt hier nicht.
    for (g, a), q in Q.items():
        if a in ("Zahl", "Pronomen", "Ton- und Buchstabenname"): dazu(g, a, "RG", "geschlossene Wortart")
        for x in q:
            if x == "TM": dazu(g, a, "TM")
            elif x.startswith("WD"): dazu(g, a, "WD", x[3:])
    for nr, w, a in speicher("lexeme", lexeme):
        if a in ("N", "N3") or not spielbar(K(w)): continue                      # Namen und Kürzel
        art = {"S": "Substantiv", "V": "Verb", "A": "Adjektiv"}.get(a, "Unveränderlich")
        if art == "Substantiv" and not gross(w) or art != "Substantiv" and not klein_(w): continue
        if (w, art) in L and "WD" not in L[w, art]: dazu(w, art, "WD", nr)
        if (w, art) not in L and not (art == "Substantiv" and K(w) in KF and klein_an(w) in VERBEN): dazu(w, art, "WD", nr)
    # 2. german-wordlist
    for g, a in speicher("german_wordlist", enz): dazu(g, "Unveränderlich" if a == "?" else a, "GW")
    # 3. Wikidata-Artikel und Klassen, Normdatei. Personen, Orte, Firmen, Werke und Marken bleiben nach Regel N1 draußen.
    ort = spalte("art_siedlung", "k") | spalte("art_region", "k"); volk = spalte("art_volk", "k"); spr = spalte("art_sprache", "k")
    gut = {z.split("\t")[0] for z in open(HIER / "daten/wikidata_klassen.tsv", encoding="utf-8") if z[0] != "#"} - ort - volk - spr
    name = {"Q5", "Q101352", "Q202444", "Q12308941", "Q11879590", "Q3409032"}
    wa = {}
    for (w, i), (k, o) in speicher("artikel", artikel).items():
        if o and not k & (ort | spr | volk | name) or not k or k & gut: wa.setdefault(w, i)
    nd = {}
    for i, (t, x) in speicher("normdatei", normdatei).items():
        if t & ND_ARTEN or not t:
            for w in x:
                if spielbar(K(w)): nd.setdefault(w, i)
    for q, d in (("WA", wa), ("WB", speicher("klassen", klassen)), ("ND", nd)):
        for w in sorted(d): bezeichnung(w, q, d[w])
    return dict(L)


if __name__ == "__main__":
    P = speicher("quellen", zusammen); print("Grundformen aus den Quellen:", len(P))

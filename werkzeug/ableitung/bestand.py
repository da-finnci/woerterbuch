"""Grundformen und Formen aus den abgeleiteten Tabellen (daten/abgeleitet/).

Die Ableitung selbst, das Sammeln und das Filtern der Grundformen nutzen sie zum Zerlegen von Zusammensetzungen und zum Zurückführen von Formen.
python3 werkzeug/ableitung/bestand.py ziel.txt     schreibt alle Spielwörter daraus
"""
import collections, sys
from pathlib import Path
WURZEL = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WURZEL))
from woerterbuch import grammatik as G
from woerterbuch.bauen import adjektivformen, ausschluss, gueltig, tabelle
from woerterbuch.klassen import alle, grundform


def eintraege():
    """Liefert (Wortart, Grundform, Quelle, Formen). Quelle: T = Trennmuster-Wortliste, K = Sprachkenntnis von Claude Opus 5.6, WD:L... = Wikidata-Lexem"""
    t = lambda n: tabelle(f"abgeleitet/{n}.tsv")
    for w, vor, kv, ge, p, z, e, u, q in t("verben"):
        yield "Verb", w, q, G.verb(w, vor, kv, ge=bool(ge), passiv=bool(p), zu=bool(z), stummes_e=bool(e), unpersoenlich=bool(u), getrennt=True)
    for w, s, til, a, i, q in t("adjektive"): yield "Adjektiv", w, q, adjektivformen(w, s, til, a, i)
    for w, g, pl, f, a, q in t("substantive"):
        yield "Substantiv", w, q, G.substantiv(w, g.split(",") if g else (), pl.split(",") if pl else (), dativ_e=not f, wie_adjektiv=bool(a))
    for w, q in t("unveraenderlich"): yield "Unveränderlich", w, q, [(w, "unveränderlich")]
    beleg = {(w, art): q for w, art, q in t("klassen_quellen")}
    for art, w, b in alle(): yield art, grundform(art, w, b), beleg.get((w, art), "K"), [(w, b)]


def bestand():
    """-> {(Grundform, Wortart): Quellen}, {Form: {(Grundform, Wortart)}}"""
    weg = ausschluss(); roh = collections.defaultdict(list); q = collections.defaultdict(set); f = collections.defaultdict(set)
    for art, w, quelle, formen in eintraege():
        for x, b in formen:
            k = G.spielform(x)
            if gueltig(k) and k not in weg: roh[k].append((w, art, quelle, b.startswith("getrennt")))
    for k, z in roh.items():
        for w, art, quelle, getrennt in z:
            if getrennt and not all(x[3] for x in z): continue            # getrennte Formen nur, wo es das Wort sonst nicht gibt
            f[k].add((w, art)); q[w, art] |= {{"T": "TM", "K": "KI"}.get(x[0], x) for x in quelle.split(",")}
    return dict(q), dict(f)


if __name__ == "__main__":
    Path(sys.argv[1]).write_text("\n".join(sorted(bestand()[1])) + "\n", encoding="utf-8")

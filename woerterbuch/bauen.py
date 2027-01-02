"""Baut aus den Grundform-Tabellen die Wortliste: jede erlaubte Form in Spielschreibung, 2 bis 15 Buchstaben."""
import argparse
import csv
from pathlib import Path
from . import grammatik as G
from .klassen import alle, grundform as klassen_grundform

WURZEL = Path(__file__).resolve().parent.parent
DATEN = WURZEL / "daten"
BUCHSTABEN = set("ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ")


def tabelle(name, ordner=DATEN):
    for z in (ordner / name).read_text(encoding="utf-8").splitlines():
        if not z.startswith("#"):
            yield z.rstrip("\n").split("\t")


def grundformen():
    """(Grundform, Wortart) -> Quellen, aus grundformen/grundformen.csv"""
    with open(WURZEL / "grundformen/grundformen.csv", encoding="utf-8-sig", newline="") as f:
        return {(z["Grundform"], z["Wortart"]): z["Quellen"] for z in csv.DictReader(f, delimiter=";")}


def eintraege():
    """Liefert (Wortart, Grundform, Funktion ohne Argumente, die die Formen liefert)."""
    for w, vor, kv, ge, p, z, e, u, nur in tabelle("verben.tsv"):
        teil = vor.rstrip("=")                              # not= in notlanden: notgelandet, aber nicht „landet not“
        yield "Verb", w, lambda w=w, t=teil, l=teil == vor, kv=kv, ge=ge, p=p, z=z, e=e, u=u, nur=nur: G.verb(
            w, t, kv, ge=bool(ge), passiv=bool(p), zu=bool(z), stummes_e=bool(e), unpersoenlich=bool(u), getrennt=l, nur=nur)
    for partizip, w in tabelle("partizipien_mit_steigerung.tsv") if (DATEN / "partizipien_mit_steigerung.tsv").exists() else ():
        art = "Partizip I, " if partizip.endswith("nd") else "Partizip II, "
        yield "Verb", w, lambda f=partizip, art=art: [(x, art + b) for x, b in G.adjektiv(f, "k") if not b.startswith("Positiv")]
    for w, s, t, a, i in tabelle("adjektive.tsv"):
        yield "Adjektiv", w, lambda w=w, s=s, t=t, a=a, i=i: adjektivformen(w, s, t, a, i)
    for w, g, pl, f, a in tabelle("substantive.tsv"):
        yield "Substantiv", w, lambda w=w, g=g, pl=pl, f=f, a=a: G.substantiv(
            w, g.split(",") if g else (), pl.split(",") if pl else (), dativ_e=not f, wie_adjektiv=bool(a))
    erlaubt = grundformen()
    for w, a, form, b in tabelle("weitere_formen.tsv"):      # A9: bös zu böse
        yield a, w, lambda form=form, b=b: [(form, b)]
    for w, a in erlaubt:
        if a == "Unveränderlich":
            yield a, w, lambda w=w: [(w, "unveränderlich")]
    for art, form, b in alle():
        w = klassen_grundform(art, form, b)
        if (w, art) in erlaubt:
            yield art, w, lambda f=form, b=b: [(f, b)]


def adjektivformen(w, s, t, a, i):
    if i:                                                   # A6: sexy, aber sexyer, sexyste
        return [(w, "Positiv, unveränderlich")] + ([x for x in G.adjektiv(w, s) if not x[1].startswith("Positiv")])
    return G.adjektiv(w, s, t, nur_attributiv=bool(a))


def gueltig(spielform, kurz=2, lang=15):
    return kurz <= len(spielform) <= lang and set(spielform) <= BUCHSTABEN


def ausschluss():
    return {z[0] for z in tabelle("ausschluss.tsv")}


def bauen(kurz=2, lang=15):
    """Menge aller Spielwörter"""
    r = set()
    for _, _, formen in eintraege():
        r.update(G.spielform(f) for f, _ in formen())
    return {w for w in r if gueltig(w, kurz, lang)} - ausschluss()


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("ziel", nargs="?", default=str(WURZEL / "wortliste.txt"))
    a.add_argument("--laenge", type=int, default=15, help="größte Wortlänge")
    x = a.parse_args()
    liste = sorted(bauen(lang=x.laenge))
    Path(x.ziel).write_text("\n".join(liste) + "\n", encoding="utf-8")
    print(f"{len(liste)} Wörter -> {x.ziel}")

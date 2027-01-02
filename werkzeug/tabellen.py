"""Setzt die Beugungstabellen in daten/ zusammen: eine Zeile je Grundform aus grundformen/grundformen.csv.

Die Angaben kommen aus zwei Dateien:
  daten/beugung.tsv      Beugung, die Claude Opus 5.6 für ein Wort einzeln angegeben hat (Schreibweise: bewertung/prompt_bedeutung.md)
  daten/abgeleitet/*.tsv Beugung, die ein Programm aus der Trennmuster-Wortliste und Wikidata abgeleitet hat
Steht ein Wort in beiden, gilt beugung.tsv.
"""
import collections, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from woerterbuch import grammatik as G
from woerterbuch.bauen import DATEN, eintraege, grundformen, tabelle

SV, UV = G.starke_verben(), G.unregelmaessige_verben()
ABL = Path(__file__).resolve().parent / "ableitung/daten"
STUMM = {w for z in (ABL / "stummes_e.txt").read_text(encoding="utf-8").splitlines() if z[:1] != "#" for w in z.split()}
FREI = {"fragen", "hauen", "löschen", "schrecken", "verlöschen", "kaufen", "brauchen"}         # starke und schwache Formen gelten immer nebeneinander
NUR_ALLEIN = {"stehen": "steht/stand/standen", "löschen": "lischt,löscht/losch,löschte/löscht"}      # stund und geloschen gibt es nur beim einfachen Verb
MODAL = {"wollen", "sollen", "können", "dürfen", "müssen", "mögen"}


# ------------------------------------------------------------------ Verben

def stammformen(kern, ge, e):
    """er-Präsens, er-Präteritum und Partizip II, wie die Formenbildung sie ohne weitere Angabe bildet"""
    fin, _, pp = G._einfaches_verb(kern, ge, e)
    er = {f for f, b in fin if re.search(r"(^|[ /])er(/\S+)? Präsens|ich/er Präs", b)}
    return er, {f for f, b in fin if re.search("ich/er Präteritum|er/sie/es Prät", b)}, set(pp)


def schwach(kern):
    s = G.stamm(kern)
    return s + ("e" if G._braucht_e(s) and not kern.endswith(("eln", "ern")) else "") + "t"


def auswahl(kern, ge, e, praesens, praet, partizip):
    """None, wenn die genannten Formen nicht zum Grundverb passen; sonst '' oder die Stammformen, die allein gelten"""
    if ge:
        if not all(x.startswith("ge") for x in partizip): return None
        partizip = {x[2:] for x in partizip}
    text = lambda: "/".join(",".join(sorted(x)) for x in (praesens, praet, partizip))
    s = schwach(kern)
    if (kern in SV or kern in UV) and kern not in MODAL and (praesens, praet, partizip) == ({s}, {s + "e"}, {s}):
        return "" if kern in FREI else text()
    a, b, c = stammformen(kern, ge, e)
    c = {x[2:] for x in c} if ge else c
    if not (praesens <= a and praet <= b and partizip <= c): return None
    if kern not in SV or kern in FREI: return ""
    stark = {x for x in SV[kern][1] if x != "*"}
    if praet & stark: praet = praet | stark                               # hob und hub bleiben beide
    weniger = s + "e" not in praet and "*" in SV[kern][1] or stark and not praet & stark or c - partizip and praet != {s + "e", *stark}
    return text() if weniger else ""


def verbzeilen(w, angabe, bisher):
    """Tabellenzeilen zu 'ab+schreiben, schreibt, schrieb, abgeschrieben, a'; mehrere Lesarten trennt ' ; '"""
    r = []
    for lesart in angabe.split(" ; "):
        inf, praesens, praet, partizip, art = (x.strip() for x in lesart.split(","))
        teil = inf.split("+")[0] if "+" in inf else ""
        praesens, praet, partizip = (set(x.split("/")) for x in (praesens, praet, partizip))

        def suche(partizip):
            teile = [teil]
            if not teil:                                                  # notgelandet: ge- in der Mitte
                for m in re.finditer("ge", min(partizip)):
                    v = min(partizip)[:m.start()]
                    if len(v) > 1 and w.startswith(v) and len(w) - len(v) > 3 and v not in ("be", "ver", "er", "ent", "zer"): teile.append(v)
            for t in teile:
                rest = w[len(t):]; ohne = (lambda x: {y[len(t):] for y in x}) if t != teil else (lambda x: x)
                alt = [z for z in bisher if z[1] == t]
                vorsilben = [z[2] for z in alt] + [""] + [rest[:i] for i in range(2, len(rest) - 2) if rest[i:] in SV or rest[i:] in UV]
                e = "e" if rest in STUMM or any(z[6] for z in alt) else ""
                for kv in dict.fromkeys(vorsilben):
                    weg = lambda x: {y[len(kv):] for y in x}
                    for ge in ("ge", "") if not kv else ("",):
                        nur = auswahl(rest[len(kv):], ge, e, weg(ohne(praesens)), weg(ohne(praet)), {y[len(t) + len(kv):] for y in partizip})
                        if nur is not None:
                            return (w, t + ("=" if t != teil else ""), kv, ge, "p" if art in "as" else "", "z" if art == "a" and t else "", e, "u" if art == "u" else "", nur)
        z = suche(partizip)
        r += [z] if z else [suche({p}) for p in sorted(partizip)]
    if None in r: print("Verb passt nicht:", w, angabe)
    return [z for z in r if z]


# ------------------------------------------------------------------ Substantive und Adjektive

ENDUNG_S = re.compile("[sßxz]$")


def substantiv(w, angabe):
    """'es,s/Häuser' -> Genitivendungen, Plural, ohne Dativ-e, wie Adjektiv"""
    if angabe == "adj": return w, "", "", "", "a"
    if angabe == "pl": return w, "pl", "", "", ""
    genitiv, _, plural = angabe.partition("/")
    return w, genitiv.replace("0", ""), plural.replace("x", "") if plural == "x" else plural, "", ""


def mit_s(z):
    """S1: Neben -es steht auch -s, außer nach s, ß, x und z"""
    g = z[1].split(",")
    return (z[0], ",".join(g + ["s"]), *z[2:]) if "es" in g and "s" not in g and not ENDUNG_S.search(z[0]) else z


# S5: Fremdwörter und Wörter mit unbetonter Endsilbe haben nur -s: des Motors, des Symbols, des Abends
NUR_S = re.compile(r"(papier|[^aeiouäöü]{1,2}[aeiouäöü].*([^aeou]in|[tnikms]om|[pshdbm]ol|[^aeiou][zlsrn]it|ith|[fp]h?on|skop|gan|tum|hiv|[fb]il|[kx]emplar|ular|sam|kül)|abend|dutzend|opp|rrh|kerl|orden|angel|omen|ester|imker|äther|elfer|erpel|ekel|ingwer|obstler|oxer|possekel|älpler|ärger|schmer|tabak|motor|faktor)$", re.I)
NICHT = re.compile("termin$", re.I)


def nur_s(w, pl):
    return bool(NUR_S.search(w) and not NICHT.search(w) or pl and all(p == w + "en" for p in pl.split(",")) and w.endswith("or"))


def mit_es(zeilen):
    """S5: Hat der letzte Teil -es und die gleiche Mehrzahl, gilt -es auch in der Zusammensetzung: Nebenraumes wie Raumes"""
    zeilen = [(w, "s" if set(g.split(",")) == {"es", "s"} and nur_s(w, pl) else re.sub(",s|,es", "", g) if w.endswith("herr") else g, pl, f, a) for w, g, pl, f, a in zeilen]
    kopf = collections.defaultdict(set); klein = {w.lower() for w, _ in wort}
    for w, g, pl, f, _ in zeilen:
        if "es" in g.split(",") and not f: kopf[w] |= {p.lower() for p in pl.split(",") if p}
    for z in zeilen:
        w, g, pl, f, a = z
        if g == "s" and pl and not nur_s(w, pl):
            for i in range(2, len(w) - 2):
                k = kopf.get(w[i:].capitalize()); v = w[:i].lower()
                if k and any(v[:len(v) - len(fuge)] in klein or v[:len(v) - len(fuge)] + "e" in klein or v[:len(v) - len(fuge)] + "en" in klein for fuge in ("", "s", "n", "en", "es", "er", "-") if v.endswith(fuge)):
                    if {p[i:].lower() for p in pl.split(",")} <= k: z = (w, "es,s", pl, "", a)
                    break
        yield z


AUF_ER = re.compile(r"(sicher|bieder|bitter|finster|hager|heiser|heiter|locker|lecker|mager|munter|sauber|schütter|tapfer|wacker|schwanger|düster|duster|proper|lauter|hehler)$")


def tilgung(w):
    """A4: Ausfall von e im Stamm"""
    if re.search("[ae]uer$", w) or AUF_ER.search(w): return "r"
    if w.endswith("en") and len(w) > 4 and w[-3] not in "naeiouäöüy" and len(re.findall("[aeiouäöüy]+", w)) > 1: return "n"
    return ""


def schreibe(name, kopf, zeilen):
    zeilen = sorted(set(zeilen))
    (DATEN / name).write_text("# " + "\t".join(kopf) + "\n" + "".join("\t".join(z) + "\n" for z in zeilen), encoding="utf-8")
    print(name, len(zeilen))


if __name__ == "__main__":
    wort = grundformen(); ki = {(w, a): b for w, a, b in tabelle("beugung.tsv")}; alt = collections.defaultdict(list)
    for name, art in (("verben", "Verb"), ("adjektive", "Adjektiv"), ("substantive", "Substantiv")):
        for z in tabelle(f"abgeleitet/{name}.tsv"): alt[z[0], art].append(tuple(z[:-1]))
    mehr = collections.defaultdict(list)
    for w, g, pl in tabelle("weitere_lesarten.tsv"): mehr[w].append((w, g, pl, "", ""))
    v, adj, s, fehlt = [], [], [], []
    for w, a in wort:
        b = ki.get((w, a)); bisher = alt[w, a]
        if a in ("Verb", "Adjektiv", "Substantiv") and not b and not bisher: fehlt.append(w)
        elif a == "Verb": v += verbzeilen(w, b, bisher) if b else [(*z, "") for z in bisher]
        elif a == "Adjektiv":
            if not b: adj += bisher
            elif b == "i": adj.append((w, bisher[0][1] if bisher and w.endswith("y") else "k" if w.endswith("y") else "", "", "", "i"))
            else: adj.append((w, b.strip("-"), bisher[0][2] if bisher else tilgung(w), bisher[0][3] if bisher else "", ""))
        elif a == "Substantiv": s += [mit_s(z) for z in ([substantiv(w, b)] if b else bisher) + mehr[w]]
    def fertig(z):
        kern = z[0][len(z[1].rstrip("=")) + len(z[2]):]
        if kern == "haben" and z[1]: z = (*z[:4], "", "", *z[6:])           # angehabt wird nicht gebeugt
        return (*z[:8], NUR_ALLEIN[kern]) if kern in NUR_ALLEIN and kern != z[0] and not z[8] else z
    v = [fertig(z) for z in v]
    schreibe("verben.tsv", ["Infinitiv", "trennbar", "feste Vorsilbe", "Partizip mit ge-", "Partizip II beugbar (p)", "zu-Partizip (z)", "stummes e (e)", "unpersönlich (u)", "nur diese Stammformen"], v)
    schreibe("adjektive.tsv", ["Grundform", "Steigerung (k, u)", "Tilgung (r, f, F, n, x)", "nur attributiv (a)", "ungebeugt (i)"], adj)
    schreibe("substantive.tsv", ["Nominativ Singular", "Genitivendungen", "Plural", "ohne Dativ-e (f)", "wie Adjektiv (a)"], mit_es(s))
    # A5: gesteigerte Partizipien, die keine eigene Grundform sind: abgenutzter zu abnutzen
    gesteigert = {w for z in (ABL / "partizip_adjektive.txt").read_text(encoding="utf-8").splitlines() if z[:1] != "#" for w in z.split() if (w, "Adjektiv") not in wort}
    p = [(f, w) for a, w, formen in eintraege() if a == "Verb" for f, b in formen() if f in gesteigert and b in ("Partizip I, ungebeugt", "Partizip II, ungebeugt")]
    schreibe("partizipien_mit_steigerung.tsv", ["Partizip", "Verb"], p)
    if fehlt: print("ohne Beugung:", len(fehlt), fehlt[:20])

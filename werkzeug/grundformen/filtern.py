"""Sortiert unpassende Grundformen aus: grundformen/grundformen_gesammelt.csv -> grundformen/grundformen.csv und grundformen/grundformen_aussortiert.csv (Regeln F1 bis F12)"""
from kandidaten import *
GRENZE = 4                                                  # F6: so viele Punkte braucht ein Wort mindestens
NAMENSQUELLEN = {"WA", "WB", "ND"}                          # F7: reichen allein nicht
STUFE_MIN = 5                                               # F8: ab dieser Stufe der KI-Bewertung bleibt ein Wort
STUFE_DUDEN = 3                                             # F8: ab dieser Stufe, wenn es im Duden von 1890 steht
SPALTEN = ["Grundform", "Wortart", "Quellen", "Herkunft", "Bände"]


def lesen(p):
    with open(p, encoding="utf-8-sig", newline="") as f: return {(z["Grundform"], z["Wortart"]): z for z in csv.DictReader(f, delimiter=";")}


def schreiben(p, kopf, zeilen):
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        a = csv.DictWriter(f, kopf, delimiter=";", lineterminator="\n"); a.writeheader(); a.writerows(sorted(zeilen, key=lambda z: (K(z["Grundform"]), z["Grundform"], z["Wortart"])))


quellen = lambda z: {q.split(":")[0] for q in z["Quellen"].split(",")}
baende = lambda z: int(z["Bände"] or 0)
P = lesen(WURZEL / "grundformen/grundformen_gesammelt.csv"); WEG = {}; DAZU = {}
def weg(x, regel, grund): WEG.setdefault(x, (regel, grund))
with open(WURZEL / "bewertung/bewertung.csv", encoding="utf-8-sig", newline="") as f: BEWERTUNG = {(z["Grundform"], z["Wortart"]): z for z in csv.DictReader(f, delimiter=";")}
DUDEN = {(K(w), w[0].isupper()) for w in open(HIER / "daten/duden1890.txt", encoding="utf-8").read().split()}
EINZELN = einzeln_geprueft()
def eigen(q): return "KI" in q or "RG" in q and len(q) == 1

ART = speicher("artikel", artikel); LEX = speicher("lexeme", None)
ORT = spalte("art_siedlung", "k"); PERSON_ = {"Q5", "Q101352", "Q202444", "Q12308941", "Q11879590", "Q3409032"}
gut = {z.split("\t")[0] for z in open(HIER / "daten/wikidata_klassen.tsv", encoding="utf-8")}
NAME = {w for (w, _), (k, _) in ART.items() if k & (PERSON_ | ORT)}; SACHE = {w for (w, _), (k, o) in ART.items() if o or k & gut}
AUSWAHL = woerter(HIER / "daten/eigennamen.txt")
SACHE_ = woerter(HIER / "daten/keine_eigennamen.txt")
EIGEN = woerter(HIER / "daten/keine_formen.txt")
NAMEN_ART = dict(x.rstrip("\n").split("\t") for x in open(HIER / "daten/namen_und_marken.tsv", encoding="utf-8") if x[0] != "#")
FALSCH = {(z[0], z[1]): z[2] for z in (x.rstrip("\n").split("\t") for x in open(HIER / "daten/falsche_wortart.tsv", encoding="utf-8")) if z[0][0] != "#"}
UNBEKANNT = {(z[0], z[1]): z[2] for z in (x.rstrip("\n").split("\t") for x in open(HIER / "daten/bedeutung_unbekannt.tsv", encoding="utf-8")) if z[0][0] != "#"}
DOPPELT = {(z[0], z[1]): (z[2], z[3]) for z in (x.rstrip("\n").split("\t") for x in open(HIER / "daten/doppelt.tsv", encoding="utf-8")) if z[0][0] != "#"}
LEXNAME = {w for _, w, a in LEX if a in ("N", "N3")} - {w for _, w, a in LEX if a not in ("N", "N3")}
GEPRUEFT = {K(g) for g, _ in Q}                             # kurze Wörter, die einzeln geprüft sind
LEMMA = {K(w) for (w, a), z in P.items() if a == "Substantiv" and "WD" in quellen(z)}     # Marke ist eine Grundform, auch wenn sie zugleich Form von Mark ist
Q_VON = collections.defaultdict(set)
for x in Q: Q_VON[K(x[0])].add(x)
VERDECKT = {k for k in LEMMA if k in NF and all(K(x) != k for x, _ in NF[k])}
LATEIN = re.compile("(idae|inae|oidea|oideae|aceae|ales|iformes|ptera|phyta|phyceae|mycetes|mycota|virales|viridae|zoa|poda)$").search


def grundform(w, a):
    """Grundform, zu der w nur eine gebeugte Form ist, sonst ''"""
    k = K(w)
    if a == "Substantiv":
        g = {x for x, _ in NF.get(k, ())}
        if g:
            g = {x for x in g if (x, a) in P and K(x) != k and b(x) >= .2 * b(w)} if all(K(x) != k for x in g) else ()
            return min(g) if g else ""
        gefunden = ""
        for i in range(2, len(k) - 2) if len(w) == len(k) else ():
            t = k[i:]
            if t not in NF or not vorn(klein_an(w[:i])): continue
            g = {x for x, _ in NF[t]}
            if t in LEMMA or any(K(x) == t for x in g):                                   # der letzte Teil ist selbst eine Grundform
                if len(t) > 3 or not gefunden: return ""
            elif len(t) > 3: gefunden = gefunden or w[:i] + klein_an(min(g))
        return gefunden
    if a == "Adjektiv" and not w.endswith(("ste", "weise")):
        for e in ("e", "er", "es", "en", "em"):
            if w.endswith(e) and (w[:-len(e)], a) in P: return w[:-len(e)]
    if w[0].islower():
        for m in re.finditer("zu", w):
            v, n = w[:m.start()], w[m.end():]
            if (v in PART or v in ("down", "up", "out")) and v not in ("hin", "her", "da") and (n in VERBEN or n.endswith("end") and n[:-1] in VERBEN): return v + n.removesuffix("d")
    return ""


def vollform(w):
    """Richtige Grundform, wenn beim Zurückführen zu viel abgetrennt wurde (Venusfall statt Venusfalle), sonst ''"""
    for e in ("e", "en", "n"):
        x = w + e; k = K(x)
        if (x, "Substantiv") not in P and b(x) >= 15 and (not b(w) or e == "e" and b(x) >= 10 * b(w)) and len(x) == len(k) and any(k[i:] in VERDECKT and vorn(klein_an(x[:i])) for i in range(2, len(k) - 2)): return x
    return ""


ohne_umlaut = lambda w: re.sub("äu(?=[^aeiouäöü]*$)|[äöü](?=[^aeiouäöü]*$)", lambda m: {"äu": "au", "ä": "a", "ö": "o", "ü": "u"}[m[0]], w)
ADJEKTIVISCH = re.compile("(ig|lich|los|isch|bar|sam|haft|reif|heiß|weiß|rot|grün|grau|krank|reich|wert)$").search


def form_von(w, a, z, gut):
    """Behaltene Grundform, deren Beugung w schon ergibt, sonst ''. gut: (Grundform, Wortart) -> Eintrag"""
    k = K(w); n = baende(z)
    g = [x for x in sorted(NF.get(k, set()) | KF.get(k, set())) if K(x[0]) != k and x in gut]
    if a == "Substantiv":
        for x, y in g:
            if y == a and baende(gut[x, y]) >= .5 * n: return x                                                # Wassergräben
            if y == "Adjektiv" and re.search("e[rnms]?$", w) and not x.endswith(("zig", "ßig")): return x      # Norddeutsche
            if y == "Verb" and w.lower().startswith(x + "d"): return x                                         # Wissender
        for e in ("ens", "es", "ns", "s", "en", "n", "e"):                                                     # Krateren
            x = w[:-len(e)]
            if w.endswith(e) and len(x) > 3 and (e != "n" or x.endswith(("e", "er", "el"))) and "WD" in quellen(gut.get((x, a), {"Quellen": ""})) and baende(gut[x, a]) >= 3 * n: return x
    elif a == "Adjektiv":
        for x, y in g:
            if y == "Verb" and (w == x + "d" or w.endswith(("t", "en"))) or y == a and not w.endswith("weise"): return x      # begossen
        for x in (w[:-2], ohne_umlaut(w[:-2])) if w.endswith("er") else ():
            if (x, a) in gut: return x                                                                         # geräuschärmer
    elif a == "Verb":
        for x, y in g:
            if y == "Adjektiv" and len(w) > 8 and ADJEKTIVISCH(x): return x                                    # wohltätigen
    elif (w, a) not in Q and not any(K(x) == k for x, _ in Q_VON[k]): return g[0][0] if g else ""              # vorkeims
    return ""


def punkte(w, a, q, n):
    """Stellen der Zahl der Bände; 4 für ein Lexem in Wikidata oder eine Regel, 5 für die german-wordlist, 8 für Lexem und german-wordlist; je 1 für jede weitere Quelle;
    Verben 2 mehr, andere Wörter außer Substantiven 1 mehr; je vier Buchstaben über 7 einer weniger"""
    p = max(1, len(str(n))) + (8 if {"WD", "GW"} <= q else 5 if "GW" in q else 4 if q & {"WD", "RG"} else 0) + len(q & {"TM", "WA", "WB", "ND"})
    return p + {"Verb": 2, "Substantiv": 0}.get(a, 1) - max(0, len(K(w)) - 7) // 4


if __name__ == "__main__":
    for (w, a), z in P.items():
        q = quellen(z); x = (w, a)
        if q == {"KI"}: weg(x, "F11", "nur Sprachkenntnis der KI als Quelle"); continue
        if x in EINZELN or a in ("Zahl", "Pronomen", "Ton- und Buchstabenname"): continue
        if a == "Substantiv" and w in NAMEN_ART: weg(x, "F1", "Name: " + NAMEN_ART[w] if not NAMEN_ART[w].startswith("Marke") else NAMEN_ART[w])
        elif a == "Substantiv" and w not in SACHE_ and (w in AUSWAHL or w in LEXNAME and "TM" not in q and not w.endswith("sch") or w in NAME and "WD" not in q and ("GW" not in q or "TM" not in q and w not in SACHE)): weg(x, "F1", "Eigenname")
        elif not q & {"WD", "GW"} and not re.search("[aeiouäöüyàáâåæèéêëìíîïòóôøœùúû]", w.lower()): weg(x, "F2", "Kürzel ohne Selbstlaut")
        elif len(K(w)) <= 3 and K(w) not in GEPRUEFT: weg(x, "F3", "kurzes Wort ohne Prüfung")
        elif a == "Substantiv" and not q & {"WD", "GW"} and LATEIN(w): weg(x, "F4", "lateinischer Name einer Tier- oder Pflanzengruppe")
        elif "WD" not in q and (g := grundform(w, a)):
            weg(x, "F5", "Form von " + g)
            if (g, a) not in P and a == "Substantiv" and b(g): DAZU.setdefault((g, a), dict(z, Grundform=g, Herkunft="Einzahl zu " + w, Bände=b(g)))
        elif a == "Substantiv" and "WD" not in q and (g := vollform(w)):
            weg(x, "F5", "falsche Grundform von " + g); DAZU.setdefault((g, a), dict(z, Grundform=g, Herkunft="berichtigt aus " + w, Bände=b(g)))
    for (w, a), z in (P | DAZU).items():
        q = quellen(z)
        if (w, a) in WEG or (w, a) in EINZELN or a in ("Zahl", "Pronomen", "Ton- und Buchstabenname"): continue
        p = punkte(w, a, q, baende(z))
        if p < GRENZE: r = "F6", f"zu wenig belegt ({p} Punkte)"
        elif len(K(w)) > 3 and q <= NAMENSQUELLEN: r = "F7", "nur aus Artikelnamen, Klassen oder Normdatei"
        else: continue
        if (w, a) in P: weg((w, a), *r)
        else: del z["Bände"]
    DAZU = {x: z for x, z in DAZU.items() if "Bände" in z}
    GUT = {x: z for x, z in (P | DAZU).items() if x not in WEG}
    for (w, a), z in list(GUT.items()):
        if "WD" in quellen(z) or (w, a) in EINZELN or a in ("Zahl", "Pronomen", "Ton- und Buchstabenname") or (w, a) not in P or w in EIGEN: continue
        if g := form_von(w, a, z, GUT): weg((w, a), "F5", "Form von " + g); del GUT[w, a]
    offen = 0; BELEGT = {}
    for (w, a), z in list(GUT.items()):
        if (w, a) in EINZELN: BELEGT[w, a] = GUT[w, a] = dict(z, Herkunft=EINZELN[w, a]); continue
        if a in ("Zahl", "Pronomen", "Ton- und Buchstabenname") or len(K(w)) <= 3: continue
        u = BEWERTUNG.get((w, a))
        if not u: offen += 1                                # noch nicht bewertet, bleibt vorerst
        elif int(u["Stufe"]) >= STUFE_MIN: pass
        elif int(u["Stufe"]) >= STUFE_DUDEN and (K(w), w[0].isupper()) in DUDEN: GUT[w, a] = z = dict(z, Quellen=z["Quellen"] + ",DU"); BELEGT[w, a] = z
        else:
            if (w, a) in P: weg((w, a), "F8", f"Stufe {u['Stufe']}: {u['Begründung']}")
            else: del DAZU[w, a]
    for (w, a), neu in FALSCH.items():
        if (w, a) not in GUT: continue
        weg((w, a), "F9", "falsche Wortart" + (", richtig: " + neu if neu else ""))
        if neu: DAZU[w, neu] = dict(GUT[w, a], Wortart=neu, Herkunft="berichtigt aus " + a)
    for (w, a), neu in UNBEKANNT.items():
        if (w, a) not in GUT: continue
        if (w, a) in P: weg((w, a), "F10", "Bedeutung unbekannt" if not neu else "Form von " + neu)
        else: del DAZU[w, a]
        if neu: DAZU[neu, a] = dict(GUT[w, a], Grundform=neu, Herkunft="berichtigt aus " + w)
    for x, bleibt in DOPPELT.items():
        if x in P: weg(x, "F12", "gleiche Bedeutung wie %s (%s)" % bleibt)
        else: DAZU.pop(x, None)
    print(offen, "ohne Bewertung,", len(BELEGT) - len(EINZELN), "über den Duden von 1890")
    schreiben(WURZEL / "grundformen/grundformen.csv", SPALTEN + ["Punkte"], [dict(z, Punkte=punkte(*x, quellen(z), baende(z))) for x, z in (P | DAZU | BELEGT).items() if x not in WEG])
    schreiben(WURZEL / "grundformen/grundformen_aussortiert.csv", SPALTEN + ["Regel", "Grund"], [dict(P[x], Regel=r, Grund=g) for x, (r, g) in WEG.items()])
    print(len(P) + len(DAZU) - len(WEG), "bleiben, davon neu als Einzahl", len(DAZU)); print(collections.Counter(r for r, _ in WEG.values()))

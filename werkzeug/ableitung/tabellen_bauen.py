"""Setzt aus den Vorschlägen (bau/) und den Durchsichten die Tabellen in daten/abgeleitet/ zusammen.

Quelle je Wort: T = Trennmuster-Wortliste (MIT), K = Ergänzung aus der Sprachkenntnis von Claude Opus 5.6.
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from quellen import trennmuster
from woerterbuch import grammatik as G
BAU = Path(sys.argv[1] if len(sys.argv) > 1 else "bau"); HIER = Path(__file__).resolve().parent; ABL = HIER / "daten"; ZIEL = HIER.parents[1] / "daten/abgeleitet"
t = set(trennmuster()); klein = {w.lower() for w in t}
def lies(p): return [z.rstrip("\n").split("\t") for z in open(p, encoding="utf-8")]
def zusatz(n, f): return [f(z) for z in lies(BAU / n)] if (BAU / n).exists() else []   # zweiter Durchgang, luecken.py
def woerter(p): return {w for z in open(p, encoding="utf-8") if z[0] != "#" for w in z.split()}
ZUFALL = {"samen"}                                                   # die Quelle hat nur gleich geschriebene andere Wörter (samt, gesamt)
def quelle(formen, w): return "T" if any(f in t for f in formen) and w not in ZUFALL else "K"
def wikidata(n): p = ABL / f"wikidata_{n}.tsv"; return [z + [""] * 3 for z in lies(p)] if p.exists() and "ohne-wikidata" not in sys.argv else []   # Quelle WD:<Lexem>
BELEG = {(w, a): "WD:" + i for w, a, i, *_ in wikidata("belege")}      # statt K: Wikidata ist die bessere Quelle
ARTEN = {"verben.tsv": "Verb", "adjektive.tsv": "Adjektiv", "substantive.tsv": "Substantiv"}
def beste(q, w, art): return BELEG.get((w, art), q) if q[0] in "KS" else q
def schreib(name, kopf, zeilen):
    if name == "adjektive.tsv": zeilen = [(*z[:4], "i", z[5]) if z[0].endswith("y") else z for z in zeilen]   # A6
    zeilen = sorted({(*z[:-1], beste(z[-1], z[0], ARTEN[name])) for z in zeilen})
    with open(ZIEL / name, "w", encoding="utf-8") as f:
        f.write("# " + "\t".join(kopf) + "\n"); f.writelines("\t".join(z) + "\n" for z in zeilen)
    print(name, len(zeilen), "davon ergänzt", sum(z[-1][0] != "T" for z in zeilen))

# ---- einzeln geprüfte kurze und seltene Wörter: Wort; Art; Beugung; Definition
KURZ = [z.split(";", 3) for z in (ABL / "kurze_woerter.txt").read_text(encoding="utf-8").splitlines() if z[0] != "#"]
def kurzverb(w, b):
    m = re.match(r"(p?)(s?)(?:(\w+)([+_]))?$", b); p, s, teil, art = m.groups()
    vor, kv = (teil, "") if art == "+" else ("", teil) if art == "_" else ("", "")
    return [w, vor, kv, w[len(teil or ""):], "o" if s or kv else "", p, "z" if p and vor else "", ""]
ALLG = [z.split(";", 3) for z in (ABL / "grundformen.txt").read_text(encoding="utf-8").splitlines() if z[0] != "#"]
KVERB = [kurzverb(w, b) for w, a, b, _ in KURZ if a == "V"]; KURZW = {w for w, *_ in KURZ}

# ---- Weitere Wörter, einzeln ausgewählt aus der Sprachkenntnis von Claude Opus 5.6, in kurzer Schreibweise (die Regeln stehen im Kopf jeder Datei)
def datei(n): return [z for z in (ABL / n).read_text(encoding="utf-8").splitlines() if z and z[0] != "#"]
STUMM = woerter(ABL / "stummes_e.txt")
def weitere_verben():
    for x in " ".join(datei("verben_weitere.txt")).split():
        w, ende = x.rstrip("-="), x[len(x.rstrip("-=")):]; vor, _, w = w.rpartition("|"); kv, _, k = w.rpartition("_")
        ohne = kv or "=" in ende or k.endswith("ieren") and len(k) > 7; p = "" if "-" in ende else "p"
        yield [vor + kv + k, vor, kv, k, "o" if ohne else "", p, p and vor and "z", "e" if k in STUMM else ""]
def weitere_substantive():
    """Wort, Genitivendungen, Mehrzahl, weibliche Form"""
    for z in datei("substantive_weitere.txt"):
        if z[0] == "[": g, m, f = (z[1:-1] + "|").split("|")[:3]; continue
        for x in z.split():
            w, eigen, pl = x.partition(">"); pl = "" if (pl or m) == "-" else pl or (w if m == "=" else w + m[1:])
            yield w, ",".join(e for e in g.split(",") if e != "s" or w[-1] not in "sßxz"), pl, f
WV = list(weitere_verben())

# ---- Verben
def vz(z): return [z[0], z[1], z[2], z[0][len(z[1]) + len(z[2]):], "" if z[3] else "o", z[4], z[5], z[6]]
UNP = woerter(ABL / "unpersoenliche_verben.txt"); zeilen = []; EIGEN = woerter(ABL / "verben_eigene.txt") | KURZW | {z[0] for z in WV}; zup = set()
for w, vor, kv, k, ge, p, z, e in lies(BAU / "verben.tsv") + [["tun", "", "", "tun", "", "p", "", ""]] + [vz(z) for z in lies(ABL / "verben_von_hand.tsv") if z[0][0] != "#"] + KVERB + WV + zusatz("zusatz_verben.tsv", vz):
    for ohne in ([True, False] if ge == "b" else [ge == "o"]):
        f = {x for x, _ in G.verb(w, vor, kv, ge=not ohne, passiv=bool(p), zu=bool(z), stummes_e=bool(e))}
        zup |= {x for x in f if vor and x.startswith(vor + "zu")}
        if w not in EIGEN and quelle(f, w) != "T": continue   # nur vermutete Lesart ohne Beleg
        zeilen.append((w, vor, kv, "" if ohne and not kv else "ge" if not kv else "", "p" if p else "", "z" if z else "", "e" if e else "", "u" if w in UNP else "", quelle(f, w)))
# Wikidata nennt Formen, aber nicht, ob das Partizip II gebeugt wird: nach dem Verb ohne Vorsilbe, sonst nach Durchsicht
OHNEP = woerter(ABL / "wikidata_ohne_partizip.txt") | {z[0] for z in WV if not z[5]}; art = {}
for z in zeilen: art.setdefault(z[0][len(z[1]) + len(z[2]):], []).append((z[4], z[5] if z[1] else z[4] and "z", bool(z[1])))
hat = {(z[0], z[1], z[2]) for z in zeilen}
for w, vor, kv, ge, i, *_ in wikidata("verben"):
    if (w, vor, kv) in hat: continue
    k = w[len(vor) + len(kv):]; a = art.get(k); r = [x for x in a or [] if x[2]] or a or []
    p = w not in OHNEP and k not in OHNEP and (not a or bool(kv) or any(x[0] for x in a)); z = p and vor and (not a or bool(kv) or sum(bool(x[1]) for x in r) * 2 >= len(r))
    zeilen.append((w, vor, kv, "ge" if ge else "", "p" if p else "", "z" if z else "", "e" if k in STUMM else "", "", "WD:" + i))
# Zweite Lesart: legte unter, untergelegt neben unterlegte, unterlegt (V6); Quelle ist die des Verbs
FEST = {z[0]: z[8] for z in zeilen if z[2]}; LOSE = {z[0]: z[8] for z in zeilen if z[1]}; STARK_GE = lambda k: "" if k.endswith("ieren") or re.match("(be|er|ver|ent|zer|ge|miss)", k) and k not in ("geben", "gehen", "gießen", "gipsen", "greifen", "graben", "beten", "betteln", "erben", "gerben") else "ge"
for z in (ABL / "zwei_betonungen.txt").read_text(encoding="utf-8").splitlines():
    if z[0] == "#": continue
    teil, rest = z.split(":")
    for k in rest.split():
        w = teil + k
        if w in FEST and w not in LOSE: zeilen.append((w, teil, "", STARK_GE(k), "p", "z", "", "", FEST[w]))
        if w in LOSE and w not in FEST: zeilen.append((w, "", teil, "", "p", "", "", "", LOSE[w]))
# V4: Das Partizip II wird gebeugt, wenn nichts dagegen spricht; das zu-Partizip nur bei Verben mit Akkusativobjekt
OHNE = woerter(ABL / "ohne_partizip.txt"); SEIN = woerter(ABL / "sein_verben.txt"); NIE = {"haben", "müssen", "können", "dürfen", "sollen", "wollen", "mögen", "lassen", "sein"}
WEG_TEIL = re.compile("^(davon|dahin|daher|einher|umher|herum|hinterher|vorbei|vorüber|entlang|dabei|dagegen|dahinter|danieder|dazwischen|beisammen|beieinander)$")
ZUP = woerter(ABL / "zu_partizip.txt")
def v4(z): z = v4_(z); return (*z[:4], "p", "z", *z[6:]) if z[1] and z[0] in ZUP else z
def v4_(z):
    k = z[0][len(z[1]) + len(z[2]):]
    if z[7] or k in NIE and not z[4]: return z
    ohne = k in OHNE or z[0] in OHNEP or k in SEIN
    if ohne and k not in SEIN and z[1] in ("herum", "rum", "umher", "mit", "weiter", "nach", "dagegen", "dabei", "los", "zurück", "vor", "zu", "dazu", "drein") and not z[4]: return z
    p = "p" if z[4] or z[1] and z[0] not in OHNEP or z[0] not in OHNE | OHNEP and (z[2] or k not in OHNE) else ""
    return (*z[:4], p, "z" if z[5] or p and z[1] and not ohne and not WEG_TEIL.match(z[1]) else "", *z[6:])
FALSCH = {(t.split(":")[0], w) for t in (ABL / "verben_falsche_lesart.txt").read_text(encoding="utf-8").splitlines() if t[0] != "#" for w in t.split(":")[1].split()}
zeilen = [v4(z) for z in zeilen if ("fest" if z[2] else "lose" if z[1] else "ohne", z[0]) not in FALSCH]
schreib("verben.tsv", ["Infinitiv", "trennbar", "feste Vorsilbe", "Partizip mit ge-", "Partizip II beugbar (p)", "zu-Partizip (z)", "stummes e (e)", "unpersönlich (u)", "Quelle"], zeilen)

# ---- Adjektive
KEIN = woerter(ABL / "keine_steigerung.txt"); WEG = woerter(ABL / "adjektive_streichen.txt")
ELATIV = re.compile(r"^(affen|oberaffen|affentitten|stink|stock|tod|ur(?=alt|geil|gemüt)|nagel|bild(?=hübsch)|wunder(?=schön|hübsch)|hauch|klitze|felsen|quietsch|brand(?=gefähr)|hyper|splitter|pick|sau(?=teuer|dumm|gut)|mords|mause|pudel)(?=[a-zäöü]{3})")
FARBE = re.compile(r".{3,}(blau|blond|braun|gelb|grau|grün|rot|schwarz|weiß|farben|farbig|bunt)$")
z2 = []; EIGENADJ = {z[0] for z in lies(ABL / "adjektive_ergaenzen.tsv")} | KURZW
ER = re.compile(r"(sicher|bieder|bitter|finster|hager|heiser|heiter|locker|lecker|mager|munter|sauber|schütter|tapfer|wacker|schwanger|düster|hehler)$")
GRIECHISCH = re.compile(r"^(indi|tele|auto|bio|endo|exo|foto|photo|homo|hetero|patho|kanzero|hallu[a-z]*|psycho|[a-z]+no|[a-z]+ro|[a-z]+tho|[a-z]+to|[a-z]+mo|andro)gen$")
def tilgung(w, art):
    """A4: Ausfall von e im Stamm, soweit nicht schon belegt"""
    if re.search(r"[ae]uer$", w): return "r"
    if w in ("integer", "medioker"): return "F"
    if art: return art
    if ER.search(w): return "r"
    if w.endswith("en") and len(w) > 4 and w[-3] not in "naeiouäöüy" and not GRIECHISCH.search(w) and len(re.findall("[aeiouäöüy]+", w)) > 1: return "n"
    return ""
STEIG = woerter(ABL / "steigerung.txt")
STUFEN = re.compile(r"(ig|lich|bar|los|haft|voll|ös|sam|reich|abel|ibel|ant|ent|iv|fähig|sicher|treu|wert|fest|phil|phob|ell|müde|leer|dicht)$")
GEFUEGT = re.compile(r"(recht|schaft|staat|amt|kirch|städt|ärzt|zeit|sprach|geschicht|behörd|jähr|täg|wöchent|monat|stünd|minüt|nächt|münd|ört|sämt|väter|mütter)lich$")
ZAHL = re.compile(r"^(ein|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|hundert|tausend|mehr|viel|halb|ganz|gleich|beid|doppel|dritt|zig)[a-zäöü]{3,}ig$|(jährig|tägig|stündig|minütig|sekündig|wöchig|monatig|malig|stellig|silbig|seitig|teilig|spaltig|gleisig|zeilig|sätzig|stöckig|geschossig|stufig|spurig|türig|haltig|farbig|artig|sprachig|stämmig|gradig|zellig|förmig|bändig|sitzig|pünktig|polig|phasig|motorig|mäßig)$")
PARTIZIP = re.compile(r"^(un)?((ab|an|auf|aus|ein|zu|durch|um|vor|nach|über|unter|bei|mit|hoch|zurück|nieder)?ge|be|ver|ent|zer|er|miss|über|unter)[a-zäöüß]{3,}(t|en)$")
def steig(w, s):
    """A2: gesteigert wird nach Beleg, nach der Endung oder nach steigerung.txt"""
    if w in KEIN or ELATIV.match(w) or FARBE.match(w) and w not in ("farbig",) : return ""
    if re.search(r"(frei|förmig|fach|jährig|teilig|gleich|endlich|mal|tot|leer)$", w) and w not in ("frei", "unfrei", "einfach", "langjährig", "nachteilig", "mannigfach", "vorteilhaft", "leer", "jugendlich", "einförmig", "unförmig") and not w in STEIG: return ""
    if s: return s
    if w in STEIG or STUFEN.search(w) and not ZAHL.search(w) and not GEFUEGT.search(w) or PARTIZIP.match(w): return "k"
    return ""
for z in lies(BAU / "adjektive.tsv") + lies(ABL / "adjektive_ergaenzen.tsv") + [[w, b.strip("-"), ""] for w, a, b, _ in KURZ if a == "A"] + zusatz("zusatz_adjektive.tsv", list):
    w, s, art = (z + ["", "", ""])[:3]; art = tilgung(w, art)
    if w in WEG or w in zup: continue
    s = steig(w, s)
    if w.endswith("y"): z2.append((w, s, "", "", "i", quelle([w], w))); continue
    f = {x for x, _ in G.adjektiv(w, "", art)}
    stamm_belegt = w in t
    attributiv = "" if stamm_belegt or not w.endswith("e") else "a"
    if quelle(f, w) != "T" and w not in EIGENADJ: continue
    z2.append((w, s, "" if art == "l" else art, attributiv, "", quelle(f, w)))
hat = {z[0] for z in z2}
for w in " ".join(datei("adjektive_weitere.txt")).split():
    k = "k" if w[-1] == "!" else ""; w = w.rstrip("!")
    if w not in hat: hat.add(w); z2.append((w, k or steig(w, ""), tilgung(w, ""), "", "", quelle([w], w)))
z2 += [(w, steig(w, s), tilgung(w, ""), "", "", "WD:" + i) for w, s, i, *_ in wikidata("adjektive") if w not in hat]
# A8: neben -haltig und -farbig stehen -hältig und -färbig
hat = {z[0] for z in z2}
for w, s, *_ in list(z2):
    v = w[:-6] + {"haltig": "hältig", "farbig": "färbig"}.get(w[-6:], "")
    if v[-6:] in ("hältig", "färbig") and len(w) > 8 and v not in hat: hat.add(v); z2.append((v, s, "", "", "", quelle([v], v)))
# A5: Partizipien, die als Adjektiv gesteigert werden; A7: -weise nach einem Hauptwort wird gebeugt (eine stufenweise Senkung), nach einem Adjektiv nicht (glücklicherweise)
hat = {z[0]: n for n, z in enumerate(z2)}
for w in sorted(woerter(ABL / "partizip_adjektive.txt")):
    if w not in hat: z2.append((w, "k", tilgung(w, ""), "", "", quelle([w], w)))
    elif not z2[hat[w]][1]: z2[hat[w]] = (w, "k", *z2[hat[w]][2:])
NURADV = {"beispielsweise", "beziehungsweise", "mittlerweise", "schätzungsweise", "vergleichsweise", "möglicherweise", "gastweise"}
WEISE = {w for w in woerter(ABL / "unveraenderlich.txt") | {w for w, *_ in wikidata("unveraenderlich")} if w.endswith("weise") and w not in NURADV and (not w.endswith("erweise") or re.search("(eimer|liter|meter|zentner|fuder|körper|zimmer|fässer|länder|regimenter|wörter|kleider|feder)weise$", w))}
z2 += [(w, "", "", "", "", quelle([w], w)) for w in sorted(WEISE - set(hat))]
schreib("adjektive.tsv", ["Grundform", "Steigerung (k, u)", "Tilgung (r, f, F, n, x)", "nur attributiv (a)", "ungebeugt (i)", "Quelle"], z2)

# ---- Substantive
NIES = woerter(ABL / "substantive_streichen.txt")
z3 = []
KSUB = [(w, "", *b.split("|")) for w, a, b, _ in KURZ + ALLG if a == "S"]; KS = {w for w, *_ in KSUB}   # gehen vor
for w, kopf, gen, pl in [z for z in lies(BAU / "substantive.tsv") if z[0] not in KS and z[0] not in NIES] + KSUB:
    wa = gen == "adj"; f = G.substantiv(w, () if wa else gen.split(",") if gen else (), pl.split(",") if pl else (), wie_adjektiv=wa)
    z3.append((w, "" if wa else gen, pl, "", "a" if wa else "", quelle([x for x, _ in f], w)))
vor = {}                                                            # Aquarien ist die Mehrzahl von Aquarium, keine eigene Grundform
def fz(z): return {x for x, _ in G.substantiv(z[0], z[1].split(",") if z[1] else (), z[2].split(",") if z[2] else (), wie_adjektiv=bool(z[4]))}
DEF = {z.split("\t")[0] for z in open(ABL / "definitionen.tsv", encoding="utf-8")} | KS
z3 = sorted(set(z3), key=lambda z: (z[0] not in DEF, z[0]))
for z in z3:
    for x in fz(z): vor[x] = vor.get(x, 0) + 1
behalten = []
for z in reversed(z3):
    f = fz(z)
    if z[0] not in DEF and all(vor[x] > 1 for x in f):
        for x in f: vor[x] -= 1
    else: behalten.append(z)
print("überflüssige Grundformen", len(z3) - len(behalten)); z3 = behalten
nach = {z[0]: n for n, z in enumerate(z3)}
for w, gen, pl, wa, i, *_ in wikidata("substantive"):
    if w not in nach: z3.append((w, gen, pl, "", wa, "WD:" + i)); nach[w] = len(z3) - 1
    elif not z3[nach[w]][2] and pl and not z3[nach[w]][4] and w not in KS:      # Mehrzahl fehlt: von Wikidata, der Rest bleibt
        z = z3[nach[w]]; z3[nach[w]] = (z[0], z[1], pl, *z[3:5], z[5] + ",WD:" + i)
# Weitere Genitive und Mehrzahlen vorhandener Wörter, die Wikidata nennt; schwache Beugung (des Piloten) ersetzt ein falsches -s
for w, gen, pl, i, *_ in wikidata("beugung"):
    if w not in nach or w in KS: continue
    z = z3[nach[w]]; g0, g1, p0, p1 = (set(filter(None, x.split(","))) for x in (z[1], gen, z[2], pl))
    if w == "Endoskop" or g0 in ({"en"}, {"n"}) and p1 <= p0: continue
    if g1 in ({"en"}, {"n"}) and g0 <= {"s", "es"} and p1 == {w + min(g1)}: g0 = set(); p0 -= {w + "e", w + "en"} - p1
    if g1 - g0 or p1 - p0: z3[nach[w]] = (z[0], ",".join(sorted(g0 | g1, key=lambda x: (len(x), x))), ",".join([x for x in z[2].split(",") if x in p0] + sorted(p1 - p0)), *z[3:5], z[5] if "WD:" in z[5] else "T,WD:" + i if z[5] == "T" else "WD:" + i)
z3 = [(w, "es,s", w + "e", *r) if w.endswith("tor") and "en" in g.split(",") and w + "e" in p.split(",") and w not in ("Funktor",) and not w.endswith("ator") else (w, g, p, *r) for w, g, p, *r in z3]   # Burgtor: nur das Tor, nicht der Tor
# U2: weibliche Formen nach der Durchsicht in weibliche_formen.txt
for w in sorted(woerter(ABL / "weibliche_formen.txt")):
    m, _, f = w.partition("="); f = f or (m[:-2] if m.endswith("erer") else m[:-1] if m.endswith("e") else m) + "in"
    if m in nach and f not in nach: z3.append((f, "", f + "nen", "", "", "K")); nach[f] = len(z3) - 1
# Weitere Substantive; Zusammensetzungen beugt das letzte Glied, das für sich in der Tabelle steht
def dazu(w, g, m, wa=""):
    if w in nach and w not in KS:                                    # vorhandenes Wort: fehlende Endungen und Mehrzahlen ergänzen
        z = z3[nach[w]]; z3[nach[w]] = (z[0], *(",".join(dict.fromkeys(filter(None, (a + "," + b).split(",")))) for a, b in ((z[1], g), (z[2], m))), *z[3:])
    if w not in nach: z3.append((w, g, m, "", wa, quelle([w], w))); nach[w] = len(z3) - 1
NUR_MZ = {(w, pl) for w, _, pl, _ in weitere_substantive() if w not in nach and w + ">" + pl in " ".join(datei("substantive_weitere.txt")).split()}
for w, g, m, f in weitere_substantive():
    if m and not g and "ohne-wikidata" in sys.argv and (w, m) in NUR_MZ: continue   # das Wort selbst kommt aus Wikidata
    dazu(w, g, m)
    if f: f = (w[:-2] if w.endswith("erer") else w[:-1] if w.endswith("e") else w) + "in"; dazu(f, "", f + "nen")
gross = {w.lower(): w for w in sorted(nach, key=str.isupper, reverse=True) if len(w) > 2}
for x in " ".join(datei("zusammensetzungen.txt")).split():
    w, eigen, pl = x.partition(">")
    if w in nach: continue
    k = next((gross[w[i:]] for i in range(2, len(w) - 2) if w[i:] in gross), None)
    k = k or next((x for x in ("Öl", "Ei") if w.endswith(x.lower())), None)
    if not k:                                                        # Frage steht nur als Form von fragen in der Tabelle
        if w.endswith("e"): dazu(w, "", w + "n")
        elif w.endswith("en"): dazu(w, "s", w)
        else: print("letztes Glied unbekannt:", w)
        continue
    _, g, m, _, wa, _ = z3[nach[k]]; kopf = w[:-len(k)]
    dazu(w, g, ("" if pl == "-" else pl) if eigen else ",".join(kopf + y.lower() for y in m.split(",") if y), wa)
# Weibliche Wörter haben im Genitiv keine Endung: die Miete, der Miete; -ns nur beim Namen, Willen, Gedanken und wenigen anderen
NS = re.compile("(name|wille|glaube|friede|funke|gedanke|haufe|same|schade|buchstabe|gefalle|drache)$", re.I)
WEIBL = re.compile("(reise|ecke|(?<!ge)lage|reife|sorte|eiche|steige|buche|heide|torte|schmelze|stange|muse|marine|klage|lore|wabe|panne|matrize|hupe|(?<!ge)woge|experte|affe|schurke|zahl|datenbank|(?<!sand)bank|stadt|(?<!höhen)(?<!seiten)(?<!fern)steuer|welt|(?<!weih)nacht|tour|(?<!ge)sicht|mutter|(?<!vor)hand|(?<!p)insel|burg|semmel|formel|fackel|(?<!i)oper|(?<!r)uhr|(?<!gym)form|(?<!har)(?<!s)tung|(?<!sc)heit|keit|(?<!blüten)(?<!bücher)(?<!fahnen)(?<!flinten)(?<!gewehr)(?<!haar)(?<!kleider)(?<!lanzen)(?<!nagel)(?<!niet)(?<!speer)(?<!stiefel)(?<!säulen)(?<!turm)schaft|tät|[kst]ion)$", re.I)
def genitiv(z):
    g = z[1].split(",") if z[1] else []
    if "ns" in g and not NS.search(z[0]): g.remove("ns")
    if WEIBL.search(z[0]) and z[2] and z[0] not in KS and z[0] not in ("Steuer", "Ion", "Stadion", "Spion", "Bastion"): g = [x for x in g if x not in ("s", "es")]
    if z[0].endswith(("experte", "affe", "schurke")) and "n" not in g: g.append("n")
    return (z[0], ",".join(g), *z[2:])
# Landschaftliche und zweite Mehrzahlen, die für alle Wörter mit demselben letzten Glied gelten; -es neben -s, wo die Mehrzahl auf -e endet; der Aargauer, des Aargauers
MEHR = {"wagen": ["wägen"], "boot": ["böte"], "polster": ["pölster"], "klotz": ["klötzer"], "thema": ["themata"], "creme": ["cremen"], "konto": ["konten", "konti"], "beton": ["betone"], "pudding": ["puddinge"], "lager": ["läger"], "kaktus": ["kaktusse"], "mahl": ["mähler"], "atlas": ["atlasse", "atlanten"], "klima": ["klimate", "klimata"], "risiko": ["risiken"], "schnur": ["schnüre", "schnuren"]}
def formen(z):
    w, g, m, *r = z; g = g.split(",") if g else []; m = m.split(",") if m else []
    if w in KS or r[1]: return z
    for e, neu in MEHR.items():
        if w.lower().endswith(e): m += [x for x in ((w[:-len(e)] + n if len(w) > len(e) else n.capitalize()) for n in neu) if x not in m]
    if g == ["s"] and w + "e" in m and not re.search("([aeiouäöüyr]|el|er|en|em|chen|lein|ling|ig|ich|ing|um|on|ian|an|it|al)$", w): g.append("es")
    if w.endswith("er") and not g and m == [w]: g = ["s"]
    return (w, ",".join(g), ",".join(m), *r)
alt = z3; z3 = [genitiv(formen(z)) for z in z3]; print("Genitive berichtigt", sum(a != b for a, b in zip(alt, z3)))
with open(BAU / "genitive.txt", "w", encoding="utf-8") as f: f.writelines(f"{a[0]}\t{a[1]}\t{b[1]}\n" for a, b in zip(alt, z3) if a != b)
schreib("substantive.tsv", ["Nominativ Singular", "Genitivendungen", "Plural", "ohne Dativ-e (f)", "wie Adjektiv (a)", "Quelle"], z3)

# ---- Unveränderliche
from woerterbuch.klassen import alle
u = woerter(ABL / "unveraenderlich.txt") - {w for a, w, _ in alle() if a == "Pronomen"} | {w for w, a, *_ in KURZ if a == "U"}
with open(ZIEL / "unveraenderlich.tsv", "w", encoding="utf-8") as f:
    f.write("# Wort\tQuelle\n"); wu = {w: "WD:" + i for w, i, *_ in wikidata("unveraenderlich") if w not in u}
    f.writelines(f"{w}\t{wu.get(w) or beste(quelle([w], w), w, "Unveränderlich")}\n" for w in sorted(u | set(wu)))
print("unveränderlich", len(u))
with open(ZIEL / "klassen_quellen.tsv", "w", encoding="utf-8") as f:       # Pronomen, Zahlen, Ton- und Buchstabennamen; sonst K
    f.write("# Wort\tWortart\tQuelle\n"); f.writelines(f"{w}\t{a}\t{BELEG[w, a]}\n" for a, w in sorted({(a, w) for a, w, _ in alle()}) if (w, a) in BELEG)

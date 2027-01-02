"""Formenbildung: erzeugt aus einer Grundform und ihren Angaben alle Beugungsformen.

Jede Funktion liefert eine Liste (Form, Bestimmung). Welche Angaben ein Wort braucht, steht in
doku/GRAMMATIK.md. Die Kürzel in den Kommentaren (V1, S2, A3 ...) verweisen auf die Regeln dort.
"""
import re
from functools import lru_cache
from pathlib import Path

DATEN = Path(__file__).resolve().parent.parent / "daten"
VOKALE = "aeiouyäöü"
UMLAUTE = {"a": "ä", "o": "ö", "u": "ü"}


def _zeilen(name):
    for z in (DATEN / name).read_text(encoding="utf-8").splitlines():
        if z.strip() and not z.startswith("#"):
            yield z.rstrip("\n").split("\t")


@lru_cache(None)
def starke_verben():
    return {f[0]: [x.split(",") if x else [] for x in (f + [""] * 5)[1:5]] for f in _zeilen("starke_verben.tsv")}


@lru_cache(None)
def unregelmaessige_verben():
    """Infinitiv -> (Liste (Form, Bestimmung), [Partizip II])"""
    d = {}
    for inf, bestimmung, formen in _zeilen("unregelmaessige_verben.tsv"):
        fin, pp = d.setdefault(inf, ([], []))
        for f in formen.split():
            pp.append(f) if bestimmung == "Partizip II" else fin.append((f, bestimmung))
    return d


def umlaut(s):
    m = list(re.finditer(r"au|[aou]", s, re.I))
    if not m:
        return s
    i = m[-1].start()
    n = UMLAUTE[s[i].lower()]
    return s[:i] + (n.upper() if s[i].isupper() else n) + s[i + 1:]


# ------------------------------------------------------------------ Verben

FESTE_VORSILBE = {"gebären", "gelingen", "genesen", "genießen", "geschehen", "gewinnen", "gedeihen",
                  "befehlen", "befleißen", "beginnen", "empfehlen", "erkiesen", "erlöschen", "erschrecken",
                  "misslingen", "verbleichen", "verderben", "verdrießen", "vergessen", "verlieren",
                  "verlöschen", "verwirren", "bewegen", "bescheißen", "bekleiben", "erschallen",
                  "verschallen"}
EIGENER_STAMM = {"recyclen": "recycel", "cyclen": "cycel", "samplen": "sampel", "verunedlen": "verunedel", "teen": "tee"}


def stamm(inf):
    if inf in EIGENER_STAMM:                                # recyclen, recycelt
        return EIGENER_STAMM[inf]
    if inf.endswith(("eln", "ern")):
        return inf[:-1]
    if inf.endswith("knien"):
        return inf[:-1]
    return inf[:-2] if inf.endswith("en") else inf[:-1]


def _braucht_e(s):
    """V2: Stamm auf d, t oder Konsonant + m/n: redet, atmet, öffnet, aber lernt, spawnt"""
    if s.endswith(("d", "t")):
        return True
    if len(s) > 1 and s[-1] in "mn":
        v = s[-2]
        return not (v in VOKALE or v in "lrw" or v == s[-1] or s.endswith("design") or (v == "h" and len(s) > 2 and s[-3] in VOKALE))
    return False


def _zischlaut(s):
    return s.endswith(("s", "ß", "x", "z"))


def _vokalisch(s):
    """V9: nach Vokal oder Dehnungs-h kann -en zu -n werden: sehn, freun"""
    return not s.endswith(("ie", "kni")) and (s[-1:] in VOKALE or (s[-1:] == "h" and s[-2:-1] in VOKALE))


P = ("ich", "du", "er/sie/es", "wir", "ihr", "sie")


def _praeteritum(st, schwach, zeit):
    """Personalformen zu einem Vergangenheitsstamm (V3, V6)"""
    if schwach:                                             # sagte, redete
        return [(st + x, f"{p} {zeit}") for p, x in zip(P, ("e", "est", "e", "en", "et", "en"))]
    r = [(st, f"ich/er {zeit}")]
    if st.endswith("ie"):                                   # schrie
        return r + [(st + "st", f"du {zeit}"), (st + "n", f"wir/sie {zeit}"), (st + "t", f"ihr {zeit}")]
    r.append((st + "en", f"wir/sie {zeit}"))
    if _vokalisch(st):
        r.append((st + "n", f"wir/sie {zeit}"))
    dt = st.endswith(("d", "t"))
    if dt or _zischlaut(st) or st.endswith("sch") or st in ("flog", "floh", "hub"):   # fandest, lasest, wuschest
        r += [(st + "est", f"du {zeit}"), (st + "et", f"ihr {zeit}")]
    if not _zischlaut(st):
        r.append((st + "st", f"du {zeit}"))
    if not dt:
        r.append((st + "t", f"ihr {zeit}"))
    return r


def _konjunktiv2(k):
    z = "Konjunktiv II"
    b = k[:-1]
    if b.endswith("ie"):
        return [(b, f"ich/er {z}"), (b + "st", f"du {z}"), (b + "n", f"wir/sie {z}"), (b + "t", f"ihr {z}")]
    r = [(k, f"ich/er {z}"), (b + "est", f"du {z}"), (b + "en", f"wir/sie {z}"), (b + "et", f"ihr {z}")]
    if not b.endswith("st"):                                # V7: gäb, kämst, kämt
        r.append((b, f"ich/er {z}"))
        if not _zischlaut(b) and k != "bräuchte":
            r.append((b + "st", f"du {z}"))
    if not b.endswith(("d", "t")):
        r.append((b + "t", f"ihr {z}"))
    if _vokalisch(b):
        r.append((b + "n", f"wir/sie {z}"))
    return r


STARK_T = {"hält": "hältst", "tritt": "trittst", "gilt": "giltst", "schilt": "schiltst", "ficht": "fichtst",
           "flicht": "flichtst", "birst": "birst", "rät": "rätst", "brät": "brätst"}


def stammformen(text):
    """'schafft/schaffte/beschafft' oder 'lischt,löscht/losch/geloschen' -> drei Mengen"""
    return [set(x.split(",")) for x in text.split("/")]


def _er(x, s, e):
    """er-Form des Präsens zum Eintrag in starke_verben.tsv"""
    return s + e + "t" if x in ("", "*") else "lädt" if x == "läd" else x if x in STARK_T else x + "t"


def _waehle(st, nur, s, e, t):
    """V12: Von starken und schwachen Formen bleiben nur die, die zu diesem Verb gehören (schuf, aber beschaffte)"""
    sg, praet, k2, pp = st
    sg = [x for x in sg or [""] if _er(x, s, e) in nur[0]]
    praet = [x for x in praet if (t + "e" if x == "*" else x) in nur[1]]
    k2 = [x for x in k2 if (x == "*") in {y == "*" for y in praet}]
    pp = [x for x in pp if (t if x == "*" else x[2:] if x.startswith("ge") else x) in nur[2]]
    return sg, praet, k2, pp


def _ist_schwach(nur, s):
    e = "e" if _braucht_e(s) else ""
    return nur == [{s + e + "t"}, {s + e + "te"}, {s + e + "t"}]


def _einfaches_verb(inf, ge, stummes_e=False, nur=None):
    """(Personalformen, Befehlsformen, [Partizip II]) eines Verbs ohne trennbaren Teil"""
    u = unregelmaessige_verben().get("tun" if inf == "tuen" else inf)
    if u and not (nur and _ist_schwach(nur, stamm(inf))):
        fin, pp = u
        return list(fin), [], [x if ge else x[2:] for x in pp]
    s, r, imp, pps = stamm(inf), [], [], []
    liq = inf.endswith(("eln", "ern")) or s.endswith("el") and inf in EIGENER_STAMM
    if s.endswith("kni"):
        s += "e"
    if s.endswith("knie"):
        r = [(s, "ich Präsens, Imperativ"), (s + "st", "du Präsens"), (s + "t", "er/ihr Präsens")]
        return r + _praeteritum(s + "t", True, "Präteritum"), [], [("ge" if ge else "") + s + "t"]
    e = "e" if _braucht_e(s) and not liq else ""
    j = s.endswith("j")
    r.append((s + "e", "ich Präsens, er Konjunktiv I, Imperativ"))
    r.append((inf, "wir/sie Präsens"))
    if not (stummes_e or j or (s[-1] in "mn" and e)):       # V7: ich sag, sag!
        r.append((s, "ich Präsens, Imperativ (verkürzt)"))
    if liq:                                                 # V8: wandle, wandre, aber nicht wiehre, kellnre
        if s.endswith("el") or not re.search("([^n]?[^aeiouäöün]n|[aeiouäöü]h)er$", s):
            r.append((s[:-2] + s[-1] + "e", "ich Präsens, er Konjunktiv I, Imperativ (verkürzt)"))
        r += [(s + "st", "du Präsens"), (s + "t", "er/ihr Präsens")]
    else:
        auch_er = e and "" in ((starke_verben().get(inf) or [[""]])[0] or [""])           # er redet, aber er hält
        r += [(s + "est", "du Präsens, Konjunktiv I"), (s + "et", ("er/" if auch_er else "") + "ihr Präsens, Konjunktiv I")]
        if not e and not j:
            r.append((s + "t", "er/ihr Präsens"))
            if not _zischlaut(s):
                r.append((s + "st", "du Präsens"))
    t = s + ("e" if e or j else "") + "t"
    schwach = _praeteritum(t, True, "Präteritum")
    pp_schwach = ("ge" if ge else "") + t
    st = starke_verben().get(inf)
    if not st:
        return r + schwach, imp, [pp_schwach]
    if nur:
        if _ist_schwach(nur, s):
            return r + schwach, imp, [pp_schwach]
        st = _waehle(st, nur, s, e, t)
    sg, praet, k2, pp = st
    for x in sg:
        if x in ("", "*"):
            continue
        if x in STARK_T:
            r += [(STARK_T[x], "du Präsens"), (x + ("" if x in STARK_T else "t"), "er Präsens")]
        elif x == "läd":
            r += [("lädst", "du Präsens"), ("lädt", "er Präsens")]
        elif _zischlaut(x):
            r.append((x + "t", "du/er Präsens"))
            if x == "läss":
                r.append(("lässest", "du Präsens"))
        else:
            r += [(x + "st", "du Präsens"), (x + "t", "er Präsens")]
        if "i" in x:                                        # V5: gib!, nimm!, sieh!
            imp.append((x, "Imperativ"))
            if x == "sieh":
                imp.append(("siehe", "Imperativ"))
    if sg and "" not in sg and "*" not in sg and not e and not _zischlaut(s):
        r = [y for y in r if y != (s + "st", "du Präsens")]
    for x in praet:
        r += schwach if x == "*" else _praeteritum(x, False, "Präteritum")
    for x in k2:
        r += [] if x == "*" else _konjunktiv2(x)
    for x in pp:
        if x == "*":
            pps.append(pp_schwach)
        elif not ge and inf not in FESTE_VORSILBE:
            pps.append("gessen" if inf == "essen" else x[2:])
        else:
            pps.append(x)
    return r, imp, pps


def verb(infinitiv, trennbar="", vorsilbe="", ge=True, passiv=False, zu=False, stummes_e=False, unpersoenlich=False, getrennt=False, nur=""):
    """Alle Formen eines Verbs.

    trennbar  abtrennbarer Teil (ab in abgeben), vorsilbe  feste Vorsilbe (ver in vergeben)
    ge        Partizip II mit ge-           passiv  Partizip II ist beugbar (V4)
    zu        zu-Partizip möglich (V4)      stummes_e  englisches Verb auf stummes -e (V7)
    getrennt  auch die Formen ohne den abgetrennten Teil: bakt von ausbaken (V6)
    unpersoenlich  nur dritte Person Einzahl, Partizipien und Infinitiv (V10): schneien
    nur       Stammformen ohne Vorsilbe und ge-, wenn das Grundverb mehrere hat (V12): schafft/schaffte/schafft
    """
    kern = infinitiv[len(trennbar) + len(vorsilbe):]
    fin, imp, pps = _einfaches_verb(kern, ge and not vorsilbe, stummes_e, stammformen(nur) if nur else None)
    allein = [(vorsilbe + f, f"getrennt ({trennbar}): {b}") for f, b in fin + imp] if trennbar and getrennt else []
    if not trennbar:
        fin = fin + imp
    if unpersoenlich:
        fin = [(f, b) for f, b in fin if re.search(r"(^|[ /])er\b", b)]
    v = trennbar + vorsilbe
    r = [(infinitiv, "Infinitiv")]
    kurz = None
    if infinitiv.endswith("en") and _vokalisch(infinitiv[:-2]) and kern not in unregelmaessige_verben():
        kurz = kern[:-2] + "n"
        r.append((v + kurz, "Infinitiv (verkürzt)"))
    r += [(v + f, b) for f, b in fin]
    p1 = v + {"sein": "seiend", "tun": "tuend", "tuen": "tuend"}.get(kern, kern + "d")
    r += adjektiv(p1, bestimmung="Partizip I")
    for p in pps:
        r += partizip2(v + p) if passiv else [(v + p, "Partizip II")]
        if len(p) > 4 and p.endswith("en") and _vokalisch(p[:-2]) and not p.endswith("ien"):
            r.append((v + p[:-2] + "n", "Partizip II (verkürzt)"))
    if not unpersoenlich:
        r += allein                       # V6: er bakt das Fahrwasser ab
    if trennbar:
        z = trennbar + "zu" + vorsilbe
        r.append((z + kern, "Infinitiv mit zu"))
        if kurz:
            r.append((z + kurz, "Infinitiv mit zu (verkürzt)"))
        if zu:
            r += [x for x in adjektiv(z + p1[len(v):], bestimmung="zu-Partizip") if x[0] != z + p1[len(v):]]
    g = infinitiv[0].upper() + infinitiv[1:]
    r += [(g, "substantivierter Infinitiv"), (g + "s", "substantivierter Infinitiv, Genitiv")]
    return r


def partizip2(p):
    r = adjektiv(p, bestimmung="Partizip II")
    if p.endswith("en") and len(p) > 5 and p[-3] not in VOKALE + "n" and not p.endswith("tanen"):
        r += adjektiv(p, bestimmung="Partizip II", tilgung="n")   # A4: gefrorne
    return r


# ------------------------------------------------------------------ Adjektive

ENDUNGEN = (("e", "stark/schwach -e"), ("em", "Dativ Singular m/n stark"), ("en", "schwach, Plural -en"),
            ("er", "Nominativ m stark, Dativ f"), ("es", "Nominativ/Akkusativ n stark"))


def _gebeugt(s, b):
    return [(s + e, f"{b}, {t}") for e, t in ENDUNGEN]


def _silben(s):
    return len(re.findall(r"[aeiouyäöü]+", s.lower()))


def superlativstamm(g):
    """A3: -st oder -est"""
    if g.endswith("näh"):                                   # praxisnächste
        return [g[:-1] + "chst"]
    if g.endswith("größ"):
        return [g + "t"]
    if g.endswith(("isch", "end")) and _silben(g) > 1:
        return [g + "st"]
    if re.match(r"(ge|be|ver|er|ent|zer|un|aus|ab|an|auf|ein)", g) and re.search(r"(tet|det|elt|ert|igt|icht)$", g) \
            and _silben(g) > 2:
        return [g + "st"]
    if g.endswith("y"):                                     # A6: sexyste
        return [g + "st"]
    if g.endswith("sch"):
        return [g + "est", g + "st"]
    if g.endswith(("d", "t", "s", "ß", "x", "z")):
        return [g + "est"]
    if g[-1] in VOKALE or (g.endswith("h") and g[-2] in VOKALE):
        return [g + "st", g + "est"]
    return [g + "st"]


UNREGELMAESSIG = {"gut": ("gut", "besser", "best"), "hoch": ("hoh", "höher", "höchst"), "nah": ("nah", "näher", "nächst"),
                  "viel": ("viel", "", "meist"), "groß": ("groß", "größer", "größt")}


def adjektiv(wort, steigerung="", tilgung="", nur_attributiv=False, unveraenderlich=False, bestimmung="Positiv"):
    """Alle Formen eines Adjektivs.

    steigerung  '' keine, 'k' regelmäßig, 'u' mit Umlaut, 'ku' beides (A2)
    tilgung     'l' dunkel/dunkle (Pflicht, wird bei -el selbst erkannt), 'x' keine,
                'r' finster/finstre/finstern, 'f' makaber/makabre, 'F' integer/integre (Pflicht), 'n' trocken/trockne
    """
    r = [] if nur_attributiv else [(wort, f"{bestimmung}, ungebeugt")]
    if unveraenderlich:
        return r
    if wort in UNREGELMAESSIG:
        b, k, sup = UNREGELMAESSIG[wort]
        return (r + _gebeugt(b, bestimmung) + ([(k, "Komparativ, ungebeugt")] + _gebeugt(k, "Komparativ") if k else [])
                + _gebeugt(sup, "Superlativ"))
    b = wort[:-1] if wort.endswith("e") else wort[:-2] + "h" if wort.endswith("hoch") else wort   # kniehoch, kniehohe
    kurz = b[:-2] + b[-1:]
    if tilgung == "F" or (len(b) > 3 and b.endswith("el") and tilgung != "x" and b[-3:-2] not in VOKALE):
        staemme = [kurz]
    elif tilgung and tilgung in "rfn":
        staemme = [b, kurz]
    else:
        staemme = [b]
    for s in staemme:
        r += _gebeugt(s, bestimmung)
    if tilgung == "r" and not re.search(r"[ae]uer$", b):
        r += [(b + "m", f"{bestimmung}, Dativ (verkürzt)"), (b + "n", f"{bestimmung}, schwach (verkürzt)")]
    for flag, g in (("k", b), ("u", umlaut(b))):
        if flag not in steigerung:
            continue
        for s in staemme:
            k = (g if s == b else g[:-2] + g[-1:]) + "er"
            r += [(k, "Komparativ, ungebeugt")] + _gebeugt(k, "Komparativ")
        for s in superlativstamm(g):
            r += _gebeugt(s, "Superlativ")
    return r


# ------------------------------------------------------------------ Substantive

GENITIV = {"s": "s", "es": "es", "ses": "ses", "en": "en", "n": "n", "ens": "ens", "ns": "ns"}


def _plural(p):
    dativ = re.search(r"(e|el|er|erl)$", p) and not p.endswith("ae")                 # S4
    return [(p, "Nominativ Plural")] + ([(p + "n", "Dativ Plural")] if dativ else [])


def substantiv(wort, genitiv=(), plural=(), dativ_e=True, wie_adjektiv=False):
    """Alle Formen eines Substantivs.

    genitiv  Endungen, z. B. ('s', 'es'); leer bei Feminina
    plural   ausgeschriebene Mehrzahlformen, z. B. ('Häuser',); leer, wenn es keine gibt
    """
    if wie_adjektiv:                                        # S7: Abgeordnete, Helles
        st = re.sub("(e|er|es)$", "", wort)
        return [x for x in _gebeugt(st, "wie Adjektiv") if wort.endswith("es") or x[0] != st + "es"]
    if "pl" in genitiv:                                     # S10: nur Mehrzahl: Ferien, Leute
        return _plural(wort)
    r = [(wort, "Nominativ Singular")] + [(wort + g, "Genitiv Singular") for g in genitiv]
    if "ens" in genitiv or "ns" in genitiv:                 # Herzens, Namens: Dativ Herzen, Namen
        r.append((wort + ("en" if "ens" in genitiv else "n"), "Dativ Singular"))
    if dativ_e and "es" in genitiv and wort[-1] not in VOKALE and not (wort[-1] == "h" and wort[-2] in VOKALE):
        r.append((wort + "e", "Dativ Singular (gehoben)"))  # S3
    for p in plural:
        r += _plural(p)
    return r


def spielform(wort):
    """Schreibweise auf dem Brett: Großbuchstaben, ß als SS, Akzente entfallen (R2)"""
    w = wort.replace("ß", "ss").replace("œ", "oe").replace("æ", "ae").replace("Œ", "OE").replace("Æ", "AE").upper()
    return w.translate(str.maketrans("ÀÁÂÃÅÇÈÉÊËĒÌÍÎÏĪÑÒÓÔÕŌÙÚÛŪÝŸŠŽČĆŁŞĞ", "AAAAACEEEEEIIIIINOOOOOUUUUYYSZCCLSG"))

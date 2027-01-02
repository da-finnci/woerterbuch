"""Erzeugt aus einer Grundform und ihrer Beugungsangabe alle Formen.

Die Regelnummern verweisen auf doku/REGELN.md.
"""
import os, re
HIER = os.path.dirname(os.path.abspath(__file__))
VOK = "aeiouyäöü"
ADJ_END = ("e", "em", "en", "er", "es")

def _lade_stark():
    d = {}
    for z in open(os.path.join(HIER, "daten", "starke_verben.tsv"), encoding="utf-8"):
        if z.startswith("#") or not z.strip(): continue
        f = (z.rstrip("\n").split("\t") + [""] * 5)[:5]
        d[f[0]] = f[1:]
    return d
STARK = _lade_stark()

def dental(s):            # Stamm verlangt ein eingeschobenes e: redet, atmet, öffnet
    if s.endswith(("d", "t")): return True
    if s[-1:] in "mn" and len(s) > 1:
        v = s[-2]
        if v in VOK or v in "lrmn": return False
        if v == "h" and len(s) > 2 and s[-3] in VOK: return False
        return True
    return False
def zisch(s): return s.endswith(("s", "ß", "x", "z"))
def vokalisch(s):         # freuen, sehen: Endung -en kann zu -n werden
    if s.endswith(("ie", "kni")): return False
    return s[-1:] in VOK or (s[-1:] == "h" and s[-2:-1] in VOK)

# ---------------------------------------------------------------- Verben
UNREG = {
 "sein": "sein seins seiend bin bist ist sind seid sei seist seiest seien seiet war warst wart waren wäre wär wärst wärest wären wärt wäret gewesen",
 "haben": "haben habens habend habe hab hast hat habt habest habet hatte hatt hattest hatten hattet hätte hätt hättest hätten hättet gehabt",
 "werden": "werden werdens werdend werde werd wirst wird werdet werdest wurde wurd wurdest wurden wurdet ward wardst würde würd würdest würden würdet geworden worden",
 "können": "können könnens könnend kann kannst könnt könne könnest könnet konnte konnt konntest konnten konntet könnte könntest könnten könntet gekonnt",
 "müssen": "müssen müssens müssend muss musst müsst müsse müssest müsset musste musstest mussten musstet müsste müsstest müssten müsstet gemusst",
 "dürfen": "dürfen dürfens dürfend darf darfst dürft dürfe dürfest dürfet durfte durft durftest durften durftet dürfte dürftest dürften dürftet gedurft",
 "mögen": "mögen mögens mögend mag magst mögt möge mögest möget mochte mocht mochtest mochten mochtet möchte möcht möchtest möchten möchtet gemocht",
 "wollen": "wollen wollens wollend will willst wollt wolle wollest wollet wollte wolltest wollten wolltet gewollt",
 "sollen": "sollen sollens sollend soll sollst sollt solle sollest sollet sollte solltest sollten solltet gesollt",
 "wissen": "wissen wissens wissend weiß weißt wisst wisse wissest wisset wusste wusst wusstest wussten wusstet wüsste wüsst wüsstest wüssten wüsstet gewusst",
 "tun": "tun tuns tuend tue tu tust tut tuest tuet tat tatst tatest taten tatet täte tät tätst tätest täten tätet getan",
 "bringen": "bringen bringens bringend bringe bring bringst bringt bringest bringet brachte bracht brachtest brachten brachtet brächte brächt brächtest brächten brächtet gebracht",
 "denken": "denken denkens denkend denke denk denkst denkt denkest denket dachte dacht dachtest dachten dachtet dächte dächt dächtest dächten dächtet gedacht",
 "dünken": "dünken dünkens dünkend dünke dünk dünkst dünkt dünkest dünket dünkte dünktest dünkten dünktet deucht deuchte gedünkt",
}
for inf, pr, k, pp in (("brennen","brann","brenn","gebrannt"),("kennen","kann","kenn","gekannt"),
                       ("nennen","nann","nenn","genannt"),("rennen","rann","renn","gerannt")):
    s = inf[:-2]
    UNREG[inf] = " ".join([inf, inf+"s", inf+"d", s+"e", s, s+"st", s+"t", s+"est", s+"et"] +
                          [pr+x for x in ("te","t","test","ten","tet")] + [k+x for x in ("te","test","ten","tet")] + [pp])
for inf in ("senden", "wenden"):
    s = inf[:-2]; a = s.replace("en", "an", 1)
    UNREG[inf] = " ".join([inf, inf+"s", inf+"d", s+"e", s, s+"est", s+"et"] + [a+x for x in ("te","test","ten","tet")] +
                          [s+x for x in ("ete","etest","eten","etet")] + ["ge"+a+"t", "ge"+s+"et"])
PP_UNREG = {"sein":["gewesen"],"werden":["geworden"],"tun":["getan"],"brennen":["gebrannt"],"kennen":["gekannt"],"nennen":["genannt"],
            "rennen":["gerannt"],"senden":["gesandt","gesendet"],"wenden":["gewandt","gewendet"],"bringen":["gebracht"],"denken":["gedacht"],
            "wissen":["gewusst"],"haben":["gehabt"],"dünken":["gedünkt"],"können":["gekonnt"],"müssen":["gemusst"],"dürfen":["gedurft"],
            "mögen":["gemocht"],"wollen":["gewollt"],"sollen":["gesollt"]}

GE_FEST = {"gebären","gelingen","genesen","genießen","geschehen","gewinnen","gedeihen"}
OHNE_GE = {i for i in STARK if re.match(r"(be|emp|er|ver|miss)", i) and i not in ("bergen","bersten","beißen","bleiben","messen")} | GE_FEST

def stamm(inf):
    if inf.endswith(("eln", "ern")): return inf[:-1]
    if inf.endswith("ien") and len(inf) <= 6 and inf[-4:-3] not in "aeou": return inf[:-1]   # knien
    if inf.endswith("en"): return inf[:-2]
    return inf[:-1]

def verb_einfach(inf, ge=True, elision_r=True, stumm_e=False, imp=None):
    """(finite Formen, Partizipien II) eines einfachen Verbs ohne Präfix."""
    if inf in UNREG:
        f = set(UNREG[inf].split()); pp = PP_UNREG[inf]
        f -= set(pp)
        if not ge: pp = [x[2:] for x in pp]
        f -= {inf, inf+"s", inf+"d"}
        if inf == "sein": f.discard("seiend")
        return f, list(pp)
    s = stamm(inf); f = set()
    if imp is None: imp = set()
    knie = s.endswith("ie") and not inf.endswith(("eln", "ern"))
    liq = inf.endswith(("eln", "ern"))
    e = "e" if dental(s) and not liq else ""
    if knie:                                                     # knien: knie, kniest, kniet
        f |= {s, s+"st", s+"t", s+"te", s+"test", s+"ten", s+"tet"}
        return f, ["ge"+s+"t" if ge else s+"t"]
    f |= {s+"e", inf}
    j = s.endswith("j")
    if not stumm_e and not j and not (s[-1] in "mn" and e): f.add(s)   # V7 e-Tilgung
    if liq:
        k = s[:-2] + s[-1]                                       # V8 wandle, wandre
        vor = s[-3:-2]
        if s.endswith("el") or (elision_r and vor and vor not in "hnl" ): f.add(k+"e")
        f |= {s+"st", s+"t"}
    else:
        f |= {s+"est", s+"et"}
        if not e and not j:
            f.add(s+"t")
            if not zisch(s): f.add(s+"st")
    st = STARK.get(inf)
    schwach = {s+e+x for x in ("te", "test", "ten", "tet")}
    if j: schwach = {s+"e"+x for x in ("te", "test", "ten", "tet")}
    pps = []
    def schwach_pp(): 
        p = s + ("e" if (e or j) else "") + "t"; pps.append("ge"+p if ge else p)
    if not st:
        f |= schwach; schwach_pp(); return f, pps
    sg, pr, k2, pp = [x.split(",") if x else [] for x in st]
    for x in sg:
        if x in ("", "*"): continue
        # 2./3. Person Singular
        if x.endswith("t") and x not in ("rät","brät"):          # ficht, flicht, gilt, tritt, birst, hält
            zwei = {"hält":"hältst","tritt":"trittst","gilt":"giltst","schilt":"schiltst","ficht":"fichtst","flicht":"flichtst","birst":"birst"}[x]
            f |= {x, zwei}
        elif x in ("rät","brät"): f |= {x, x+"st"}
        elif x == "läd": f |= {"lädst", "lädt"}
        elif zisch(x): f |= {x+"t"}
        else: f |= {x+"st", x+"t"}
        if any(v in x for v in ("i",)) and x != inf[:-2]:        # Imperativ: gib, nimm, sieh
            imp.add(x)
            if x == "sieh": imp.add("siehe")
    if sg and "*" not in sg and "" not in sg and not dental(s):  # nur starke Form in 2./3. Sg.; ihr-Form bleibt
        if not zisch(s): f.discard(s+"st")
    for p in pr:
        if p == "*": f |= schwach; continue
        f.add(p)
        if p.endswith("ie"): f |= {p+"st", p+"n", p+"t"}; continue
        f.add(p+"en")
        if dental(p): f |= {p+"est", p+"et"} | ({p+"st"} if p.endswith("d") or p.endswith("t") else set())
        elif zisch(p): f |= {p+"est", p+"t", p+"et"}
        else: f |= {p+"st", p+"t"} | ({p+"est", p+"et"} if p.endswith("sch") else set())
        if vokalisch(p): f.add(p+"n")
    for k in k2:
        if k == "*": continue
        b = k[:-1]
        if b.endswith("ie"): f |= {k, b+"st", b+"t", b+"n"}; continue
        f |= {k, b+"est", b+"en", b+"et"}
        if not (b.endswith("st") ): f.add(b)
        if not zisch(b) and not b.endswith("st"): f.add(b+"st")
        if not b.endswith(("d", "t")): f.add(b+"t")
        if vokalisch(b): f.add(b+"n")
    for p in pp:
        if p == "*": schwach_pp(); continue
        if not ge and inf not in OHNE_GE:
            p = p[2:] if inf != "essen" else "gessen"
        pps.append(p)
    return f, pps

UNTRENNBAR = ("be","ent","emp","er","ver","zer","ge","miss","durch","über","um","unter","wider","hinter","voll","wieder")

def adj_beugung(s): return {s+x for x in ADJ_END}

def verb(vor, kern_vor, kern, pp2=False, zu2=False, ge=True, **kw):
    """vor: trennbarer Teil (ab, zurück ...), kern_vor: untrennbares Präfix, kern: einfaches Verb.
    pp2: Partizip II beugbar (V4); zu2: abzugebende Form möglich (V5)."""
    imp = set()
    fin, pps = verb_einfach(kern, ge=ge and not kern_vor, imp=imp, **kw)
    if not vor: fin |= imp                                       # V6: "gib ab", nicht "abgib"
    if kern_vor:
        fin = {kern_vor+x for x in fin}
        pps = [kern_vor+p for p in pps]
    inf = kern_vor + kern
    s = stamm(inf); out = set()
    infs = {inf}
    if inf.endswith("en") and vokalisch(inf[:-2]) and kern not in UNREG: infs.add(inf[:-2]+"n")          # V9 sehn
    out |= {vor+x for x in fin} | {vor+x for x in infs} | {vor+inf+"s"}
    p1 = vor + ("seiend" if kern == "sein" else "tuend" if kern == "tun" else inf+"d")
    out |= {p1} | adj_beugung(p1)
    erg = []
    for p in pps:
        erg.append(vor+p); out.add(vor+p)
        if pp2: out |= partizip2(vor+p)
        if p.endswith("en") and len(p)>4 and vokalisch(p[:-2]): out.add(vor+p[:-2]+"n")
    if vor:
        out |= {vor+"zu"+x for x in infs}
        if zu2 and kern != "sein": out |= adj_beugung(vor+"zu"+(inf+"d" if kern != "tun" else inf[:-3]+"tuend"))
    return out, erg

def partizip2(p):
    out = adj_beugung(p)
    if p.endswith("en") and len(p) > 5 and p[-3] not in "n" and p[-3] not in VOK and not p.endswith(("tanen",)):
        out |= adj_beugung(p[:-2]+"n")                                        # A4 gefrorne
    return out

# ---------------------------------------------------------------- Adjektive
UML = {"a":"ä","o":"ö","u":"ü"}
def umlaut(s):
    m = list(re.finditer(r"au|[aou]", s, re.I))
    if not m: return s
    i = m[-1].start(); c = s[i]
    n = UML[c.lower()]
    return s[:i] + (n.upper() if c.isupper() else n) + s[i+1:]

def adj(w, steig="", art=""):
    """steig: '' keine, 'k' regelmäßig, 'u' mit Umlaut, 'ku' beides. art: 'e' unveränderlich,
    'r' -er mit Tilgung (deutsch), 'f' -er mit Tilgung (lateinisch), 'n' -en mit Tilgung, 'x' ohne Tilgung,
    'a' nur attributiv (keine Grundform)."""
    out = set() if "a" in art else {w}
    if "e" in art: return out
    b = w[:-1] if w.endswith("e") else w
    staemme = [b]
    if b.endswith("el") and "x" not in art and b[-3:-2] not in VOK: staemme = [b[:-2]+"l"]
    elif "r" in art or "f" in art: staemme = [b, b[:-2]+"r"]
    elif "F" in art: staemme = [b[:-2]+"r"]
    elif "n" in art: staemme = [b, b[:-2]+"n"]
    for s in staemme: out |= adj_beugung(s)
    if "r" in art and not re.search(r"[ae]uer$", b): out |= {b+"m", b+"n"}
    if b == "hoh": out.discard("hoh")
    grund = [b] if "k" in steig else []
    if "u" in steig: grund.append(umlaut(b))
    for g in grund:
        ks = [g]
        if staemme != [b]: ks = [g[:-2]+s[-1] if s != b else g for s in staemme]
        for k in ks: out |= {k+"er"} | adj_beugung(k+"er")
        for sup in superlativ(g): out |= adj_beugung(sup)
    return out

def silben(s): return len(re.findall(r"[aeiouyäöü]+", s.lower()))
def superlativ(g):
    if g.endswith(("isch", "end", "ernd", "elnd")) and silben(g) > 1: return [g+"st"]
    if re.search(r"(et|[^aeiou]t)$", g) and re.match(r"(ge|be|ver|er|ent|zer|un|aus|ab|an|auf|ein)", g) and re.search(r"(tet|det|elt|ert|igt|icht)$", g) and silben(g) > 2:
        return [g+"st"]
    if g.endswith(("d","t","s","ß","x","z","sch")): return [g+"est"] + ([g+"st"] if g.endswith("sch") else [])
    if g[-1] in "aouäöüie" and g[-2:] != "ig" or g.endswith("h") and g[-2] in VOK: return [g+"st", g+"est"]
    return [g+"st"]

# ---------------------------------------------------------------- Substantive
def subst(w, gen, plur, fremd=False):
    """gen: Menge aus '', 's', 'es', 'ses', 'en', 'n', 'ens', 'ns'; plur: Liste ausgeschriebener Pluralformen."""
    out = {w} | {w+g for g in gen if g}
    if "es" in gen and not fremd and w[-1] not in VOK and not (w[-1] == "h" and w[-2] in VOK): out.add(w+"e")   # S3
    for p in plur:
        out.add(p); 
        if re.search(r"(e|el|er|erl)$", p): out.add(p+"n")                                                      # S4
    return out

def subst_adj(w):
    """Abgeordnete, Deutsche: gebeugt wie ein Adjektiv."""
    return adj_beugung(w[:-1])

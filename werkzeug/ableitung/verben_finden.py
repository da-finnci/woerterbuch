"""Schlägt aus der Quelle Verben samt Beugungsmerkmalen vor -> bau/verben.tsv (Regeln V1-V5)"""
import re, sys, os
DATEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten", "")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from formen import *; from quellen import *
T = trennmuster(); U = set(T)
low = {w for w in U if w[0].islower()}
ZWEI = ("durch","über","um","unter","wieder","hinter","voll","miss","wider")
FEST = ("be","ent","emp","er","ver","zer","ge")
PART = {p for z in open(DATEN+"partikeln.txt", encoding="utf-8") if z[0] != "#" for p in z.split()} - {"be","ge"}
for z in (DATEN+"verben_streichen.txt", DATEN+"verben_ergaenzen.txt"):
    if not os.path.exists(z): open(z, "w").close()
WEG = set(open(DATEN+"verben_streichen.txt", encoding="utf-8").read().split())
DAZU = set(open(DATEN+"verben_ergaenzen.txt", encoding="utf-8").read().split())
# Verben, deren Grundform nur großgeschrieben belegt ist (Kernen: kernte, kernten)
def praet(w): t = stamm(w); return t+("ete" if dental(t) else "te")
NUR_GROSS = {w[0].lower()+w[1:] for w in U if w[0].isupper() and re.search("(en|eln|ern)$", w)}
def klar(w): t = praet(w); return len(w) > 4 and {t, t+"n", t+"st"} <= low and stamm(w)+"tete" not in low and not w.endswith(("eren","tuen","täen","daen"))
low |= {w for w in NUR_GROSS if klar(w)}
KLARSCHWACH = {w for w in low if re.search("(en|eln|ern)$", w) and klar(w)}
def belege(w):
    if w in STARK or w in UNREG: return 99
    s = stamm(w); return sum((s+x) in low for x in ("e","t","et","st","te","ete","test","end","ten"))+((w+"d") in low)
kand = {w for w in low if (w.endswith(("en","eln","ern")) or re.search("(^|[a-z])tun$", w)) and not w.endswith(("tuen","brächen","seien")) and belege(w) >= 5}
kand = (kand | DAZU | KLARSCHWACH | {k for k in list(STARK)+list(UNREG) if k in low}) - WEG
kand = {w for w in kand if not (w.endswith('eren') and w[:-3]+'rn' in kand)}
# Zusammensetzungen aus trennbarem Teil und bekanntem Verb brauchen nur einen Beleg
kern0 = {w for w in kand if belege(w) >= 6}
for w in {w for w in low if w.endswith(("en","eln","ern")) and w not in kand and w not in WEG}:
    for i in range(2, len(w)-3):
        if w[:i] in PART and w[i:] in kern0 and not (w[i:].startswith("ge") and w[i:] not in ("gewinnen","gewöhnen","gestalten")): kand.add(w); break
for w in {w for w in low if w.endswith(("en","eln","ern")) and w not in kand and w not in WEG}:
    for p in FEST + ZWEI:
        r = w[len(p):]
        if w.startswith(p) and r in kern0 and len(r) > 3:
            f, _ = verb_einfach(r, ge=False)
            if sum((p+x) in low for x in f) >= 0.35*len(f): kand.add(w); break
for p in [x for x in PART if len(x) > 1]:                          # behalten -> beibehalten, abbehalten
    for w in [w for w in kand if w.startswith(FEST)]:
        if p+w in low and p+w not in WEG: kand.add(p+w)
for w in low:                                                       # seltene Verben mit wenigen, aber eindeutigen Belegen
    if w not in kand and w not in WEG and w.endswith(("en","eln","ern")) and not w.endswith("eren"):
        t = stamm(w); n = sum((t+x) in low for x in ("", "e", "t", "st", "te", "end", "et"))
        if w.endswith("ieren") and n >= 2 or n >= 4 and not (t+"em") in low and not (t+"es") in low: kand.add(w)
# Mehrzahlformen starker Verben (wichen, schufen) sind keine Grundformen, außer das Partizip "gewicht" ist belegt
prat = {}
for k in list(STARK)+list(UNREG):
    f, _ = verb_einfach(k)
    for x in f:
        if x.endswith("en") and x != k: prat[x] = k
kand = {w for w in kand if not any(w.endswith(x) and (w[:-len(x)] == "" or (w[:-len(x)]+prat[x]) in low) and w[:-len(x)]+"ge"+stamm(x)+("et" if dental(stamm(x)) else "t") not in low for x in {w[i:] for i in range(len(w))} & prat.keys() if w not in KLARSCHWACH and w not in STARK and w not in DAZU and (w == x or w[:-len(x)] in PART or w[:-len(x)] in FEST+ZWEI) and x not in STARK and x not in UNREG and "ge"+stamm(x)+("et" if dental(stamm(x)) else "t") not in low)}

kand = {w for w in kand if not any(w[i:i+2] == 'zu' and w[:i] in PART and w[:i]+w[i+2:] in kand for i in range(2, len(w)-4))}
def liste(n): return [x for z in open(DATEN+""+n, encoding="utf-8") if z[0] != "#" for x in z.split()]
OG = {x.rstrip("*"): x.endswith("*") for x in liste("ohne_ge.txt")}
SEIN = set(liste("sein_verben.txt"))
STUMM = set(liste("stummes_e.txt"))
def ge_kern(k):
    """bildet k das Partizip mit ge-? (V3)"""
    if k in OHNE_GE: return False
    if k.endswith("ieren") and k not in ("schmieren","frieren","gieren","stieren","zieren","vieren","schieren","fieren"): return False
    if k in OG: return False
    _, pps = verb_einfach(k, ge=True)
    if any(p in low for p in pps): return True
    if k.startswith(FEST+("miss","über","unter","wider","hinter")): return False
    if k.startswith(("um","durch","voll","wieder","ob")):
        _, q = verb_einfach(k, ge=False)
        return not any(p+"e" in low or p in low for p in q)
    return True
SCHWACHE_ABL = {"antworten","arbeiten","anlassen","auftragen","antragen"}
def zerlege(w):
    opt = []
    trenn = [i for i in range(2, len(w)-2) if w[:i] in PART and w[i:] in kand and w[:i] not in ZWEI]
    if trenn and w not in STARK:
        i = max(trenn)                                      # längster trennbarer Teil: hinaus|gehen
        opt.append((w[:i], w[i:]))
    if not opt and w not in STARK:                          # Zusammensetzungen: dampfgegart, notgelandet
        for i in range(3, len(w)-3):
            r = w[i:]
            if r in kand and w[:i] not in ZWEI and ge_kern(r) and any((w[:i]+x) in low for x in verb_einfach(r)[1]): opt.append((w[:i], r)); break
    if not opt and w not in STARK and not w.startswith(FEST):      # gebundene Kerne: auf|brezeln, ein|bürgern
        for i in range(len(w)-3, 1, -1):
            r = w[i:]
            if w[:i] in PART and (w[:i]+"ge"+stamm(r)+("et" if dental(stamm(r)) else "t")) in low: opt.append((w[:i], r)); break
    for p in ZWEI:
        if w.startswith(p) and w[len(p):] in kand:
            r = w[len(p):]; ge = ge_kern(r)
            if opt: continue                                # umher|gehen, nicht um|hergehen
            if p in ("wieder","um") and r.startswith(FEST) and not ge and r != "gestalten": opt.append((p, r)); continue   # wieder|erkennen
            if p == "wieder" and zerlege(r):                 # wiederein|lösen
                a, b = zerlege(r)[0]; opt.append((p+a, b)); continue
            _, pps = verb_einfach(r, ge=ge)
            if any((p+x) in low for x in pps if ge) or (p+"zu"+r) in low: opt.append((p, r))
    return opt
def fest(w):
    """untrennbares Präfix abspalten"""
    if w in STARK or w in UNREG: return "", w
    for p in FEST + ZWEI:
        r = w[len(p):]
        if w.startswith(p) and (r in STARK or r in UNREG or r in kand) and len(r) > 3:
            _, pps = verb_einfach(r, ge=False)
            if any((p+x) in low for x in pps) or r in STARK or r in UNREG:
                a, b = fest(r) if r.startswith(FEST) else ("", r)
                return p+a, b
    return "", w
zeilen = []
for w in sorted(kand):
    les = zerlege(w)
    unt = []
    pz = next((p for p in ZWEI if w.startswith(p) and w[len(p):] in kand), None)
    if not les or pz:
        kv, k = fest(w)
        if not les or (kv and kv in ZWEI and pz == kv and not any(k.startswith(q) and k[len(q):] in kand and k not in STARK and not k.startswith(FEST) for q in PART if len(q) > 1 and k not in SCHWACHE_ABL)): unt = [("", kv, k)]
    voll = [(v,)+fest(r) for v, r in les] + unt
    for vor, kv, k in voll:
        ge = True if kv else ge_kern(k)
        fin, pps = verb_einfach(k, ge=ge and not kv)
        pps = [vor+kv+p for p in pps]
        pp2 = max(sum((p+e) in low for e in ADJ_END) for p in pps) >= 3
        i = kv+k; s = stamm(k)
        zu2 = bool(vor) and (sum((vor+"zu"+i+"d"+e) in low for e in ADJ_END) >= 3 or pp2 and k not in SEIN)
        zeilen.append([w, vor, kv, k, ("b" if OG.get(k) else "o") if not ge and not kv else "", "p" if pp2 else "", "z" if zu2 else ""])
starkformen = set()
for w, vor, kv, k, *_ in zeilen:
    if k in STARK or k in UNREG: starkformen |= {vor+kv+x for x in verb_einfach(k)[0]} - {w}
zeilen = [z for z in zeilen if z[0] not in starkformen or z[3] in STARK or z[3] in UNREG or z[0] in DAZU or z[0] in KLARSCHWACH or z[0] in kern0 and "ge"+stamm(z[0])+"t" in low]
zeilen = [z for z in zeilen if not z[0].endswith("tuen") and not (z[1] in ("ab","aus","ein") and re.match("(her|hin|zu)[a-zäöü]{4}", z[0][len(z[1]):]) and z[3] not in kern0)]
os.makedirs("bau", exist_ok=True)
with open("bau/verben.tsv", "w") as f:
    for z in zeilen: f.write("\t".join(z+["E" if z[3] in STUMM or z[0] in STUMM else ""])+"\n")
print("Kandidaten", len(kand), "Lesarten", len(zeilen), "Kerne", len({z[3] for z in zeilen}))

"""Führt Wortformen auf Grundformen zurück"""
from gemeinsam import *
Q, F = speicher("bestand", bestand)                        # (Grundform, Wortart) -> Quellen; Wort -> Grundformen
NF = collections.defaultdict(set); KF = collections.defaultdict(set)      # Substantivformen, kleine Formen
for f, v in F.items():
    for g, a in v: (NF if a == 'Substantiv' else KF)[f].add((g, a))
VERBEN = {g for g, a in Q if a == 'Verb'}; ADJ = {g for g, a in Q if a == 'Adjektiv'}
SUBST = {g for g, a in Q if a == 'Substantiv'}
FUGE = re.compile('.*[AEIOUÄÖÜY].*').match
END = [('INNEN','IN'),('NISSEN','NIS'),('NISSES','NIS'),('NISSE','NIS'),('IEN','IUM'),('EN','UM'),('A','UM'),('EN','US'),('EN','A'),('ES',''),('ENS',''),('EN',''),('ERN',''),('ER',''),('E',''),('S',''),('N',''),('NS',''),('SEN','S'),('SES','S'),('SE','S')]
def substantiv(w, vorhanden, tief=True):
    """-> Menge möglicher Grundformen; vorhanden(Wort) prüft, ob eine Grundform belegt ist"""
    k = K(w)
    if k in NF: return {g for g, _ in NF[k]}, 'bekannt'
    if w[0].isupper() and k in KF and any(a == 'Verb' and K(g) in (k, k[:-1]) for g, a in KF[k]): return set(), 'Infinitiv'
    r = set()
    for i in range(3, len(k)-2):                             # längster bekannter letzter Teil
        t = k[i:]
        if t in NF and FUGE(k[:i]) and (len(t) > 3 or t in ('ÖLE','EIS','ÖLS','ART','TAG','TEE','TOR','BAR','BAD','OHR','RAD','WEG','ZUG','HOF')):
            kopf = w[:len(w)-len(t)] if len(w) == len(k) else w[:-len(t)]
            for g, _ in NF[t]:
                r.add(kopf + g[0].lower() + g[1:])
            break
    if r:
        b = {g for g in r if vorhanden(g)}
        return (b or r), 'Kopf'
    if re.search('[eoiakptrlnmsd]innen$', w): return {w[:-3]}, 'weiblich'
    for e, n in END:
        if k.endswith(e) and len(k) - len(e) >= 3:
            g = w[:len(w)-len(e)] + n.lower()
            if vorhanden(g): r.add(g)
            if e in ('E','ER','ERN','EN') and n == '' :
                g2 = re.sub('äu(?=[^aeiouäöü]*$)|[äöü](?=[^aeiouäöü]*$)', lambda m: {'äu':'au','ä':'a','ö':'o','ü':'u'}[m[0]], g)
                if g2 != g and vorhanden(g2): r.add(g2)
    r.discard(w)
    return (r, 'Endung') if r else ({w}, 'neu')

PART = {w for z in open(ABL / 'partikeln.txt', encoding='utf-8') if z[0] != '#' for w in z.split()} - {'zu'}
VOR = ('be','er','ver','ent','zer','miss','über','unter','um','durch','hinter','wider','wieder','voll')
KV = {f: {g for g, a in v if a == 'Verb'} for f, v in KF.items()}; KV = {f: v for f, v in KV.items() if v}
def klein(w):
    """Form eines Verbs mit bekanntem Grundverb, -eln/-ern mit ausgefallenem e -> Grundformen"""
    r = set()
    for i in range(2, len(w)-2):
        p, f = w[:i], w[i:]
        if p in PART:
            for x in (f, f[2:] if f.startswith('zu') else ''):
                r |= {p + g for g in KV.get(K(x), ()) if x and not (x != g and K(x) == K(g))}
        if p in VOR: r |= {p + g for g in KV.get(K(f), set()) | KV.get(K('ge' + f), set()) if not g.startswith(VOR)}
    if r: return {g for g in r if K(g) == K(w)} or r
    m = re.match('(.+)([lr])(e|est|et|st|t)$', w)
    if m:
        v = (m[1] if m[1][-1] == 'e' else m[1] + 'e') + m[2] + 'n'
        if v in VERBEN: return {v}
        return {v[:i] + v[i:] for i in range(2, len(v)-3) if v[:i] in PART | set(VOR) and v[i:] in VERBEN}
    return set()

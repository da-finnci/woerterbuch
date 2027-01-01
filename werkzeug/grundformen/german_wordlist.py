"""Führt die Formen der german-wordlist auf Grundformen zurück"""
from formen import *
E = [w for w in open(QUELLEN / 'german-wordlist/words', encoding='utf-8').read().split() if spielbar(K(w))]
def enz():
    """german-wordlist -> {(Grundform, Art): Belegformen}"""
    ES = {w for w in E if w[0].isupper()}; EK = {w for w in E if w[0].islower()}
    L = collections.defaultdict(set); rest = []
    for w in ES:
        g, art = substantiv(w, ES.__contains__)
        for x in g: L[x, 'Substantiv'].add(w)
    for w in EK:
        k = K(w)
        if k in KF:
            for g, a in KF[k]: L[g, a].add(w)
        else:
            v = klein(w)
            for g in v: L[re.sub('tuen$', 'tun', g), 'Verb'].add(w)
            if not v: rest.append(w)
    R = set(rest)
    # Verben: trennbarer Teil oder Vorsilbe + bekanntes Verb, sonst belegte Personalformen
    neuV = {}
    for w in sorted(R):
        if not re.search('(en|eln|ern)$', w): continue
        if re.search('t(e|)n$', w) and any(x in EK or x in VERBEN for x in (w[:-3] + 'en', w[:-3] + 'n', w[:-4] + 'en')) : continue
        if any(w.endswith(e) and (w[:-len(e)] in ADJ or w[:-len(e)] + 'em' in EK) for e in ('en','eren','sten','esten')) or re.match('.{2,}zu.{3,}', w) and any(w.startswith(p + 'zu') for p in PART) or re.search('(st|er)en$', w) and w[:-2] + 'em' in EK: continue
        s = w[:-1] if w.endswith(('eln','ern')) else w[:-2]
        if any(s + x in EK for x in ('t','et')) and any(s + x in EK for x in ('st','est')) and not s + 'em' in EK: neuV[w] = 1
        elif any(w[i:] in VERBEN for i in range(2, len(w)-2)) and not s + 'em' in EK and any(s + x in EK for x in ('t','et','st','end','e')): neuV[w] = 1
    V = set(neuV); f2 = collections.defaultdict(set)
    for v in V:
        t = next((i for i in range(1, len(v)-2) if v[i:] in VERBEN), 0); vor, k = v[:t], v[t:]
        fest = vor in ('be','er','ver','ent','zer','miss')
        for a, b, ge in ([('', vor, False)] if fest else [(vor, '', True), ('', vor, False)] if vor else [('', '', not v.endswith('ieren'))]):
            try:
                for f, _ in G.verb(v, a, b, ge=ge, passiv=True, zu=True): f2[K(f)].add(v)
            except Exception: pass
    rest2 = []
    for w in rest:
        if K(w) in f2:
            for v in f2[K(w)]: L[v, 'Verb'].add(w)
        else: rest2.append(w)
    # Adjektive
    adj = {}; r3 = set(rest2)
    for w in rest2:
        for e in ('', 'e', 'em', 'en', 'er', 'es'):
            if e and not w.endswith(e): continue
            b = w[:len(w)-len(e)]
            if len(b) > 2 and (b + 'em' in EK or b + 'es' in EK) and b + 'e' in EK: adj.setdefault(w, b)
    B = set(adj.values())
    def grund(b):
        for e in ('st', 'est', 'er', 'r'):
            if b.endswith(e) and (b[:-len(e)] in B or b[:-len(e)] in ADJ or b[:-len(e)] in EK and b[:-len(e)] + 'e' in EK): return b[:-len(e)]
        m = re.sub('(l|r|n)$', r'e\1', b)
        return m if m != b and m in EK and m in B else b
    offen = []
    for w in rest2:
        if w in adj:
            b = adj[w]; b = grund(grund(b)); L[b, 'Adjektiv'].add(w)
        elif any(w.endswith(e) and grund(w[:len(w)-len(e)]) != w[:len(w)-len(e)] for e in ('e','em','en','er','es')) : L[grund(grund(next(w[:len(w)-len(e)] for e in ('em','en','er','es','e') if w.endswith(e)))), 'Adjektiv'].add(w)
        else: offen.append(w)
    for w in offen:
        if not re.search('(e|est|et|st|te|ten|test|tet|er|em|es|end)$', w) and not any(w.startswith(p + 'zu') for p in PART): L[w, '?'].add(w)
    return dict(L)

"""Neue Grundformen aus Google Books: Grundform, Zerlegung in bekannte Teile, belegte Beugung"""
from formen import *
from regeln import L, haeufig, R as REG
B = speicher("books", books); b = lambda w: B[w][0] if w in B else 0
for D_ in (NF, KF):                                        # nur Formen von Grundformen, die eine Quelle haben
    for f in list(D_):
        D_[f] = {x for x in D_[f] if x in L}
        if not D_[f]: del D_[f]
GUTQ = {'TM','WD','GW'}; sicher_ = lambda *x: not GUTQ.isdisjoint(L.get(x, ()))          # Quellen mit geprüften Wörtern
S = {g for g,a in L if a=='Substantiv'}; AD = {g for g,a in L if a=='Adjektiv'}; V = {g for g,a in L if a=='Verb'}
ST = {klein_an(g): g for g,a in L if a=='Substantiv' and sicher_(g, a) and len(g) >= 3}                     # sichere Substantive
AT = {g for g,a in L if a=='Adjektiv' and sicher_(g, a) and len(g) >= 3}; VT = {g for g,a in L if a=='Verb' and sicher_(g, a) and len(g) >= 4}
STAMM = {v[:-1] if re.search('(eln|ern)$',v) else v[:-2] for v in VT if v.endswith('n')}; STAMM = {s for s in STAMM if len(s) >= 3 and b(s + 'en') + b(s + 'n') >= 5000}
KLEINTEILE = set('ab an auf aus bei da ein her hin los mit nach neben ober unter über um vor wieder zu zwischen zurück zusammen gegen gesamt außen innen anti auto bio co ex extra foto geo haupt hydro hyper infra inter kilo makro mega meta mikro mini mono multi neo neuro non öko para poly post prä pro pseudo psycho quasi radio semi sozio sub super tele thermo trans ultra ur vize video elektro agro audio euro zwei drei vier fünf sechs sieben acht neun zehn'.split())
KEINTEIL = set('ina ion ist inn ing ent ern erl eur ens ese ich ihr sie der die das den dem des ein war sei und ob ade ehe eck ohm olm ort ost ort rat rad'.split()) - {'ort','ost','rat','rad','eck'}
@functools.lru_cache(200000)
def vorn(a):
    """-> Art des ersten Teils oder ''"""
    if a in KLEINTEILE: return 'P'
    if len(a) < 3 or a in KEINTEIL: return ''
    if a in ST and b(ST[a]) >= 100: return 'S'
    for f in ('s','es','n','en','er','e','ns'):
        x = a[:-len(f)]
        if a.endswith(f) and len(x) >= 3 and x in ST and b(ST[x]) >= 200: return 'S'
    if len(a) >= 3 and a + 'e' in ST and b(ST[a + 'e']) >= 1000: return 'S'
    if a in AT and b(a) >= 500: return 'A'
    if a in STAMM: return 'V'
    if len(a) >= 7:                                          # erster Teil selbst zusammengesetzt
        for i in range(3, len(a) - 2):
            if a[i:].rstrip('s') in ST and vorn(a[:i]): return 'S'
    return ''
def teile(w, kopf):
    w = klein_an(w)
    for i in range(2, len(w) - 2):
        if w[i:] in kopf and w[i:] not in KEINTEIL and (len(w) - i > 3 or b(w[i:].capitalize()) >= 20000):
            v = vorn(w[:i])
            if v: return w[:i], w[i:], v
    return None
FEHL = [('rn','m'),('m','rn'),('n','u'),('u','n'),('c','e'),('e','c'),('f','s'),('s','f'),('l','i'),('i','l'),('t','r'),('r','t'),('b','h'),('h','b'),('ii','ü'),('ii','n'),('o','ö'),('a','ä'),('u','ü'),('ö','o'),('ä','a'),('ü','u'),('l','t'),('t','l'),('f','t'),('t','f'),('v','r'),('r','v'),('tt','n'),('n','tt'),('li','h'),('h','li'),('in','m'),('m','in'),('nn','rm'),('rm','nn'),('e','o'),('o','e'),('a','u'),('u','a'),('fs','ss'),('st','ft'),('ft','st'),('ch','eh'),('ck','ek'),('d','cl'),('cl','d'),('ß','b'),('ß','fs'),('j','f'),('k','l'),('g','q'),('i','t'),('r','n'),('x','r'),('ni','m'),('m','ni'),('iu','in'),('ui','m'),('z','j'),('B','ß'),('a','e'),('e','a'),('i','e'),('e','i')]
def lesefehler(w, n):
    """häufigeres Wort, das sich nur durch eine typische Verwechslung unterscheidet"""
    for i in range(len(w)):
        for a, c in FEHL:
            if w.startswith(a, i):
                x = w[:i] + c + w[i+len(a):]
                if b(x) >= 15 * n: return x
        x = w[:i] + w[i+1:]
        if len(x) > 3 and b(x) >= 25 * n and i: return x
        for c in 'enrstil':
            x = w[:i] + c + w[i:]
            if i and b(x) >= 25 * n: return x
    return ''


def kandidaten():
    """(Wort, Wortart) -> Bände, Teile, Regeln, belegte Genitive (Adjektiv, Verb: Zahl der Formen), belegte Mehrzahl, steht bei Eigennamen"""
    aus = collections.defaultdict(set)
    for n, d in REG.items():
        for x, y in d.items(): aus[x].add((n, y))
    NAMEN = woerter(ABL / 'eigennamen.txt')
    for (w, i), (k, o) in speicher('artikel', artikel).items():
        if k - {'Q4167410'} and not o: NAMEN.add(w)
    NAMEN |= {w for _, w, a in speicher('lexeme', None) if a in ('N','N3')}
    POOL = {K(g) for g, _ in L}; C = []
    gr = re.compile('[A-ZÄÖÜ][a-zäöüßé]+').fullmatch; kl = re.compile('[a-zäöüßé]+').fullmatch
    for w, e in B.items():
        if e[0] < 30 or len(w) < 4: continue
        k = K(w)
        if k in POOL or k in NF and gr(w) or k in KF and kl(w): continue
        su = sum(e[1:]) or 1
        if gr(w):
            if e[1] < .7 * su or b(klein_an(w)) > e[0]: continue
            x = sorted(aus.get((w,'Substantiv'), ()))
            t = teile(w, ST)
            if not x and not t:
                g, art = substantiv(w, S.__contains__)
                if art != 'neu' and w not in g: continue
                if art == 'neu' and any(w.endswith(f) and b(w[:-len(f)]) > e[0] for f in ('s','es','n','en','e','er','ern','ns')): continue
            gen = max(b(w + 's'), b(w + 'es')); pl = max([b(w + f) for f in ('n','en','e','nen','er')] + [b(re.sub('(au|[aou])(?=[^aeiouäöüy]*$)', lambda m: {'au':'äu','a':'ä','o':'ö','u':'ü'}[m[0]], w) + f) for f in ('e','er')])
            C.append((w,'Substantiv',e[0],t,x,gen,pl,w in NAMEN))
        elif kl(w):
            if b(w.capitalize()) > 3 * e[0]: continue
            x = sorted(aus.get((w,'Adjektiv'), ()))
            f5 = [b(w + f) for f in ('e','en','er','es','em')]; z = sum(v >= 5 for v in f5)
            if z >= 3 and not (w.endswith('e')) :
                t = teile(w, AT); C.append((w,'Adjektiv',e[0],t,x,z,sum(f5),False))
            elif re.search('(en|eln|ern)$', w) and e[3] >= .6 * su:
                s = w[:-1] if re.search('(eln|ern)$',w) else w[:-2]; z = sum(b(y) >= 5 for y in (s+'t',s+'et',s+'te',s+'ete',s+'st',s+'end',s+'e',s+'ende'))
                p = next(((w[:i],w[i:]) for i in range(2,len(w)-3) if w[i:] in V and (w[:i] in PART or w[:i] in VOR)), None)
                C.append((w,'Verb',e[0],p,x,z,0,False))
    return {(c[0], c[1]): c for c in C}

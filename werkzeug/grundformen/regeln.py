"""Bildet mögliche Grundformen nach Regeln. Welche davon gelten, entscheidet auswahl.py."""
from gemeinsam import *
L = speicher("quellen", lambda: sys.exit("erst zusammen.py ausführen"))
b = lambda w, B=speicher("books", books): B[w][0] if w in B else 0
S = {g for g, a in L if a == 'Substantiv'}; V = {g for g, a in L if a == 'Verb'}; AD = {g for g, a in L if a == 'Adjektiv'}
haeufig = lambda x: sorted(x, key=lambda w: (-b(w), w))         # häufigstes Ausgangswort zuerst
kurz = lambda v: v[:-1] if re.search('(eln|ern)$', v) else v[:-2] if v.endswith('en') else v[:-1]


def bilden():
    R = collections.defaultdict(dict)             # Regel -> {(Wort, Art): aus}
    def r(regel, w, art, aus):
        if (b(w) or regel == 'Einwohner (Wikidata)') and (w, art) not in L and spielbar(K(w)): R[regel].setdefault((w, art), aus)
    # weibliche Formen
    for m in haeufig(S):
        s = m[:-2] if m.endswith('erer') else m[:-1] if m.endswith('e') else m
        for f in sorted({s + 'in', um(s) + 'in'}): r('weiblich', f, 'Substantiv', m)
    # Verben: -ung, -er, -erin, -erei, -bar, Partizipien; Adjektive: -heit, -keit, un-, Substantive: -chen, -lein, -los, -haft, -artig, -förmig
    for v in haeufig(V):
        s = kurz(v)
        if len(s) < 3: continue
        n = s[:-2] + s[-1] if re.search('[^aeiouäöü]e[lr]$', s) else s
        for x in sorted({s, n}): r('-ung', (x + 'ung').capitalize(), 'Substantiv', v)
        for x in sorted({s, n}): r('-er', (x + 'er').capitalize(), 'Substantiv', v); r('-erei', (x + 'erei').capitalize(), 'Substantiv', v)
        if re.search('e[lr]$', s): r('-er', (s + 'ei').capitalize(), 'Substantiv', v)
        r('-bar', s + 'bar', 'Adjektiv', v); r('Un-', 'un' + s + 'bar', 'Adjektiv', v)
    for a in haeufig(AD):
        if a.endswith(('ig','lich','bar','sam','isch')): r('-keit', (a + 'keit').capitalize(), 'Substantiv', a)
        elif a.endswith(('los','haft')): r('-keit', (a + 'igkeit').capitalize(), 'Substantiv', a)
        else: r('-heit', (a + 'heit').capitalize(), 'Substantiv', a); r('-keit', (a + 'igkeit').capitalize(), 'Substantiv', a); r('-ität', (re.sub('(e|ell|il)$', '', a) + 'ität').capitalize(), 'Substantiv', a)
        if not a.startswith('un'): r('Un-', 'un' + a, 'Adjektiv', a)
    for m in haeufig(S):
        s = re.sub('(en|e)$', '', m)
        for e in ('chen','lein'):
            for x in sorted({m, s, um(s), um(m)}): r('-' + e, x + e, 'Substantiv', m)
        k = m.lower()
        for e in ('artig','förmig','los','haft','mäßig','frei','reich','voll','haltig','ähnlich','farben','farbig'):
            for f in ('', 's', 'n', 'en', 'es'): r('-' + e, k + f + e, 'Adjektiv', m)
        st = re.sub('(ie|ik|e|us|um|a)$', '', k)
        for e in ('isch','istisch','atisch'): r('-isch', st + e, 'Adjektiv', m)
    # Einwohner zu Orten und Ländern, Völker, Sprachen, Währungen
    A_ = speicher('artikel', artikel); ORT = spalte('art_siedlung', 'k') | spalte('art_region', 'k'); GELD = spalte('art_waehrung', 'k')
    ART_GELD = {w.split()[-1] for (w, i), (k, o) in A_.items() if k & GELD}
    orte = {w for (w, i), (k, o) in A_.items() if k & ORT and einzelwort(w)}
    for o in haeufig(orte):
        s = re.sub('(ien|en|a|o|e|i|us|um)$', '', o); 
        for e in sorted({o + 'er', re.sub('en$', 'er', o), s + 'er', s + 'aner', s + 'enser', s + 'inger', o + 'ner', re.sub('el?n$', 'ler', o), re.sub('e$', 'er', o), re.sub('ien$', 'ier', o), o + 'aner', s + 'ese', s + 'ine', re.sub('ien$', 'e', o)}):
            r('Einwohner', e, 'Substantiv', o)
            r('Einwohnerin', re.sub('e$', '', e) + 'in', 'Substantiv', o)
            z = re.sub('(er|e)$', '', e).lower()
            for x in sorted({z + 'isch', z + 'erisch', z + 'sch', o.lower() + 'isch', o.lower() + 'ensisch', s.lower() + 'esisch', s.lower() + 'inisch', s.lower() + 'anisch'}): r('Ort -isch', x, 'Adjektiv', o)
    for w in sorted(spalte('namen_bewohner_*', 'w')):
        w = re.sub('innen$', 'in', w)
        if einzelwort(w) and w.endswith(('er', 'in', 'ese', 'ene')): r('Einwohner (Wikidata)', w, 'Substantiv', 'Wikidata P1549')
    gnd = speicher('normdatei', normdatei)
    nd = lambda t: {w for t_, x in gnd.values() if t in t_ for w in x if einzelwort(w)}
    for w in sorted({w for w in spalte('namen_volk_*', 'w') if einzelwort(w)} | nd('EthnographicName')):
        e = w[:-1] if w.endswith('en') and w[:-1] + 'n' == w else w; r('Volk', e, 'Substantiv', 'Volk')
        s = re.sub('(ern|er|en|e|n|s|i|a)$', '', w).lower(); r('Volk -isch', s + 'isch', 'Adjektiv', w); r('Volk weiblich', s.capitalize() + 'in', 'Substantiv', w); r('Volk weiblich', re.sub('n$','',w) + 'in', 'Substantiv', w)
    for w in sorted({w for w in spalte('namen_sprache_*', 'w') if einzelwort(w)} | nd('Language')):
        if w.endswith('sch'): r('Sprache', w, 'Substantiv', 'Sprache'); r('Sprache -isch', w.lower(), 'Adjektiv', w)
    for w in sorted(spalte('namen_waehrung_*', 'w')):
        for t in w.split():
            if einzelwort(t) and t in ART_GELD and len(t) > 2: r('Währung', t, 'Substantiv', 'Währung')
    return dict(R)


R = speicher("regeln", bilden)

# Seconda fase: metadati (verificati a mano), oggetto, paragrafi, riferimenti al D.Lgs. 81/2008
import pickle, re, os, json, collections, sys
sys.path.insert(0, os.path.dirname(__file__))
docs = pickle.load(open('/home/claude/inl/docs.pkl', 'rb'))
# nome file -> (tipo, numero, data, etichetta)   tipo: C circolare, L lettera circolare / nota
META = {
 'INL-circolare-1-2018': ('C', 1, '11/01/2018'), 'Circolare-n-2-del-25012018': ('C', 2, '25/01/2018'), 'Circolare-n-3-del-25012018': ('C', 3, '25/01/2018'),
 'INL-circolare-n-4-2018': ('C', 4, '12/02/2018'), 'INL-Circolare-n-5-del-19': ('C', 5, '19/02/2018'), 'INL-Circolare-n-6-del': ('C', 6, '29/03/2018'),
 'INL-Circolare-n-7-del': ('C', 7, '29/03/2018'), 'INL-Circolare-n-8-del': ('C', 8, '18/04/2018'), 'INL-Circolare-n-9-del': ('C', 9, '01/06/2018'),
 'Circolare-n-10-del': ('C', 10, '11/07/2018'), 'Circolare-n-11-2018': ('C', 11, '26/07/2018'),
 'Circolare-n-1-del-14012019': ('C', 1, '14/01/2019'), 'Circolare-n-2-del-14012019': ('C', 2, '14/01/2019'), 'Circolare-n-3-dell': ('C', 3, '11/02/2019'),
 'Circolare-n-4-dell': ('C', 4, '11/02/2019'), 'Circolare-n-5-del-28022019': ('C', 5, '28/02/2019'), 'Circolare-INL-n-6-del-3-4-2019': ('C', 6, '03/04/2019'),
 'INL-circolare-n.-7-2019': ('C', 7, '06/05/2019'), 'INL-circ-n-8-reddito': ('C', 8, '24/07/2019'), 'Circolare-INL-n-9-10092019': ('C', 9, '10/09/2019'),
 'Circ.-n.11_Rilevazione': ('C', 11, '09/10/2019'), 'Integrazione-circolare-2-2019': ('L', 'prot. 1148', '05/02/2019'),
 'INL-DCVigilanza-lavoro-intermittente': ('L', 'prot. 1311', '12/02/2020'), 'Circolare-INL-1-11032020': ('C', 1, '11/03/2020'), 'Circolare-INL-n-2-28072020': ('C', 2, '28/07/2020'),
 'Circolare-INL-3-del-30-07-2020': ('C', 3, '30/07/2020'), 'Circolare-INL-4-25092020': ('C', 4, '25/09/2020'), 'Circolare-n-5-del-30-settembre-2020': ('C', 5, '30/09/2020'),
 'Circolre-n-6-del-5-ottobre-2020': ('C', 6, '05/10/2020'), 'Circolare-n-7-del-30-10-2020': ('C', 7, '30/10/2020'),
 'Circolare-INL-n-1-2021': ('C', 1, '08/02/2021'), 'INL-circ-n-2-2021': ('C', 2, '19/10/2021'), 'INL-circ-n-3-2021': ('C', 3, '09/11/2021'), 'INL-Circolare-n-4-2021': ('C', 4, '09/12/2021'),
 'Circolare-1-16022022': ('C', 1, '16/02/2022'), 'INL-Circolare-2-07-04-2022': ('C', 2, '07/04/2022'), 'INL-circ-3-2022': ('C', 3, '05/07/2022'), 'INL-circolare-4-2022': ('C', 4, '10/08/2022'),
 'INL-Circolare-1-15-02-2023': ('C', 1, '15/02/2023'), 'Circolare-INLn.-2-del-25-10-2023': ('C', 2, '25/10/2023'), 'INL-nota-26-ottobre-2023': ('L', 'prot. 460', '26/10/2023'),
 'inlavoro.INL_.Circolari_INLR.0000001.30-01-2024': ('C', 1, '30/01/2024'), 'INL-Circ.-n.-4_2024': ('C', 4, '23/09/2024'), 'INL.Circolari_INLR.0000001.23-02-2026': ('C', 1, '23/02/2026'),
}
def fix(s):
    s = s.replace('­', '').replace(' ’ ', '’').replace('’ ', '’').replace(' ’', '’').replace('“ ', '“').replace(' ”', '”').replace('( ', '(').replace(' )', ')')
    s = re.sub(r'\s+([.,;:])(?=\s|$)', r'\1', s)
    s = re.sub(r'\b(art\.\s*\d)\s(\d)\b(?=,)', r'\1\2', s)
    s = re.sub(r'\b(\d) (\d+/(?:19|20)\d\d)\b', r'\1\2', s)
    return re.sub(r'\s+', ' ', s).strip()
out = []
for d in docs:
    b = os.path.basename(d['f'])
    key = next(k for k in META if b.startswith(k)); tipo, n, dt = META[key]
    L = d['L'][d['oi']:]
    # righe ripetute su più pagine (timbri, intestazioni) -> via
    cnt = collections.Counter(l['t'] for l in d['L']); pgs = collections.defaultdict(set)
    for l in d['L']: pgs[l['t']].add(l['pg'])
    L = [l for l in L if not (len(pgs[l['t']]) > 1 and len(l['t']) < 80 and cnt[l['t']] >= 2)]
    sz = collections.Counter(round(l['sz']) for l in L).most_common(1)[0][0]
    body, notes = [], []
    for l in L:
        (notes if l['sz'] < sz - 1.5 and l['top'] > l['H'] * 0.55 else body).append(l)
    # oggetto
    O = [body[0]['t']]; i = 1
    while i < len(body) and i < 8 and not re.search(r'[.”"]\s*$', O[-1]) and body[i]['pg'] == body[0]['pg'] and body[i]['top'] - body[i - 1]['top'] < 32:
        O.append(body[i]['t']); i += 1
    ogg = fix(re.sub(r'^\s*oggetto\s*:\s*', '', ' '.join(O), flags=re.I))
    # testo completo dell'oggetto anche se termina senza punto
    base = collections.Counter(round(l['x0']) for l in body[i:]).most_common(1)[0][0] if body[i:] else 0
    paras = []; prev = None; ABR = re.compile(r'(?:\b(?:n|nn|art|artt|lett|co|comma|l|d\.l|d\.lgs|ss|cit|pag|p|c|c\.p|c\.c|prot|D\.L|L|s\.m\.i|u\.s|ecc|cfr|es|v)\.|\d\.)$', re.I)
    BL = body[i:]
    for j, l in enumerate(BL):
        t = l['t']
        pe = j == 0 or (re.search(r'[.:;!?”"]\s*$', BL[j - 1]['t']) and not BL[j - 1]['b'])
        head = l['b'] and len(t) < 110 and not re.search(r'[;,]$', t) and pe and not (j + 1 < len(BL) and BL[j + 1]['b'] and BL[j + 1]['pg'] == l['pg']) and not (j + 1 < len(BL) and re.match(r'^[a-zà-ù]', BL[j + 1]['t']) and not re.search(r'[.:]$', t))
        indent = l['x0'] > base + 6
        endp = prev is not None and re.search(r'[.:;!?”"]\s*$', prev['t']) and not ABR.search(prev['t'].strip())
        newp = prev is None or (endp and (indent or re.match(r'^[A-ZÀ-Ù•\-–“"(]', t))) \
            or re.match(r'^([•\-–▪➢]|\d+[.)]\s|[a-z][)]\s)', t) or (l['pg'] == prev['pg'] and l['top'] - prev['top'] > 24) \
            or re.match(r'^(IL|Il) DIRETTORE', t) or head or (prev is not None and prev.get('head', False))
        l['head'] = head
        if newp or not paras: paras.append(('§' if head else '') + t)
        else: paras[-1] = paras[-1][:-1] + t if re.search(r'\w-$', paras[-1]) else paras[-1] + ' ' + t
        prev = l
    paras = [fix(p) for p in paras if fix(p)]
    if notes:
        nn = []; 
        for l in notes:
            if re.match(r'^\d+\s', l['t']) or not nn: nn.append(l['t'])
            else: nn[-1] += ' ' + l['t']
        paras.append('Note: ' + ' · '.join(fix(x) for x in nn))
    y = dt[-4:]
    lab = (f'Circolare INL n. {n}/{y}' if tipo == 'C' else f'Nota INL {n}') + f' del {dt}'
    did = f'N{y}-{n}' if tipo == 'C' else 'N' + y + dt[3:5] + dt[:2]
    out.append({'id': did, 's': tipo, 't': lab, 'o': ogg, 'p': paras, 'y': int(y), 'dt': dt, 'f': d['f'], 'pdf': f'circ/{y}/' + re.sub(r'[^A-Za-z0-9._-]+', '-', b)})
assert len({o['id'] for o in out}) == len(out), collections.Counter(o['id'] for o in out).most_common(3)
# riferimenti: solo articoli/allegati del D.Lgs. 81/2008 (citazione seguita entro poche parole da 81/2008 o 81/08),
# oppure qualsiasi art. citato nell'oggetto se l'oggetto riguarda il D.Lgs. 81/2008
R81 = r'(?:81\s*/\s*(?:20)?08|n\.?\s*81\s+del\s+(?:9\s+aprile\s+)?2008|9\s+aprile\s+2008,?\s*n\.?\s*81|testo unico|tusl)'
def refs81(text, loose):
    a, l = [], []
    for m in re.finditer(r'\b(?:art(?:t)?\.|articol[oi])\s*((?:\d+(?:[\s-]*(?:bis|ter|quater|quinquies|sexies|septies|octies))?(?:\s*(?:,|e|ed)\s*(?=\d))?)+)', text, re.I):
        tail = text[m.end():m.end() + 90]
        mm = re.search(R81, tail, re.I); ok = False
        if mm and ';' not in tail[:mm.start()]:
            seg = tail[:mm.start()]
            other = re.search(r'(?:\bd\.?\s*l(?:gs)?\.?|decreto[- ]legge|decreto legislativo|\blegge|\bl\.|\bd\.?\s*p\.?\s*r|\bd\.?\s*m\.)\s*(?:\d{1,2}°?\s+\w+\s+\d{4},?\s*)?(?:n\.?\s*)?(?!81\b)\d+|\bc\.\s*[pc]\.|codice|regolamento|direttiva', seg, re.I)
            ok = not other and not re.search(r'\bart(?:t)?\.|\barticol', seg, re.I)
        if not ok and not loose: continue
        if not ok and re.search(r'^\W{0,3}(?:del|della|dello|dal|,)?\s*(?:d\.?\s*p\.?\s*r|decreto|legge|l\.\s*n|l\.\s*\d|c\.\s*c|c\.\s*p|codice|d\.?\s*m|d\.?\s*l|regolamento|direttiva|comma\s+\d+[^.]{0,20}(?:d\.?\s*l|legge|l\.))', tail, re.I): continue
        for x in re.findall(r'\d+(?:[\s-]*(?:bis|ter|quater|quinquies|sexies|septies|octies))?', m.group(1), re.I):
            a.append(re.sub(r'[\s-]+', '-', x.lower()))
    for m in re.finditer(r'\ballegat[oi]\s+([IVXL]+|3A|3B)\b', text, re.I):
        if re.search(r'^[^;]{0,60}?' + R81, text[m.end():m.end() + 80], re.I) or (loose and not re.search(r'^\W{0,3}(?:del|al)\s*(?:d\.?\s*m|decreto|d\.?\s*p\.?\s*r)', text[m.end():m.end()+30], re.I)):
            l.append(m.group(1).upper())
    return a, l
ARTS = set(json.load(open('/home/claude/t.u.s.l.-81-2008/data.json'))['arts'][i]['n'] for i in range(len(json.load(open('/home/claude/t.u.s.l.-81-2008/data.json'))['arts']))) if False else None
for o in out:
    loose = bool(re.search(R81, o['o'], re.I))
    a1, l1 = refs81(o['o'], loose)
    a2, l2 = refs81(' '.join(o['p']), False)
    o['a'] = sorted(set(a1 + a2), key=lambda x: (int(re.match(r'\d+', x).group()), x)); o['l'] = sorted(set(l1 + l2))
pickle.dump(out, open('/home/claude/inl/out.pkl', 'wb'))
for o in sorted(out, key=lambda o: o['id']):
    print(o['id'], o['t'], '|', o['o'][:70], '| art', o['a'], o['l'], '| par', len(o['p']))

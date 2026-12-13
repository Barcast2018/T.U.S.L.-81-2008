# Appendice normativa -> norme.json (atti, categorie, blocchi: titoli con ancora, paragrafi, note)
import pickle, re, json, collections
L = pickle.load(open('/home/claude/norme/lines.pkl', 'rb'))
KW = r'^(DECRETO|LEGGE|D\.\s?Lgs|D\.LGS|DECRETO-LEGGE|ACCORDO|REGOLAMENTO|LINEA GUIDA|Circolare|Nota del)'
CATS = {'AMBIENTI CONFINATI': 'Ambienti confinati', 'IMPIANTI ELETTRICI': 'Impianti elettrici', 'GESTIONE DELLE EMERGENZE': 'Gestione delle emergenze e antincendio',
        'TRASPORTO FERROVIARIO': 'Trasporto ferroviario', 'AMBITO PORTUALE E A BORDO DELLE NAVI': 'Ambito portuale e a bordo delle navi', 'ALTRI DECRETI': 'Altri decreti'}
MON = 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
def fix(s):
    s = s.replace(' ’ ', '’').replace('’ ', '’').replace(' ’', '’').replace('“ ', '“').replace(' ”', '”').replace('( ', '(').replace(' )', ')')
    s = re.sub(r'\s+([.,;:])(?=\s|$)', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip()
body = [l for l in L if 45 <= l['top'] <= 790 and not re.match(r'^D\.lgs\. 9 Aprile 2008, n\. 81 - Testo Unico', l['t'])]
acts = []; cat = 'Decreti attuativi'; cur = None; prev = None
def is_start(l, p):
    if l['sz'] >= 15: return False
    if l['sec'] == 'A': ok = l['b'] and l['sz'] >= 11.5 and re.match(KW, l['t'])
    else: ok = l['b'] and l['i'] and 9.5 <= l['sz'] <= 10.5 and re.match(KW, l['t']) and l['x0'] > 45 and l['t'] != 'DECRETO MINICODICE'
    if not ok: return False
    same = p and p['pg'] == l['pg'] and abs(l['top'] - p['top']) < 20 and p['b'] == l['b'] and p['sz'] == l['sz'] and p['i'] == l['i']
    return not same
for l in body:
    if l['sz'] >= 15: prev = l; continue
    if l['sec'] == 'C' and l['b'] and l['sz'] >= 11.5 and l['t'].strip() in CATS:
        cat = CATS[l['t'].strip()]; prev = l; continue
    if is_start(l, prev):
        cur = {'c': cat, 'tl': [l['t']], 'pg': l['pg'], 'L': [], 'st': l}; acts.append(cur); prev = l; continue
    if cur is not None:
        st = cur['st']
        if not cur['L'] and l['b'] == st['b'] and l['sz'] == st['sz'] and l['i'] == st['i'] and (l['pg'] == prev['pg'] and l['top'] - prev['top'] < 20):
            cur['tl'].append(l['t'])
        else: cur['L'].append(l)
    prev = l
ABR = re.compile(r'(?:\b(?:n|nn|art|artt|lett|co|comma|l|d\.l|d\.lgs|ss|cit|pag|p|c|prot|D\.L|L|s\.m\.i|u\.s|ecc|cfr|es|v|D\.P\.R|D\.M|Dott|Ing|Sig)\.)$', re.I)
def blocks(Ls):
    out = []; base = collections.Counter(round(l['x0']) for l in Ls if not l['b']).most_common(1)
    base = base[0][0] if base else 43
    prv = None; notes = []
    for l in Ls:
        t = l['t']
        if l['sz'] <= 8.5:      # note a piè di pagina
            if re.match(r'^\d{1,3}\s', t) or not notes or notes[-1][0] != l['pg']: notes.append([l['pg'], t])
            else: notes[-1][1] += ' ' + t
            continue
        if notes and prv is not None and l['pg'] != notes[-1][0]:
            out += [['n', fix(n[1])] for n in notes]; notes = []
        head = l['b'] and not re.match(r'^[a-zà-ù]', t) and len(t) < 160
        if head:
            if out and out[-1][0] == 'h' and prv is not None and prv.get('hd') and l['pg'] == prv['pg'] and l['top'] - prv['top'] < 16 and not re.match(r'^(Art(icolo)?\.?\s*\d|ALLEGATO|CAPO|TITOLO|SEZIONE)', t, re.I):
                out[-1][1] += ' ' + t
            else: out.append(['h', t])
            l['hd'] = True; prv = l; continue
        l['hd'] = False
        indent = l['x0'] > base + 8
        endp = prv is not None and re.search(r'[.:;!?”"]\s*$', prv['t']) and not ABR.search(prv['t'].strip())
        newp = prv is None or prv.get('hd') or (endp and (indent or re.match(r'^[A-ZÀ-Ù•\-–“"(]', t))) \
            or re.match(r'^([•\-–▪➢]|\d+(\.\d+)*[.)]\s|[a-z]{1,2}[).]\s|\d+-(bis|ter|quater)\.)', t) or (l['pg'] == prv['pg'] and l['top'] - prv['top'] > 17)
        if newp or not out or out[-1][0] != 'p': out.append(['p', t])
        else: out[-1][1] = out[-1][1][:-1] + t if re.search(r'[a-zà-ù]-$', out[-1][1]) else out[-1][1] + ' ' + t
        prv = l
    out += [['n', fix(n[1])] for n in notes]
    res = []
    for k, t in out:
        t = fix(t)
        if not t: continue
        if k == 'h':
            m = re.match(r'^Art(?:icolo|\.)?\s*(\d+(?:[\s-]*(?:bis|ter|quater|quinquies|sexies|septies|octies))?)\b', t, re.I)
            a = re.match(r'^ALLEGATO\s+([IVXL]+|[A-Z]|\d+)\b', t)
            res.append(['h', t, ('a' + re.sub(r'[\s-]+', '-', m.group(1).lower())) if m else ('al-' + a.group(1)) if a else None])
        else: res.append([k, t])
    seen = set()
    for r in res:       # ancore univoche
        if r[0] == 'h' and r[2]:
            if r[2] in seen: r[2] = None
            else: seen.add(r[2])
    return res
def slug(t):
    T = t.upper(); y = re.search(r'\b(19|20)\d\d\b', t); y = y.group() if y else ''
    n = re.search(r'\bN\.?\s*(\d+)\b', T)
    d = re.search(r'(\d{1,2})°?\s+(' + '|'.join(MON) + r')\s+(\d{4})', t, re.I)
    d2 = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', t)
    kind = 'dpr' if 'PRESIDENTE DELLA REPUBBLICA' in T else 'dlgs' if re.match(r'^(D\.\s?LGS|DECRETO LEGISLATIVO)', T) else 'dl' if T.startswith('DECRETO-LEGGE') else \
        'di' if 'INTERMINISTERIALE' in T else 'dd' if 'DIRETTORIALE' in T else 'dm' if T.startswith('DECRETO') else 'l' if T.startswith('LEGGE') else \
        'acc' if T.startswith('ACCORDO') else 'reg' if T.startswith('REGOLAMENTO') else 'lg' if T.startswith('LINEA') else 'circ' if T.startswith('CIRCOLARE') else 'nota'
    if n and kind not in ('acc', 'reg', 'lg'): return f'{kind}-{n.group(1)}-{y}'
    if d: return f'{kind}-{int(d.group(1))}-{MON.index(d.group(2).lower()) + 1}-{d.group(3)}'
    if d2: return f'{kind}-{int(d2.group(1))}-{int(d2.group(2))}-{d2.group(3)}'
    return kind + '-' + re.sub(r'[^a-z0-9]+', '-', t.lower())[:30].strip('-')
res = []; ids = collections.Counter()
for a in acts:
    title = fix(' '.join(a['tl']))
    L2 = a['L']; gu = ''
    sub = []
    # sottotitolo (in C il titolo è su più righe di stile uguale) e riga della Gazzetta Ufficiale
    while L2 and L2[0]['i'] and not L2[0]['b'] and re.match(r'^(Pubblicat|\(?G\.?U|Entrat|Gazzetta|\d)', L2[0]['t']):
        gu += ' ' + L2[0]['t']; L2 = L2[1:]
    m = re.match(r'^(.*?\b(?:n\.\s*\d+|\d{4}|\d{1,2}/\d{1,2}/\d{4})\b\.?)\s+(\S.*)$', title) if not re.match(r'^(ACCORDO|REGOLAMENTO|LINEA|Circolare|Nota)', title, re.I) else None
    t1, st = (m.group(1), m.group(2)) if m and len(m.group(2)) > 15 else (title, '')
    sid = slug(title); ids[sid] += 1
    if ids[sid] > 1: sid += '-' + str(ids[sid])
    res.append({'id': sid, 'c': a['c'], 't': t1, 'st': st, 'gu': fix(gu), 'pg': a['pg'], 'b': blocks(L2)})
cats = []
for r in res:
    if r['c'] not in cats: cats.append(r['c'])
json.dump({'v': 1, 'cats': cats, 'acts': res}, open('norme.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for r in res: print(r['id'], '|', r['c'][:12], '|', r['t'][:70], '|', r['st'][:50], '| GU', r['gu'][:30], '| b', len(r['b']), 'h', sum(1 for b in r['b'] if b[0] == 'h'))

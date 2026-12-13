# Stage 2: assemble articles, annexes, sanctions, footnotes into app data
import json, re, collections

# Usage (from the repository root): python3 tools/extract.py && python3 tools/render.py && python3 tools/build.py
# EDITION: update the label below when a new edition of the PDF is used
EDITION = 'D.lgs. 81/08 - Testo coordinato, ed. Ottobre 2026 (Rev. ottobre 2026)'
S = json.load(open('stage1.json'))

SUF = r'(?:[- ]?(?:bis|ter|quater|quinquies|sexies|septies|octies|novies|nonies|decies|undecies|duodecies|terdecies|quaterdecies|quinquiesdecies))?'
RE_ART = re.compile(r'^Articolo\s+(\d+' + SUF + r')\.?\s*[-–]\s*(.*)$')
RE_TIT = re.compile(r'^(TITOLO|CAPO|SEZIONE)\s+([IVXL]+' + SUF + r')\b\s*[-–]?\s*(.*)$', re.I)
RE_COMMA = re.compile(r'^(\d+' + SUF + r')\.\s')
RE_LETT = re.compile(r'^([a-z]{1,2}' + SUF + r')\)\s')
RE_NUM = re.compile(r'^(\d+' + SUF + r')\)\s')
RE_PUNTO = re.compile(r'^(\d+(?:\.\d+)+)\.?(?:\s|$)')
RE_BUL = re.compile(r'^[•▪\-–]\s')
AUXLAB = re.compile(r'^(Richiami|INTERPELLI|CIRCOLARI|LETTERE CIRCOLARI|DECRETI|DOCUMENTI TECNICI|ALTRI PROVVEDIMENTI|LINK ESTERNI|Note all|Note al|Avvertenza)')

def clean_runs(runs):
    out = []
    for t, f in runs:
        f2 = ''.join(ch for ch in 'pmyls' if ch in f)
        if 'b' in f and 'l' not in f: pass
        if out and out[-1][1] == f2: out[-1][0] += t
        else: out.append([t, f2])
    return out

def runs_text(runs):
    return ''.join(t for t, f in runs if 's' not in f)

def join_runs(a, b):
    if a and b:
        if not a[-1][0].endswith(' ') and not b[0][0].startswith(' '):
            a = a[:-1] + [[a[-1][0] + ' ', a[-1][1]]]
    r = a + b
    out = []
    for t, f in r:
        if out and out[-1][1] == f: out[-1][0] += t
        else: out.append([t, f])
    return out

def norm(runs):
    out = []
    for t, f in runs:
        t = re.sub(r'\s+', ' ', t)
        if not t: continue
        if out and out[-1][1] == f: out[-1][0] += t
        else: out.append([t, f])
    if out:
        out[0][0] = out[0][0].lstrip()
        out[-1][0] = out[-1][0].rstrip()
    out = [r for r in out if r[0]]
    m2 = []
    for r in out:
        if len(m2) >= 2 and m2[-1][0].strip() == '' and m2[-2][1] == r[1]:
            sp = m2.pop(); m2[-1][0] += sp[0] + r[0]
        elif m2 and m2[-1][1] == r[1]:
            m2[-1][0] += r[0]
        else: m2.append(r)
    return m2

# ---------------- footnotes ----------------
NOTES = []   # {sec, n, pg, r}
def collect_notes():
    for p in S:
        sec = p['sec']
        for it in p['items']:
            if it['k'] != 'line' or it['zone'] != 'foot': continue
            runs = it['runs']
            first = runs[0]
            m = None
            if 's' in first[1] and first[0].strip().isdigit():
                m = first[0].strip(); body = runs[1:]
            else:
                mm = re.match(r'^\s*(\d{1,3}) (\S.*)$', runs_text(runs))
                if mm and it['x0'] < 45 and NOTES and NOTES[-1]['sec'] == sec and int(mm.group(1)) == int(NOTES[-1]['n'])+1:
                    m = mm.group(1); body = [[mm.group(2), '']]
            if m:
                NOTES.append({'sec': sec, 'n': m, 'pg': p['pg'], 'r': norm(clean_runs(body))})
            elif NOTES and NOTES[-1]['sec'] == sec:
                NOTES[-1]['r'] = norm(join_runs(NOTES[-1]['r'], clean_runs(runs)))
collect_notes()

# ---------------- stream assembly ----------------
def blocks_for(sec):
    """yield structural events in order"""
    ev = []
    for p in S:
        if p['sec'] != sec: continue
        for it in p['items']:
            if it['k'] == 'line' and it['zone'] == 'foot': continue
            it = dict(it); it['binfo'] = p['boxes']; it['pgimg'] = p['images']
            ev.append(it)
    return ev

def amounts(text):
    t = text.replace(' ', ' ')
    res = []
    num = r'(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?)'
    for m in re.finditer(r'(ammenda|sanzione amministrativa pecuniaria|sanzione amministrativa|sanzione pecuniaria amministrativa|sanzione pecuniaria)\s+(?:da\s+' + num + r'\s+(?:a|ad)\s+' + num + r'|fino a\s+' + num + r')\s*(?:euro|€)', t, re.I):
        kind = 'P' if m.group(1).lower() == 'ammenda' else 'A'
        f = lambda s: float(s.replace('.', '').replace(',', '.')) if s else None
        mn, mx = f(m.group(2)), f(m.group(3) or m.group(4))
        res.append({'k': kind, 'min': mn, 'max': mx})
    arr = bool(re.search(r'\barresto\b', t, re.I))
    alt = bool(re.search(r'arresto[^;\[]*?\b(o|ovvero)\s+(con\s+l\')?ammenda', t, re.I))
    perlav = bool(re.search(r'per ciascun', t, re.I))
    return {'a': res, 'arr': arr, 'alt': alt, 'pl': perlav}

def assemble(sec):
    ev = blocks_for(sec)
    units = []   # articles or annexes
    toc = []
    path = {}
    cur = None
    para = None   # current paragraph dict
    box = None
    aux = None
    def flush():
        nonlocal para
        if para and cur is not None:
            para['r'] = norm(para['r'])
            if para['r']: cur['b'].append(para)
        para = None
    def end_box():
        nonlocal box
        box = None
    def end_aux():
        nonlocal aux
        aux = None
    gap_seen = False
    pgend = {}
    lastline_pg = None
    for it in ev:
        if cur is not None: pgend[it['pg']] = cur
        if it['k'] == 'gap':
            flush(); gap_seen = True; continue
        if it['k'] == 'table':
            flush(); end_aux(); end_box()
            if cur is not None:
                rows = [[c if c is None else [re.sub(r'\s+', ' ', c[0]).strip(), c[1]] for c in r] for r in it['rows']]
                cur['b'].append({'k': 'tab', 'rows': rows, 'pg': it['pg']})
            continue
        runs = clean_runs(it['runs'])
        text = runs_text(runs).strip()
        if not text:
            continue
        # ----- box lines
        if it['zone'] == 'box':
            flush(); end_aux()
            bi = it['box']; lab = it['binfo'][bi]['label'] if bi is not None and bi < len(it['binfo']) else ''
            kind = 'A' if any(ch in lab.lower() for ch in 'mvt') else 'P'
            key = (it['pg'], bi)
            if box is None or (box['key'] != key and not (box['kind'] == kind and box['lastpg'] == it['pg'] - 1 and box['open'])):
                box = {'k': 'box', 'kind': kind, 'dest': '', 'e': [], 'key': key, 'lastpg': it['pg'], 'open': True}
                if cur is not None: cur['b'].append(box)
            box['key'] = key; box['lastpg'] = it['pg']
            if text.startswith('Sanzioni') or (it['bold'] and not box['e'] and not text.startswith('•')):
                if box['e']:
                    box = {'k': 'box', 'kind': kind, 'dest': '', 'e': [], 'key': key, 'lastpg': it['pg'], 'open': True}
                    cur['b'].append(box)
                box['dest'] = (box['dest'] + ' ' + text).strip() if box['dest'] else text
                continue
            if text.startswith('•'):
                box['e'].append({'l': [norm(runs)[0:]]})
                box['e'][-1]['l'][0][0][0] = box['e'][-1]['l'][0][0][0].lstrip('• ').lstrip()
            elif text.startswith('-') or text.startswith('–') or not box['e']:
                if not box['e']: box['e'].append({'l': []})
                box['e'][-1]['l'].append(norm(runs))
            else:
                if box['e'][-1]['l']:
                    box['e'][-1]['l'][-1] = norm(join_runs(box['e'][-1]['l'][-1], runs))
                else:
                    box['e'][-1]['l'].append(norm(runs))
            continue
        # a body line after a box: close box continuation possibility
        if box is not None:
            box['open'] = False
        box = None
        # ----- headings
        if sec == 'D':
            m = RE_ART.match(text)
            if m and it['bold'] and it['sz'] >= 9.5:
                flush(); end_aux()
                cur = {'n': re.sub(r'(\d+)[ -]?([a-z]+)', r'\1-\2', m.group(1)), 't': m.group(2).strip(), 'b': [], 'pg': it['pg'],
                       'path': [path.get(k) for k in ('TITOLO', 'CAPO', 'SEZIONE') if path.get(k)]}
                units.append(cur); toc.append({'a': cur['n']})
                continue
            m = RE_TIT.match(text)
            if m and it['bold'] and it['sz'] >= 9.5:
                flush(); end_aux()
                lvl = m.group(1).upper()
                # heading may wrap: if previous toc entry same level & no articles since, join
                if toc and toc[-1].get('lv') == lvl and toc[-1].get('_open'):
                    pass
                path[lvl] = text
                if lvl == 'TITOLO': path.pop('CAPO', None); path.pop('SEZIONE', None)
                if lvl == 'CAPO': path.pop('SEZIONE', None)
                toc.append({'lv': lvl, 't': text})
                cur = None if cur is None else cur
                continue
            if it['bold'] and it['sz'] >= 11.5 and it['x0'] > 60 and toc and 'lv' in toc[-1] and cur is None or (it['bold'] and it['sz'] >= 11.5 and it['x0'] > 60 and toc and 'lv' in toc[-1]):
                # continuation of a wrapped TITOLO/CAPO heading
                toc[-1]['t'] += ' ' + text
                path[toc[-1]['lv']] = toc[-1]['t']
                continue
        else:
            if it['sz'] >= 15 and it['bold'] and re.match(r'^ALLEGATO', text):
                flush(); end_aux()
                n = re.sub(r'^ALLEGATO\s*', '', text).strip()
                n = re.sub(r'\s*\d+$', '', n)  # footnote digit
                n = n.upper().replace('-BIS', '-bis').replace('-TER', '-ter')
                cur = {'n': n, 't': '', 'b': [], 'pg': it['pg'], 'img': []}
                units.append(cur); toc.append({'al': n})
                continue
            if cur is not None and it['sz'] >= 11.5 and it['bold'] and not cur['b'] and para is None:
                cur['t'] = (cur['t'] + ' ' + text).strip()
                continue
        if cur is None:
            continue
        if sec == 'D' and not cur['b'] and para is None and it['bold'] and it['x0'] > 60 and it['sz'] >= 9.5 and not RE_COMMA.match(text):
            cur['t'] = (cur['t'] + ' ' + text).strip(); continue
        if re.fullmatch(r'\d{1,3}', text) and it['sz'] <= 8.6:
            continue
        # ----- aux (size 8 annotation blocks)
        if it['sz'] <= 8.6 and (sec == 'D' or AUXLAB.match(text) or aux is not None):
            flush()
            if AUXLAB.match(text) and it['x0'] < 46:
                aux = {'k': 'aux', 'lab': text.rstrip(':').strip(), 'i': []}
                cur['b'].append(aux); continue
            if aux is None:
                aux = {'k': 'aux', 'lab': '', 'i': []}; cur['b'].append(aux)
            if text.startswith('•') or not aux['i'] or (aux['lab'].startswith('Richiami') and False):
                r = norm(runs)
                if r: r[0][0] = r[0][0].lstrip('• ').lstrip()
                aux['i'].append(r)
            else:
                aux['i'][-1] = norm(join_runs(aux['i'][-1], runs))
            continue
        end_aux()
        # ----- annex subheadings (bold, centered-ish, not a numbered point)
        if sec == 'A' and it['bold'] and (it['x0'] > 70 or len(text) < 200) and it['sz'] >= 9.5:
            flush()
            if cur['b'] and cur['b'][-1]['k'] == 'h' and not gap_seen and not RE_PUNTO.match(text):
                cur['b'][-1]['r'] = norm(join_runs(cur['b'][-1]['r'], runs))
            else:
                hb = {'k': 'h', 'r': norm(runs), 'pg': it['pg']}
                mp = RE_PUNTO.match(text) or RE_COMMA.match(text)
                if mp: hb['id'] = 'p' + mp.group(1)
                cur['b'].append(hb)
            gap_seen = False
            continue
        starts = RE_COMMA.match(text) or RE_LETT.match(text) or RE_NUM.match(text) or RE_BUL.match(text) or RE_PUNTO.match(text)
        if para is None and not starts and it['pg'] != lastline_pg and cur['b'] and cur['b'][-1]['k'] == 'p' and cur['b'][-1].get('pg') == lastline_pg:
            prevt = runs_text(cur['b'][-1]['r']).rstrip()
            if prevt and (prevt[-1] not in '.;:!?' or text[:1].islower()):
                para = cur['b'].pop()
                para['r'] = join_runs(para['r'], runs)
                lastline_pg = it['pg']; gap_seen = False
                continue
        lastline_pg = it['pg']
        if para is None or (starts and it['x0'] < 90):
            flush()
            para = {'k': 'p', 'r': runs, 'x0': it['x0'], 'pg': it['pg']}
        else:
            para['r'] = join_runs(para['r'], runs)
        gap_seen = False
    flush()
    if sec == 'A':
        last = None
        for p in S:
            if p['sec'] != 'A': continue
            u = pgend.get(p['pg'], last); last = u
            if p['images'] and u is not None:
                pos = len(u['b'])
                for i, bl in enumerate(u['b']):
                    if bl.get('pg', 0) > p['pg']: pos = i; break
                u['b'].insert(pos, {'k': 'img', 'pg': p['pg']})
    return units, toc

arts, dtoc = assemble('D')
alls, atoc = assemble('A')

# ---------------- ids for commi / lettere / punti ----------------
def assign_ids(units, sec):
    for u in units:
        comma = None
        xs = sorted(set(round(b['x0']) for b in u['b'] if b['k'] == 'p'))
        scope = ''; nscope = 0; deep = False
        for b in u['b']:
            if sec == 'A' and b['k'] == 'h':
                ht = runs_text(b['r']).strip()
                ms = re.match(r'^(?:PARTE|Parte)\s+([IVX]+)\b', ht) or re.match(r'^Allegato\s+([IVXL]+\.\d+)', ht)
                if ms:
                    nscope += 1
                    scope = '' if (nscope == 1 and ht.upper().startswith('PARTE')) else ms.group(1) + '-'
                if b.get('id'): b['id'] = 'p' + scope + b['id'][1:]
                deep = False
                continue
            if b['k'] != 'p': continue
            t = runs_text(b['r'])
            if sec == 'D':
                m = RE_COMMA.match(t)
                if m and b['x0'] < 47:
                    comma = m.group(1); b['id'] = 'c' + comma; b['lv'] = 0; continue
                m = RE_LETT.match(t)
                if m:
                    b['id'] = ('c' + comma + '-' if comma else '') + m.group(1).replace(' ', '-'); b['lv'] = 1; continue
                m = RE_PUNTO.match(t)
                if m and b['x0'] < 47:
                    b['id'] = 'c' + m.group(1); b['lv'] = 0; continue
                m = RE_NUM.match(t)
                if m:
                    b['lv'] = 2; continue
                b['lv'] = 0 if b['x0'] < 47 else 1
            else:
                m = RE_PUNTO.match(t)
                if m:
                    b['id'] = 'p' + scope + m.group(1); b['lv'] = 0
                    deep = m.group(1).count('.') >= 2
                else:
                    m = RE_COMMA.match(t)
                    if m and b['x0'] < 47 and deep: b['lv'] = 1       # "1.", "2." list inside a point such as 5.6.1
                    elif m and b['x0'] < 47: b['id'] = 'p' + scope + m.group(1); b['lv'] = 0
                    else:
                        b['lv'] = 0 if b['x0'] < 47 else 1
        for b in u['b']:
            b.pop('x0', None)
        if sec == 'A': dedupe_ids(u)

def dedupe_ids(u):
    # numbering that restarts inside an annex (e.g. All. XIII: two sets of prescriptions; All. XXI: two courses)
    # gets a section prefix 'S2-', 'S3-'...; an isolated repeated sub-point gets a '-2' suffix.
    seen = set(); pre = ''; nsec = 1
    for b in u['b']:
        i = b.get('id')
        if not i: continue
        if pre: i = 'p' + pre + i[1:]
        if i in seen:
            if '.' not in i[1:].split('-')[-1] and not pre.startswith('S' + str(nsec + 1)):   # top-level restart
                nsec += 1; pre = 'S%d-' % nsec; i = 'p' + pre + b['id'][1:]
            n = 2
            while i in seen: i = b['id'] + '-' + str(n) if not pre else 'p' + pre + b['id'][1:] + '-' + str(n); n += 1
        b['id'] = i; seen.add(i)

assign_ids(arts, 'D'); assign_ids(alls, 'A')

# ---------------- sanctions index ----------------
sanz = []
RE_REF = re.compile(r'^(Art\.\s*[^:]+?|ALL\.\s*[^:]+?)\s*:')
for a in arts:
    # drop stray entries made only of a footnote number (e.g. art. 137: "229")
    for b in a['b']:
        if b['k'] == 'box': b['e'] = [e for e in b['e'] if not re.fullmatch(r'\s*\d{1,3}\s*', ' '.join(runs_text(l) for l in e['l']))]
    a['b'] = [b for b in a['b'] if b['k'] != 'box' or b['e']]
    for b in a['b']:
        if b['k'] != 'box': continue
        b.pop('key', None); b.pop('lastpg', None); b.pop('open', None)
        for e in b['e']:
            if not e['l']: continue
            first = runs_text(e['l'][0])
            m = RE_REF.match(first)
            e['ref'] = m.group(1).strip() if m else ''
            full = ' '.join(runs_text(l) for l in e['l'])
            e['am'] = amounts(full)
            e['lam'] = [amounts(runs_text(l)) for l in e['l']]
            # where the sanctioned article is (from the ref)
            mm = re.match(r'Art\.\s*(\d+' + SUF + r')', e['ref'])
            sanz.append({'art': a['n'], 'ref': e['ref'], 'dest': b['dest'], 'kind': b['kind'],
                         'tgt': mm.group(1) if mm else a['n']})

# footnote refs used per unit
def used_notes(u):
    s = []
    def scan(runs):
        for t, f in runs:
            if 's' in f:
                for n in re.findall(r'\d+', t): s.append(n)
    for b in u['b']:
        if b['k'] in ('p', 'h'): scan(b['r'])
        elif b['k'] == 'box':
            for e in b['e']:
                for l in e['l']: scan(l)
            scan([[b['dest'], 's']] if False else [])
    return s

out = {
    'meta': {'src': EDITION,
             'auth': 'G. Amato - F. Di Fiore', 'lic': 'CC BY-SA 4.0', 'url': 'http://www.8108amatodifiore.it'},
    'toc': dtoc, 'arts': arts, 'alls': alls,
}
def attach_notes(units, sec):
    for u in units:
        refs = used_notes(u)
        pgs = [bl.get('pg') for bl in u['b'] if bl.get('pg')] or [u['pg']]
        lo, hi = u['pg'], max(pgs)
        u['notes'] = {}
        for n in refs:
            cands = [x for x in NOTES if x['sec'] == sec and x['n'] == n and lo <= x['pg'] <= hi + 1]
            pass
            if cands:
                u['notes'][n] = sorted(cands, key=lambda x: abs(x['pg'] - lo))[0]['r']
attach_notes(arts, 'D'); attach_notes(alls, 'A')
import os
out['meta']['pg'] = {f.split('.')[0]: f.split('.')[1] for f in os.listdir('pg')}
json.dump(out, open('data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('arts', len(arts), 'alls', len(alls), 'notes', len(NOTES), 'sanz', len(sanz))
print([a['n'] for a in alls])
c = collections.Counter(s['dest'] for s in sanz); print(c.most_common(12))

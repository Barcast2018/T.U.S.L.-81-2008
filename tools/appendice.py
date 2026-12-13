# Estrae circolari, lettere circolari e interpelli dall'appendice del PDF e li collega agli articoli.
# Uso (dalla radice del repository, con il PDF in tu.pdf): python3 tools/appendice.py tu.pdf
# Produce appidx.json (indice leggero) e appdoc.json (testi).
import sys, re, json, collections
import pdfplumber

PDF = sys.argv[1] if len(sys.argv) > 1 else 'tu.pdf'
# intervalli di pagine (1-based) dell'edizione 'Ottobre 2026'; per una nuova edizione aggiornarli
SEZ = [('C', 'Circolare', 899, 1048), ('L', 'Lettera circolare', 1049, 1157), ('I', 'Interpello', 1159, 1273)]
TITLE = re.compile(r'^(Circolare|CIRCOLARE|Lettera [Cc]ircolare|LETTERA CIRCOLARE|INTERPELLO|Interpello|Nota del|NOTA DEL)\b.*(\d{1,2}/\d{1,2}/\d{4}|n\.\s*\d)')

def lines_of(pg):
    chars = [c for c in pg.chars if 52 <= c['top'] < 786]
    rows = collections.defaultdict(list)
    for c in chars: rows[round(c['top'] / 2.5)].append(c)
    out = []
    for k in sorted(rows):
        cs = sorted(rows[k], key=lambda c: c['x0'])
        txt = ''; last = None
        for c in cs:
            if last is not None and c['x0'] - last > c['size'] * 0.25 and not txt.endswith(' '): txt += ' '
            txt += c['text']; last = c['x1']
        txt = re.sub(r'\s+', ' ', txt).strip()
        if not txt: continue
        big = max(cs, key=lambda c: c['size'])
        bold = sum(1 for c in cs if 'Bold' in c['fontname']) > len(cs) * 0.6
        out.append({'t': txt, 'sz': round(big['size'], 1), 'b': bold, 'top': cs[0]['top'], 'x0': cs[0]['x0']})
    return out

def fix(s):
    s = s.replace(' ’ ', '’').replace('’ ', '’').replace(' ’', '’').replace('“ ', '“').replace(' ”', '”')
    return re.sub(r'\s+', ' ', s).strip()

pdf = pdfplumber.open(PDF)
docs = []
for code, label, a, b in SEZ:
    cur = None
    for pn in range(a, b + 1):
        for ln in lines_of(pdf.pages[pn - 1]):
            t = ln['t']
            if ln['sz'] >= 11.5 and ln['b'] and TITLE.match(t) and not t.lower().startswith('oggetto'):
                # nuovo documento; righe in grassetto maiuscolo appena prima (intestazione ufficio) vanno al nuovo
                carry = []
                if cur:
                    while cur['L'] and cur['L'][-1]['b'] and cur['L'][-1]['t'].isupper(): carry.insert(0, cur['L'].pop())
                cur = {'s': code, 'pg': pn, 'pe': pn, 'T': [t], 'O': [], 'L': carry, 'mode': 'T'}
                docs.append(cur); continue
            if cur is None: continue
            cur['pe'] = pn
            if cur['mode'] in ('T', 'O') and not cur['L'] and re.match(r'^oggetto\s*:', t, re.I):
                cur['mode'] = 'O'; cur['O'].append(t); cur['otop'] = (pn, ln['top']); continue
            if cur['mode'] == 'T' and ln['b'] and ln['sz'] >= 11.5:
                cur['T'].append(t); continue
            if cur['mode'] == 'O' and not re.search(r'[.;:]$', cur['O'][-1]) and cur['otop'][0] == pn and ln['top'] - cur['otop'][1] < 18:
                cur['O'].append(t); cur['otop'] = (pn, ln['top']); continue     # l'oggetto prosegue
            cur['mode'] = 'B'
            cur['L'].append(ln)

out = []
for d in docs:
    title = fix(' '.join(d['T']))
    ogg = fix(re.sub(r'^Oggetto\s*:\s*', '', ' '.join(d['O']), flags=re.I))
    m = re.search(r'\s*Oggetto\s*:\s*', title, re.I)
    if m and not ogg: title, ogg = title[:m.start()].strip(), title[m.end():].strip()
    # paragrafi: nuova riga che inizia dopo una riga terminata da . : ; oppure con elenco puntato/numerato
    paras = []; prev = None
    for ln in d['L']:
        t = ln['t']
        newp = prev is None or re.search(r'[.:;!?”"]$', prev['t']) and re.match(r'^[A-ZÀ-Ù0-9•\-–“"(]', t) or re.match(r'^([•\-–]|\d+[.)]\s|[a-z][)]\s)', t) or (prev and ln['top'] - prev['top'] > 22 and ln['top'] > prev['top'])
        if newp or not paras: paras.append(t)
        else: paras[-1] = paras[-1][:-1] + t if paras[-1].endswith('-') and not paras[-1].endswith(' -') else paras[-1] + ' ' + t
        prev = ln
    paras = [fix(p) for p in paras if fix(p)]
    m = re.match(r'^(?:INTERPELLO|Interpello)\s+N\.?\s*(\d+)\s*/\s*(\d{4})', title, re.I) or re.match(r'^Circolare\s+n\.?\s*(\d+)\s*/\s*(\d{4})', title, re.I)
    dm = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', title)
    did = d['s'] + (m.group(2) + '-' + m.group(1) if m else (dm.group(3) + dm.group(2).zfill(2) + dm.group(1).zfill(2) if dm else str(d['pg'])))
    out.append({'id': did, 's': d['s'], 't': title, 'o': ogg, 'pg': d['pg'], 'pe': d['pe'], 'p': paras})
# id unici
seen = collections.Counter()
for o in out:
    seen[o['id']] += 1
    if seen[o['id']] > 1: o['id'] += '-' + str(seen[o['id']])

# riferimenti al D.Lgs. 81/2008 (articoli, commi, allegati) nel titolo e nell'oggetto; se assenti, nel primo paragrafo
ROM = r'(?:[IVXL]+|3A|3B)'
EXT = re.compile(r'^\W{0,3}(?:del|della|dello|dal)?\s*(?:d\.?\s*p\.?\s*r|decreto(?! legislativo 9 aprile 2008| legislativo n\.? ?81)|legge|l\.\s*\d|c\.\s*c|c\.\s*p|codice|dm|d\.\s*m|d\.\s*lgs\.?\s*(?:n\.\s*)?(?!81)\d|regolamento|direttiva)', re.I)
def refs(text):
    arts, alls = [], []
    for m in re.finditer(r'\b(?:art(?:t)?\.|articol[oi])\s*((?:\d+(?:[\s-]*(?:bis|ter|quater|quinquies|sexies|septies|octies))?(?:\s*(?:,|e|ed)\s*(?=\d))?)+)', text, re.I):
        tail = text[m.end():m.end() + 70]
        tail2 = re.sub(r'^[^a-zA-Z]*(?:comm[ai]|co\.)\s*[\d\s,e-]+(?:lett(?:era|ere|\.)\s*[a-z\-bis ,e)]+)?', '', tail, flags=re.I)
        if EXT.search(tail2) or EXT.search(tail): continue
        for n in re.findall(r'\d+(?:[\s-]*(?:bis|ter|quater|quinquies|sexies|septies|octies))?', m.group(1), re.I):
            arts.append(re.sub(r'[\s-]+', '-', n.lower()))
    for m in re.finditer(r'\ballegat[oi]\s+(' + ROM + r')\b', text, re.I):
        if EXT.search(text[m.end():m.end() + 50]): continue
        alls.append(m.group(1).upper())
    return arts, alls
def refs_doc(o):
    a, l = refs(o['t'] + ' ' + o['o'])
    if o['s'] == 'I': a = [x for x in a if x != '12']      # l'art. 12 è la norma sull'interpello, non l'oggetto del quesito
    if not a and not l and o['p']:
        a, l = refs(' '.join(o['p'][:4])[:1500])
        if o['s'] == 'I': a = [x for x in a if x != '12']
    if not a and not l:                                   # ultimo tentativo: argomento del titolo/oggetto
        txt = (o['t'] + ' ' + o['o']).lower()
        for kw, arts in TEMI:
            if re.search(kw, txt): a += arts
    return a, l
# corrispondenze argomento -> articoli, usate solo se il documento non cita articoli
TEMI = [(r'\bprepost', ['19']), (r'medico competente', ['25']), (r'rappresentant\w* dei lavoratori per la sicurezza|\brls\b', ['47']),
        (r'responsabile del servizio di prevenzione|\brspp\b|servizio di prevenzione e protezione', ['31']), (r'primo soccorso', ['45']),
        (r'formazion', ['37']), (r'valutazione dei rischi|\bdvr\b|stress lavoro', ['28']), (r'sorveglianza sanitaria', ['41']),
        (r'ponteggi', ['131']), (r'verifiche periodiche', ['71']), (r'dispositiv\w* di protezione individuale|\bdpi\b', ['74']),
        (r'lavoro a domicilio|lavoratori a domicilio', ['3']), (r'impres\w* familiar', ['21']), (r'cantier', ['88']),
        (r'amianto', ['246']), (r'rumore', ['190']), (r'videoterminal', ['173']), (r'movimentazione manuale', ['168']),
        (r'sospensione', ['14']), (r'ambienti confinati|sospetti di inquinamento', ['66']), (r'carrelli|macchine agricole|trattori|attrezzature', ['71'])]
for o in out:
    a, l = refs_doc(o)
    o['a'] = sorted(set(a), key=lambda x: (int(re.match(r'\d+', x).group()), x)); o['l'] = sorted(set(l))

idx = [[o['id'], o['s'], o['t'], o['o'], o['a'], o['l'], o['pg']] for o in out]
json.dump({'v': 1, 'd': idx}, open('appidx.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump({o['id']: o['p'] for o in out}, open('appdoc.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'documenti;', collections.Counter(o['s'] for o in out), '; senza riferimenti:', sum(1 for o in out if not o['a'] and not o['l']))

# Estrae le circolari INL (raccolta personale, PDF dal sito ispettorato.gov.it) -> righe per appidx/appdoc
import re, sys, json, os, glob, collections, pdfplumber
SRC = sys.argv[1]
def fix(s):
    s = s.replace('­', '').replace(' ’ ', '’').replace('’ ', '’').replace(' ’', '’').replace('“ ', '“').replace(' ”', '”')
    return re.sub(r'\s+', ' ', s).strip()
FOOT = re.compile(r'(ispettorato nazionale del lavoro\s*$|^ispettorato nazionale del lavoro\s+(piazza|via)|via fornovo|piazza della repubblica|00192 roma|00185 roma|^tel\.?\s*\d|www\.ispettorato|^pag\.?\s*\d+\s*(di\s*\d+)?$|^\d+\s*$|^-\s*\d+\s*-$|registrazioni n\.|^inl\.inl\.circolari|^inlavoro\.inl|documento firmato digitalmente|^firmato digitalmente|^firmato da|^_{5,}$)', re.I)
def page_lines(p):
    W = p.width
    ws = p.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=['size', 'fontname'])
    rows = []
    for w in sorted(ws, key=lambda w: (round(w['top']), w['x0'])):
        if rows and abs(rows[-1]['top'] - w['top']) < 3: rows[-1]['w'].append(w)
        else: rows.append({'top': w['top'], 'w': [w]})
    out = []
    for r in rows:
        r['w'].sort(key=lambda w: w['x0'])
        t = ' '.join(w['text'] for w in r['w'])
        bold = sum(1 for w in r['w'] if 'Bold' in w['fontname']) > len(r['w']) * 0.6
        out.append({'t': t, 'top': r['top'], 'x0': r['w'][0]['x0'], 'x1': r['w'][-1]['x1'], 'b': bold, 'sz': max(w['size'] for w in r['w']), 'H': p.height, 'W': W})
    return out
docs = []
for f in sorted(glob.glob(os.path.join(SRC, '*', '*.pdf'))):
    pdf = pdfplumber.open(f)
    L = []
    for pi, p in enumerate(pdf.pages):
        for ln in page_lines(p):
            if ln['top'] > ln['H'] * 0.9 or FOOT.search(ln['t'].strip()): continue
            ln['pg'] = pi; L.append(ln)
    head = ' '.join(l['t'] for l in L[:40])
    # inizio testo: riga "Oggetto"
    oi = next((i for i, l in enumerate(L) if re.match(r'^\s*oggetto\s*:', l['t'], re.I)), None)
    docs.append({'f': f, 'L': L, 'oi': oi, 'head': head, 'np': len(pdf.pages)})
json.dump([{'f': d['f'], 'oi': d['oi'], 'head': d['head'][:600]} for d in docs], open('/home/claude/inl/heads.json', 'w'), ensure_ascii=False, indent=0)
import pickle; pickle.dump(docs, open('/home/claude/inl/docs.pkl', 'wb'))
print(len(docs), 'senza oggetto:', [os.path.basename(d['f']) for d in docs if d['oi'] is None])

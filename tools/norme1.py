# Appendice normativa del testo coordinato (ed. ottobre 2026): righe con stile, pagine PDF 537-898 e 1275-1514
import pdfplumber, pickle, sys
PDF = '/home/claude/tu/tu.pdf'
RANGES = [(537, 898, 'A'), (1275, 1514, 'C')]
out = []
with pdfplumber.open(PDF) as pdf:
    for a, b, sec in RANGES:
        for pn in range(a, b + 1):
            p = pdf.pages[pn - 1]
            ws = p.extract_words(extra_attrs=['size', 'fontname'], keep_blank_chars=False)
            rows = []
            for w in sorted(ws, key=lambda w: (round(w['top']), w['x0'])):
                if rows and abs(rows[-1]['top'] - w['top']) < 2.5: rows[-1]['w'].append(w)
                else: rows.append({'top': w['top'], 'w': [w]})
            for r in rows:
                r['w'].sort(key=lambda w: w['x0'])
                fn = [w['fontname'] for w in r['w']]
                out.append({'pg': pn, 'sec': sec, 'top': r['top'], 'x0': r['w'][0]['x0'], 'x1': r['w'][-1]['x1'],
                            'sz': round(max(w['size'] for w in r['w']), 1), 'b': sum('Bold' in f for f in fn) > len(fn) * .6,
                            'i': sum('Italic' in f for f in fn) > len(fn) * .6, 't': ' '.join(w['text'] for w in r['w'])})
            if pn % 50 == 0: print(pn, file=sys.stderr)
pickle.dump(out, open('/home/claude/norme/lines.pkl', 'wb'))
print(len(out))

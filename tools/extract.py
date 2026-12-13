# Stage 1: per-page extraction to an intermediate stream (lines, tables, boxes, footnotes)
import pdfplumber, json, sys, collections, re

PDF = 'tu.pdf'
HL = {(1.0, 0.6, 0.8): 'p', (1.0, 0.8, 0.6): 'm', (1.0, 1.0, 0.0): 'y'}
LINKCOL = (0.0, 0.0, 1.0)

def col(c):
    if c is None: return None
    if isinstance(c, (int, float)): return (float(c),)
    return tuple(round(float(x), 3) for x in c)

def inside(cx, cy, r, pad=0.5):
    return r[0]-pad <= cx <= r[2]+pad and r[1]-pad <= cy <= r[3]+pad

def page_items(pg, pn, section):
    W = pg.width
    hl = []; boxes = []; seps = []
    for r in pg.rects:
        c = col(r.get('non_stroking_color'))
        w = r['x1']-r['x0']; h = r['bottom']-r['top']
        if c in HL and w > 2 and h > 3:
            hl.append((r['x0'], r['top'], r['x1'], r['bottom'], HL[c]))
        elif c in ((0.8,), (0.902,)) and r['x0'] < 46 and 18 < w < 33 and h > 8 and section == 'D':
            boxes.append([r['x0'], r['top'], r['x1'], r['bottom']])
        elif c == (0.0,) and h < 1.5 and 80 < w < 220 and r['x0'] < 50 and r['top'] > 300:
            seps.append(r['top'])
    # merge overlapping box label rects
    boxes.sort(key=lambda b: b[1])
    mb = []
    for b in boxes:
        if mb and b[1] <= mb[-1][3]+1: mb[-1][3] = max(mb[-1][3], b[3])
        else: mb.append(b)
    boxes = mb
    footsep = min(seps) if seps else 9999
    # tables (annex mainly; also decree tables not overlapping boxes)
    tables = []
    try:
        def keep(o):
            if o.get('object_type') == 'rect':
                c = col(o.get('non_stroking_color'))
                w = o['x1']-o['x0']; h = o['bottom']-o['top']
                if c in HL: return False
                if w > 3 and h > 3 and o.get('fill') and not o.get('stroke'):
                    return False
            return True
        fpg = pg.filter(keep)
        for t in fpg.find_tables({"vertical_strategy": "lines", "horizontal_strategy": "lines"}):
            x0, y0, x1, y1 = t.bbox
            if y1-y0 < 12 or x1-x0 < 60: continue
            if any(not (y1 < b[1]-2 or y0 > b[3]+2) for b in boxes): continue
            if y0 < 52 or y0 > footsep: continue
            rows = []
            for row in t.rows:
                cells = []
                for cell in row.cells:
                    if cell is None: cells.append(None); continue
                    cc = [ch for ch in pg.chars if inside((ch['x0']+ch['x1'])/2, (ch['top']+ch['bottom'])/2, cell, 0)]
                    txt = chars_to_text(cc)
                    hc = collections.Counter()
                    for ch in cc:
                        cx = (ch['x0']+ch['x1'])/2; cy = (ch['top']+ch['bottom'])/2
                        for h in hl:
                            if inside(cx, cy, h): hc[h[4]] += 1; break
                    k = hc.most_common(1)[0][0] if hc and sum(hc.values()) > len(txt.replace(' ', ''))*0.4 else ''
                    cells.append([txt, k])
                rows.append(cells)
            # sanction boxes drawn as tables: first cell = rotated label
            fc = rows[0][0][0] if rows and rows[0] and rows[0][0] else ''
            letters = ''.join(sorted(re.sub(r'[^a-z]', '', fc.lower())))
            if section == 'D' and letters in (''.join(sorted('sanzionipenali')), ''.join(sorted('sanzioniamministrative'))):
                c0 = t.rows[0].cells[0]
                boxes.append([x0, y0, x1, y1, 'TAB', c0[2] if c0 else 75])
                continue
            # skip "tables" that are really single highlighted paragraphs (1 cell)
            ncell = sum(1 for r_ in rows for c_ in r_ if c_ is not None)
            if ncell <= 1: continue
            tables.append({'bbox': [x0, y0, x1, y1], 'rows': rows})
    except Exception as e:
        print('table err', pn, e, file=sys.stderr)
    # chars
    items = []
    lines = []
    # running header of the annexes can span several 8pt uppercase lines below y=52 (e.g. Allegato V)
    hdr = {}
    for ch in pg.chars:
        if 52 <= ch['top'] < 76 and abs(ch['size'] - 8) < 0.4: hdr.setdefault(round(ch['top']), []).append(ch)
    drop = set()
    for k, cs in hdr.items():
        t = ''.join(c['text'] for c in sorted(cs, key=lambda c: c['x0']))
        if t.strip() and t == t.upper(): drop.update(id(c) for c in cs)
    for ch in pg.chars:
        if id(ch) in drop: continue
        top = ch['top']
        if top < 52 or top > 786: continue
        cx = (ch['x0']+ch['x1'])/2; cy = (ch['top']+ch['bottom'])/2
        if any(inside(cx, cy, t['bbox'], 0) for t in tables): continue
        lines.append(ch)
    # group into lines by baseline; small (superscript) chars attached afterwards
    big = sorted([c for c in lines if c['size'] >= 7 or not c['text'].strip()], key=lambda c: c['bottom'])
    small = [c for c in lines if c['size'] < 7 and c['text'].strip()]
    groups = []
    for ch in big:
        if groups and abs(groups[-1]['b'] - ch['bottom']) <= 2.6:
            groups[-1]['c'].append(ch); groups[-1]['top'] = min(groups[-1]['top'], ch['top'])
        else:
            groups.append({'b': ch['bottom'], 'top': ch['top'], 'c': [ch]})
    for ch in small:
        best = None
        for g in groups:
            if g['top'] - 4 <= ch['top'] and ch['bottom'] <= g['b'] + 1.5:
                if best is None or abs(g['b']-ch['bottom']) < abs(best['b']-ch['bottom']): best = g
        if best is not None: best['c'].append(ch)
        else: groups.append({'b': ch['bottom'], 'top': ch['top'], 'c': [ch]})
    groups.sort(key=lambda g: g['b'])
    for g in groups:
        cs = sorted(g['c'], key=lambda c: c['x0'])
        sizes = collections.Counter(round(c['size'], 1) for c in cs if c['text'].strip())
        if not sizes:
            items.append({'k': 'gap', 'top': g['top'], 'pg': pn}); continue
        msz = sizes.most_common(1)[0][0]
        top = min(c['top'] for c in cs)
        cy = (top+g['b'])/2
        zone = 'body'
        if top >= footsep - 1: zone = 'foot'
        box = None
        for bi, b in enumerate(boxes):
            if b[1]-2 <= cy <= b[3]+2: box = bi
        if box is not None:
            # separate label chars (x< 69) from content
            bb = boxes[box]
            if len(bb) > 4 and bb[4] == 'TAB':
                lab = [c for c in cs if c['x1'] <= bb[5] + 1]
                cs = [c for c in cs if c['x1'] > bb[5] + 1]
            else:
                lab = [c for c in cs if c['x0'] < 72 and c['size'] < 6.5]
                cs = [c for c in cs if not (c['x0'] < 72 and c['size'] < 6.5) and c['x0'] > 60]
            if lab: boxes[box].append('L:' + ''.join(c['text'] for c in lab))
            if not cs: continue
            zone = 'box'
        runs = []
        prev = None
        for c in cs:
            t = c['text']
            ccx = (c['x0']+c['x1'])/2; ccy = (c['top']+c['bottom'])/2
            f = ''
            for h in hl:
                if inside(ccx, ccy, h): f += h[4]; break
            if col(c.get('non_stroking_color')) == LINKCOL: f += 'l'
            fn = c['fontname']
            if 'Bold' in fn: f += 'b'
            if c['size'] < msz*0.75 and t.strip() and zone != 'foot':
                f += 's'  # superscript (footnote ref)
            if zone == 'foot' and c['size'] < 6.5 and t.strip().isdigit(): f += 's'
            if prev is not None and t != ' ' and prev['text'] != ' ' and c['x0'] - prev['x1'] > c['size']*0.22:
                runs.append([' ', runs[-1][1] if runs else ''])
            if runs and runs[-1][1] == f: runs[-1][0] += t
            else: runs.append([t, f])
            prev = c
        text = ''.join(r[0] for r in runs)
        if not text.strip():
            items.append({'k': 'gap', 'top': top, 'pg': pn}); continue
        items.append({'k': 'line', 'zone': zone, 'box': box, 'top': round(top, 1), 'x0': round(cs[0]['x0'], 1),
                      'x1': round(cs[-1]['x1'], 1), 'sz': msz, 'runs': runs, 'pg': pn,
                      'bold': sum(1 for c in cs if 'Bold' in c['fontname']) > 0.6*len(cs)})
    for t in tables:
        items.append({'k': 'table', 'top': t['bbox'][1], 'rows': t['rows'], 'pg': pn})
    items.sort(key=lambda i: i['top'])
    # box metadata
    binfo = []
    for b in boxes:
        lab = ''.join(x[2:] for x in b[4:] if isinstance(x, str) and x.startswith('L:'))
        binfo.append({'top': b[1], 'bottom': b[3], 'label': lab})
    return items, binfo

def chars_to_text(cs):
    cs = sorted(cs, key=lambda c: (round(c['bottom']/3), c['x0']))
    out = ''; prev = None
    for c in cs:
        if prev is not None:
            if abs(c['bottom']-prev['bottom']) > 3: out += ' '
            elif c['text'] != ' ' and prev['text'] != ' ' and c['x0']-prev['x1'] > c['size']*0.22: out += ' '
        out += c['text']; prev = c
    return re.sub(r'\s+', ' ', out).strip()

def chars_to_text_proxy(): pass

if __name__ == '__main__':
    pdf = pdfplumber.open(PDF)
    out = []
    # PDF page ranges (1-based) of the decree text and of the annexes in the 'Ottobre 2026' edition.
    # For a new edition update them: first page of 'TITOLO I' and last page of art. 306; first page of ALLEGATO I and last of ALLEGATO LI.
    rng = [('D', 85, 288), ('A', 310, 494)]
    for sec, a, b in rng:
        for pn in range(a, b+1):
            pg = pdf.pages[pn-1]
            items, binfo = page_items(pg, pn, sec)
            out.append({'sec': sec, 'pg': pn, 'items': items, 'boxes': binfo,
                        'images': len(pg.images)})
            pg.flush_cache()
            if pn % 25 == 0: print(pn, file=sys.stderr)
    json.dump(out, open('stage1.json', 'w'), ensure_ascii=False)

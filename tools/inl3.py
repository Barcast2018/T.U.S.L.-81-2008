# Terza fase: unisce le circolari INL a appidx.json / appdoc.json e copia i PDF originali in circ/<anno>/
import pickle, json, shutil, os, re
out = pickle.load(open('/home/claude/inl/out.pkl', 'rb'))
idx = json.load(open('appidx.json')); doc = json.load(open('appdoc.json'))
rows = [r[:7] for r in idx['d'] if r[1] in 'CLI' and not r[0].startswith('N')]
for k in list(doc):
    if k.startswith('N'): del doc[k]
byid = {r[0]: r for r in rows}
# doppioni: stessa circolare già presente (in estratto) nell'appendice del testo coordinato
DUP = {'C2018-1': 'N2018-1', 'C2021-3': 'N2021-3', 'C2021-4': 'N2021-4', 'C2022-1': 'N2022-1', 'C2024-4': 'N2024-4', 'C2026-1': 'N2026-1', 'L20190205': 'N20190205'}
ATT = {'N2024-4': [{'t': 'Modello di autocertificazione per la patente a crediti (Word)', 'f': 'circ/2024/Autocertificazione-requisiti-Patente.docx', 'src': '2024/Autoceritifcazione-requisiti-Patente.docx'}]}
SRC = '/mnt/user-data/uploads/CIRCOLARI INL/'
for o in out:
    a, l = o['a'], o['l']
    for ak, nk in DUP.items():
        if nk == o['id'] and ak in byid:
            a = sorted(set(a) | set(byid[ak][4]), key=lambda x: (int(re.match(r'\d+', x).group()), x)); l = sorted(set(l) | set(byid[ak][5]))
    x = {'y': o['y'], 'src': 'INL', 'pdf': o['pdf']}
    if o['id'] in ATT: x['att'] = [{'t': t['t'], 'f': t['f']} for t in ATT[o['id']]]
    rows.append([o['id'], o['s'], o['t'], o['o'], a, l, None, x])
    doc[o['id']] = o['p']
    os.makedirs(os.path.dirname(o['pdf']), exist_ok=True); shutil.copyfile(o['f'], o['pdf'])
for k, lst in ATT.items():
    for t in lst: shutil.copyfile(SRC + t['src'], t['f'])
for r in rows:
    if r[0] in DUP: r[:] = r[:7] + [{'dup': DUP[r[0]]}]
_D = json.load(open('data.json')); _A = {x['n'] for x in _D['arts']}; _L = {x['n'] for x in _D['alls']}
for r in rows: r[4] = [x for x in r[4] if x in _A]; r[5] = [x for x in r[5] if x in _L]   # solo articoli/allegati esistenti
json.dump({'v': 2, 'd': rows}, open('appidx.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(doc, open('appdoc.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'documenti;', sum(1 for r in rows if r[0].startswith('N')), 'INL')

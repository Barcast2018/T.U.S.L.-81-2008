# Nomi brevi, id leggibili e parole chiave per gli atti dell'appendice normativa (ordine = ordine nel PDF)
import json, re
d = json.load(open('norme.json'))
M = [  # (id, sigla, nome breve, parole chiave)
 ('dpr-90-2010', 'D.P.R. 15/3/2010, n. 90', 'Ordinamento militare – sicurezza sul lavoro (artt. 244-271)', 'forze armate difesa militari'),
 ('di-19-2011', 'D.I. 24/1/2011, n. 19', 'Primo soccorso in ambito ferroviario', 'pronto soccorso ferrovie treni 388'),
 ('di-4-2-2011', 'D.I. 4/2/2011', 'Lavori sotto tensione – autorizzazioni (art. 82)', 'elettrici tensione PES PAV PEI'),
 ('di-11-4-2011', 'D.I. 11/4/2011', 'Verifiche periodiche delle attrezzature (All. VII)', 'verifiche periodiche gru PLE apparecchi sollevamento pressione inail'),
 ('di-13-4-2011', 'D.I. 13/4/2011', 'Volontari della protezione civile (art. 3, c. 3-bis)', 'volontariato protezione civile'),
 ('acc-21-12-2011-dl', 'Accordo 21/12/2011 n. 223/CSR', 'Formazione del datore di lavoro RSPP (art. 34)', 'datore di lavoro rspp formazione'),
 ('acc-21-12-2011-lav', 'Accordo 21/12/2011 n. 221/CSR', 'Formazione di lavoratori, preposti e dirigenti (art. 37)', 'formazione lavoratori preposti dirigenti'),
 ('dpcm-231-2011', 'D.P.C.M. 28/11/2011, n. 231', 'Protezione civile – particolari esigenze (art. 3, c. 2)', 'protezione civile'),
 ('acc-22-2-2012', 'Accordo 22/2/2012 n. 53/CSR', 'Attrezzature che richiedono abilitazione (art. 73, c. 5)', 'abilitazione operatori PLE gru carrelli escavatori trattori patentino'),
 ('di-51-2012', 'D.I. 16/2/2012, n. 51', 'Uffici all’estero', 'estero ambasciate'),
 ('acc-25-7-2012', 'Accordo 25/7/2012 n. 153/CSR', 'Linee applicative degli accordi sulla formazione', 'formazione linee applicative'),
 ('dm-9-7-2012', 'D.M. 9/7/2012', 'Dati aggregati sanitari e di rischio (art. 40)', 'medico competente allegato 3B'),
 ('lg-musica-2012', 'Linea guida 7/3/2012', 'Settore della musica e delle attività ricreative (art. 198)', 'rumore musica discoteche'),
 ('di-30-11-2012', 'D.I. 30/11/2012', 'Procedure standardizzate per la valutazione dei rischi', 'DVR procedure standardizzate valutazione rischi'),
 ('di-4-3-2013', 'D.I. 4/3/2013', 'Segnaletica stradale per lavori in presenza di traffico', 'segnaletica stradale traffico cantieri stradali'),
 ('di-6-3-2013', 'D.I. 6/3/2013', 'Qualificazione del formatore', 'formatore docente'),
 ('di-27-3-2013', 'D.I. 27/3/2013', 'Lavoratori stagionali in agricoltura', 'stagionali agricoltura'),
 ('dm-13-2-2014', 'D.M. 13/2/2014', 'Modelli di organizzazione e gestione semplificati (PMI)', 'MOG modello organizzazione 231'),
 ('di-18-4-2014', 'D.I. 18/4/2014', 'Informazioni all’organo di vigilanza per nuovi insediamenti (art. 67)', 'notifica insediamenti produttivi'),
 ('di-22-7-2014', 'D.I. 22/7/2014', 'Spettacoli e manifestazioni fieristiche (decreto palchi)', 'palchi spettacoli fiere'),
 ('di-9-9-2014', 'D.I. 9/9/2014', 'Modelli semplificati di POS, PSC, fascicolo e PSS', 'POS PSC PSS fascicolo'),
 ('di-201-2014', 'D.I. 18/11/2014, n. 201', 'Amministrazione della giustizia', 'giustizia tribunali carceri'),
 ('di-183-2016', 'D.I. 25/5/2016, n. 183', 'SINP – sistema informativo nazionale', 'SINP'),
 ('acc-7-7-2016', 'Accordo 7/7/2016 n. 128/CSR', 'Formazione di RSPP e ASPP (art. 32)', 'rspp aspp formazione'),
 ('dd-35-2017', 'D.D. 17/5/2017, n. 35', 'Rinnovo elenchi dei soggetti verificatori', 'verifiche periodiche soggetti abilitati'),
 ('dm-61-2018', 'D.M. 23/5/2018, n. 61', 'Strumento OiRA per il settore Uffici', 'OiRA uffici'),
 ('dd-12-2018', 'D.D. 6/6/2018, n. 12', 'Rivalutazione delle sanzioni 2018', 'rivalutazione sanzioni'),
 ('di-22-1-2019', 'D.I. 22/1/2019', 'Segnaletica stradale per lavori in presenza di traffico (2019)', 'segnaletica stradale traffico cantieri stradali'),
 ('dl-18-2020', 'D.L. 17/3/2020, n. 18 (estratto)', 'Lavoratori stagionali in agricoltura – art. 78', 'covid stagionali'),
 ('di-11-2-2021', 'D.I. 11/2/2021', 'Agenti cancerogeni – recepimento direttive 2019/130 e 2019/983', 'cancerogeni'),
 ('di-20-12-2021', 'D.I. 20/12/2021', 'DPI – recepimento direttiva 2019/1832', 'DPI'),
 ('di-27-12-2021', 'D.I. 27/12/2021', 'Agenti biologici – recepimento direttiva 2019/1833', 'biologici'),
 ('acc-27-7-2022', 'Accordo 27/7/2022 n. 142/CSR', 'Indicazioni operative per la vigilanza (art. 13)', 'vigilanza coordinamento ASL INL art 13'),
 ('di-30-9-2022', 'D.I. 30/9/2022', 'Deroghe ai valori limite per i campi elettromagnetici (art. 208)', 'campi elettromagnetici risonanza'),
 ('dm-171-2022', 'D.M. 11/10/2022, n. 171', 'Repertorio degli organismi paritetici', 'organismi paritetici'),
 ('dd-111-2023', 'D.D. 20/9/2023, n. 111', 'Rivalutazione delle sanzioni 2023', 'rivalutazione sanzioni'),
 ('dm-132-2024', 'D.M. 18/9/2024, n. 132', 'Patente a crediti – modalità di domanda', 'patente crediti cantieri'),
 ('acc-17-4-2025', 'Accordo 17/4/2025 n. 59/CSR', 'Formazione – durata e contenuti minimi (art. 37, c. 2)', 'accordo 2025 formazione'),
 ('dpr-177-2011', 'D.P.R. 14/9/2011, n. 177', 'Ambienti sospetti di inquinamento o confinati', 'confinati spazi confinati cisterne vasche'),
 ('circ-42-2010', 'Circolare 9/12/2010, n. 42', 'Ambienti sospetti di inquinamento – appalti di manutenzione e pulizia', 'confinati'),
 ('circ-13-2011', 'Circolare 19/4/2011, n. 13', 'Ambienti sospetti di inquinamento – appalti di manutenzione e pulizia', 'confinati'),
 ('nota-9-5-2012', 'Nota 9/5/2012', 'Manuale illustrato per lavori in ambienti confinati', 'confinati manuale'),
 ('nota-27-6-2013', 'Nota 27/6/2013', 'Vigilanza negli ambienti confinati', 'confinati vigilanza'),
 ('nota-694-2024', 'Nota INL 24/1/2024, n. 694', 'D.P.R. 177/2011 – problematiche sui luoghi confinati', 'confinati'),
 ('nota-1937-2024', 'Nota INL 7/3/2024, n. 1937', 'D.P.R. 177/2011 – problematiche sui luoghi confinati', 'confinati'),
 ('nota-859-2024', 'Nota INL 8/5/2024, n. 859', 'Certificazione degli appalti in luoghi confinati', 'confinati certificazione'),
 ('dpr-462-2001', 'D.P.R. 22/10/2001, n. 462', 'Impianti di messa a terra e scariche atmosferiche – verifiche', 'messa a terra verifiche impianti elettrici fulmini'),
 ('dm-37-2008', 'D.M. 22/1/2008, n. 37', 'Impianti negli edifici – dichiarazione di conformità', 'impianti dichiarazione conformità elettricisti'),
 ('dm-388-2003', 'D.M. 15/7/2003, n. 388', 'Primo soccorso aziendale', 'primo soccorso pronto soccorso cassetta pacchetto medicazione'),
 ('dm-1-9-2021', 'D.M. 1/9/2021', 'Antincendio – controlli e manutenzione', 'antincendio estintori manutenzione controlli'),
 ('dm-2-9-2021', 'D.M. 2/9/2021', 'Antincendio – gestione dell’emergenza e addetti', 'antincendio emergenza addetti formazione piano emergenza'),
 ('dm-3-9-2021', 'D.M. 3/9/2021', 'Antincendio – minicodice (luoghi di lavoro a basso rischio)', 'antincendio minicodice valutazione rischio incendio'),
 ('dm-28-9-2021', 'D.M. 28/9/2021', 'Formazione antincendio – funzioni del CNVVF', 'antincendio vigili del fuoco'),
 ('l-191-1974', 'L. 26/4/1974, n. 191', 'Infortuni nei servizi e impianti delle Ferrovie dello Stato', 'ferrovie'),
 ('dlgs-271-1999', 'D.Lgs. 27/7/1999, n. 271', 'Lavoratori marittimi a bordo di navi mercantili e da pesca', 'navi marittimi'),
 ('dlgs-272-1999', 'D.Lgs. 27/7/1999, n. 272', 'Operazioni e servizi portuali', 'porti portuali'),
 ('dlgs-298-1999', 'D.Lgs. 17/8/1999, n. 298', 'Navi da pesca (direttiva 93/103/CE)', 'pesca navi'),
 ('dpr-302-1956', 'D.P.R. 19/3/1956, n. 302', 'Norme integrative (sostanze esplosive, gas, ecc.)', 'esplosivi'),
 ('dpr-320-1956', 'D.P.R. 20/3/1956, n. 320', 'Lavori in sotterraneo', 'gallerie sotterraneo scavi'),
 ('dpr-321-1956', 'D.P.R. 20/3/1956, n. 321', 'Cassoni ad aria compressa', 'cassoni aria compressa'),
 ('dpr-322-1956', 'D.P.R. 20/3/1956, n. 322', 'Cinematografia e televisione', 'cinema televisione set'),
 ('dpr-323-1956', 'D.P.R. 20/3/1956, n. 323', 'Impianti telefonici', 'telefonici'),
 ('dlgs-475-1992', 'D.Lgs. 4/12/1992, n. 475', 'Dispositivi di protezione individuale (marcatura)', 'DPI marcatura CE'),
 ('dlgs-624-1996', 'D.Lgs. 25/11/1996, n. 624', 'Industrie estrattive (cave e miniere)', 'cave miniere estrattive'),
 ('dm-94-2020', 'D.M. 7/8/2020, n. 94', 'Abilitazione alla conduzione di generatori di vapore', 'generatori vapore patentino caldaie'),
]
assert len(M) == len(d['acts']), (len(M), len(d['acts']))
for a, (i, s, n, k) in zip(d['acts'], M):
    full = (a['t'] + (' ' + a['st'] if a['st'] else '')).strip()
    a.update({'id': i, 's': s, 'n': n, 'k': k, 'full': full})
    a.pop('t'); a.pop('st')
    if not a['gu']:
        for b in a['b'][:4]:
            m = re.search(r'(Pubblicat[oa] (?:sulla|nella|in) G(?:azzetta|\.?\s?U)[^.]*\.?)', b[1])
            if m: a['gu'] = m.group(1); break
assert len({a['id'] for a in d['acts']}) == len(d['acts'])
json.dump(d, open('norme.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(d['acts']))

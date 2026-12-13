# Genera checklist.json: voci del sopralluogo in cantiere.
# Ogni voce indica il precetto ("art:id blocco", es. "126:c1"); la sanzione NON e' scritta qui:
# l'app la ricava dai riquadri sanzionatori del testo (data.json).
# Uso (dalla radice del repository): python3 tools/checklist_src.py
import json

S = []
def sec(id, t, items): S.append({'id': id, 't': t, 'i': [dict(zip(('id', 't', 'p', 'all'), x)) for x in items]})

sec('doc', 'Documenti e organizzazione', [
    ('notifica',  "Notifica preliminare affissa in modo visibile in cantiere e custodita a disposizione dell'organo di vigilanza", ['99:c2'], None),
    ('csp-cse',   "Designazione del CSP e del CSE (cantiere con più imprese esecutrici, anche non contemporanee)", ['90:c3', '90:c4'], None),
    ('itp',       "Verifica dell'idoneità tecnico-professionale di affidatarie, esecutrici e autonomi da parte del committente/RL", ['90:c9-a'], 'XVII'),
    ('patente',   "Verifica della patente a crediti (art. 27) di imprese esecutrici e lavoratori autonomi", ['90:c9-b-bis'], None),
    ('psc',       "PSC redatto dal coordinatore per la progettazione, con i contenuti dell'All. XV", ['91:c1-a'], 'XV/p2'),
    ('pos',       "POS redatto da ciascuna impresa esecutrice", ['96:c1-g'], 'XV/p3.2'),
    ('affid',     "Impresa affidataria: verifica delle condizioni di sicurezza dei lavori affidati e dell'applicazione del PSC", ['97:c1'], None),
    ('cong-pos',  "Impresa affidataria: verifica della congruenza dei POS delle esecutrici prima della trasmissione al CSE", ['97:c3-b'], None),
    ('attua-psc', "Imprese esecutrici e lavoratori autonomi attuano quanto previsto nel PSC e nel POS", ['100:c3'], None),
    ('cse-a',     "CSE: verifica, con azioni di coordinamento e controllo, dell'applicazione del PSC", ['92:c1-a'], None),
    ('cse-b',     "CSE: verifica dell'idoneità dei POS e adeguamento del PSC", ['92:c1-b'], None),
    ('preposto',  "Preposto individuato per l'attività di vigilanza", ['18:c1-b-bis'], None),
    ('emerg',     "Lavoratori incaricati di antincendio, evacuazione e primo soccorso designati preventivamente", ['43:c1-b'], None),
    ('tessera',   "Tessera di riconoscimento con fotografia (appalto/subappalto)", ['26:c8', '20:c3'], None),
    ('formaz',    "Formazione dei lavoratori (art. 37 c. 1) e di dirigenti e preposti (art. 37 c. 7)", ['37:c1', '37:c7'], None),
    ('idoneita',  "Lavoratori soggetti a sorveglianza sanitaria non adibiti alla mansione senza giudizio di idoneità", ['18:c1-bb'], None),
])
sec('area', 'Area di cantiere', [
    ('recinz',    "Recinzione idonea a impedire l'accesso agli estranei", ['109:c1'], None),
    ('accesso',   "Accesso e recinzione chiaramente visibili e individuabili", ['96:c1-b'], None),
    ('igiene',    "Servizi igienico-assistenziali e posti di lavoro conformi all'All. XIII", ['96:c1-a'], 'XIII'),
    ('viab',      "Viabilità di persone e veicoli (All. XVIII, punto 1)", ['108:c1'], 'XVIII/p1'),
    ('accat',     "Materiali e attrezzature accatastati senza pericolo di crollo o ribaltamento", ['96:c1-c'], None),
    ('macerie',   "Stoccaggio ed evacuazione corretti di detriti e macerie", ['96:c1-f'], None),
    ('impalc-pr', "Posti di lavoro continuativi vicino ai ponteggi o al posto di carico protetti da solido impalcato sovrastante", ['114:c1'], None),
    ('argani',    "Posto di carico e manovra degli argani a terra delimitato con barriera", ['114:c2'], None),
    ('linee-el',  "Lavori in prossimità di linee elettriche: fuori tensione, ostacoli rigidi o distanze di sicurezza (All. IX)", ['117:c1'], 'IX'),
])
sec('quota', 'Lavori in quota e ponteggi', [
    ('opere-pr',  "Impalcature, ponteggi o opere provvisionali adeguate contro la caduta di persone e cose (All. XVIII)", ['122:c1'], 'XVIII/p2'),
    ('collett',   "Priorità alle protezioni collettive rispetto ai DPI", ['111:c1-a'], None),
    ('prot-cad',  "Sistemi di protezione contro le cadute: parapetti o reti; in alternativa DPI idonei", ['115:c1'], None),
    ('ancorag',   "DPI anticaduta collegati a un punto di ancoraggio sicuro", ['115:c4'], None),
    ('parapetti', "Parapetti su impalcati, ponti di servizio, passerelle e andatoie posti oltre 2 m", ['126:c1'], None),
    ('sottop',    "Sottoponte di sicurezza a non più di 2,50 m", ['128:c1'], None),
    ('montanti',  "Montanti oltre l'ultimo impalcato (1,20 m; 1 m nei ponteggi metallici) con corrente e fermapiede", ['125:c4'], None),
    ('ancoraggi', "Ponteggio ancorato alla costruzione (almeno ogni due piani e due montanti, a rombo)", ['125:c6'], None),
    ('distacco',  "Distacco delle tavole dalla muratura non superiore a 20 cm", ['138:c2'], None),
    ('tavole',    "Tavole dell'impalcato fissate, non scivolano sui traversi", ['138:c1'], None),
    ('pimus',     "PiMUS redatto da persona competente", ['136:c1'], 'XXII'),
    ('doc-pont',  "In cantiere: autorizzazione ministeriale/libretto del ponteggio e PiMUS", ['134:c1'], None),
    ('progetto',  "Progetto firmato per ponteggi oltre 20 m o fuori dagli schemi tipo", ['133:c1'], None),
    ('mont-pont', "Montaggio, smontaggio e trasformazione sotto la sorveglianza di un preposto, da lavoratori formati", ['136:c6'], 'XXI'),
    ('non-pronto',"Parti di ponteggio non pronte per l'uso segnalate e delimitate", ['136:c5'], None),
    ('verif-pr',  "Controllo del preposto (verticalità, giunti, ancoraggi) dopo perturbazioni o interruzioni", ['137:c1'], None),
    ('reimpiego', "Verifica degli elementi di ponteggio prima del reimpiego (All. XIX)", ['112:c2'], 'XIX'),
    ('mantovana', "Mantovana (impalcato di sicurezza) nei luoghi di transito o stazionamento", ['129:c3'], None),
    ('aperture',  "Aperture nei solai protette con parapetto e fermapiede o con tavolato fissato", ['146:c1'], None),
    ('ap-muri',   "Aperture nei muri verso il vuoto (profondità oltre 0,50 m) protette", ['146:c3'], None),
    ('scale-mur', "Scale in muratura in costruzione con parapetti normali e fermapiede", ['147:c1'], None),
    ('coperture', "Lavori su coperture e lucernari: verifica della resistenza e protezioni collettive", ['148:c1'], None),
    ('trab-ruote',"Ponti su ruote: ruote bloccate e spostamento involontario impedito", ['140:c3'], None),
    ('trab-anc',  "Ponti su ruote ancorati ogni due piani (salvo conformità All. XXIII)", ['140:c4'], 'XXIII'),
    ('trab-spost',"Ponti su ruote non spostati con lavoratori o carichi sopra", ['140:c6'], None),
    ('cavalletti',"Ponti su cavalletti: altezza fino a 2 m, non montati sugli impalcati dei ponteggi", ['139:c1'], 'XVIII/p2.2.2'),
    ('scale-port',"Scale a pioli stabili, con antiscivolo, sporgenti oltre il livello di accesso", ['113:c6'], 'XX'),
])
sec('scavi', 'Scavi', [
    ('sbanc',     "Pareti di splateamento/sbancamento con inclinazione o armature contro i franamenti", ['118:c1'], None),
    ('escav',     "Nessuno nel campo d'azione dell'escavatore o sul ciglio del fronte di attacco", ['118:c3'], None),
    ('armature',  "Armature nello scavo di pozzi e trincee profondi più di 1,50 m", ['119:c1'], None),
    ('tav-riv',   "Tavole di rivestimento che sporgono almeno 30 cm dal bordo", ['119:c2'], None),
    ('ciglio',    "Nessun deposito di materiali sul ciglio dello scavo (o puntellature)", ['120:c1'], None),
    ('gas',       "Pozzi, fogne, cunicoli: misure contro gas e vapori", ['121:c1'], None),
])
sec('attr', 'Attrezzature, impianti e DPI', [
    ('attr-ce',   "Attrezzature conformi alle direttive di prodotto (marcatura CE)", ['70:c1'], None),
    ('attr-v',    "Attrezzature costruite prima delle direttive o in loro assenza: conformi all'All. V", ['70:c2'], 'V'),
    ('attr-ido',  "Attrezzature idonee e adeguate al lavoro da svolgere", ['71:c1'], None),
    ('attr-inc',  "Attrezzature con rischi specifici usate solo da lavoratori incaricati e formati", ['71:c7'], None),
    ('attr-contr',"Controlli iniziali, dopo il montaggio in cantiere e periodici, da persona competente", ['71:c8'], None),
    ('verif-vii', "Verifiche periodiche delle attrezzature dell'All. VII (gru, PLE, ecc.)", ['71:c11'], 'VII'),
    ('elettr',    "Impianto elettrico: lavoratori protetti dai rischi elettrici", ['80:c1'], None),
    ('terra',     "Impianti elettrici e di protezione dai fulmini sottoposti a controllo periodico", ['86:c1'], None),
    ('dpi',       "DPI necessari e idonei forniti ai lavoratori", ['18:c1-d'], None),
    ('dpi-eff',   "DPI mantenuti in efficienza (manutenzione, riparazione, sostituzione)", ['77:c4-a'], None),
    ('dpi-form',  "Formazione e addestramento sull'uso dei DPI", ['77:c4-h'], None),
    ('dpi-uso',   "Uso dei DPI richiesto dal datore di lavoro e rispettato dai lavoratori", ['18:c1-f', '20:c2-d'], None),
])
sec('demol', 'Demolizioni', [
    ('dem-verif', "Verifica preliminare di conservazione e stabilità delle strutture da demolire", ['150:c1'], None),
    ('dem-ord',   "Demolizione condotta con ordine e sotto la sorveglianza di un preposto", ['151:c1'], None),
    ('dem-prog',  "Programma delle demolizioni nel POS, disponibile in cantiere", ['151:c2'], None),
    ('dem-muri',  "Nessun lavoratore sui muri in demolizione", ['152:c2'], None),
    ('dem-zona',  "Zona sottostante sbarrata: divieto di sosta e transito", ['154:c1'], None),
])
sec('auton', 'Lavoratori autonomi', [
    ('aut-cse',   "Lavoratori autonomi: si adeguano alle indicazioni del CSE", ['94:c1'], None),
    ('aut-21',    "Lavoratori autonomi: attrezzature conformi al Titolo III e DPI utilizzati", ['21:c1-a', '21:c1-b'], None),
])

out = {'v': 1, 'sez': S}
json.dump(out, open('checklist.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(sum(len(s['i']) for s in S), 'voci')

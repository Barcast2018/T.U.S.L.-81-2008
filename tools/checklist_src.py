# Genera checklist.json (v2): settori -> macrogruppi -> sottogruppi -> voci.
# Ogni voce indica il precetto ("art:id blocco", es. "126:c1"); la sanzione NON e' scritta qui:
# l'app la ricava dai riquadri sanzionatori del testo (data.json).
# Campi voce: id, testo, precetti, allegato ("IV/p1.4", facoltativo), categoria omogenea ("IV:1.4", facoltativa).
# Sottogruppo: opz=True -> e' una "lavorazione" da spuntare all'avvio; d=True -> spuntata di default.
# Uso (dalla radice del repository): python3 tools/checklist_src.py
import json

MOD = {}
def mod(id, t, subs): MOD[id] = {'t': t, 'sub': subs}
def sub(id, t, items, opz=False, d=False):
    s = {'id': id, 't': t, 'i': []}
    for x in items:
        it = {'id': x[0], 't': x[1], 'p': x[2]}
        if len(x) > 3 and x[3]: it['all'] = x[3]
        if len(x) > 4 and x[4]: it['og'] = x[4]
        s['i'].append(it)
    if opz: s['opz'] = 1
    if d: s['d'] = 1
    return s

# ===================== NUCLEO COMUNE (fuori dai cantieri) =====================
mod('gen', 'Organizzazione e documenti', [
    sub('gen-dvr', 'Valutazione dei rischi e figure', [
        ('dvr',      "DVR elaborato (con RSPP e medico competente, ove previsto)", ['29:c1']),
        ('dvr-cont', "DVR completo degli elementi dell'art. 28, c. 2", ['17:c1-a']),
        ('rspp',     "RSPP designato", ['17:c1-b']),
        ('mc',       "Medico competente nominato, dove è prevista la sorveglianza sanitaria", ['18:c1-a']),
        ('g-prep',   "Preposto individuato per l'attività di vigilanza", ['18:c1-b-bis']),
    ]),
    sub('gen-emer', 'Emergenze', [
        ('g-emerg',  "Addetti ad antincendio, evacuazione e primo soccorso designati preventivamente", ['43:c1-b']),
        ('ps',       "Primo soccorso organizzato (DM 388/2003: cassetta o pacchetto, addetti)", ['45:c1']),
        ('incendio', "Misure di prevenzione incendi e tutela dei lavoratori (estintori, vie di esodo)", ['46:c2']),
    ]),
    sub('gen-pers', 'Personale', [
        ('info',     "Informazione dei lavoratori sui rischi e sulle procedure", ['36:c1']),
        ('g-formaz', "Formazione dei lavoratori (art. 37 c. 1) e di dirigenti e preposti (art. 37 c. 7)", ['37:c1', '37:c7']),
        ('g-idon',   "Lavoratori soggetti a sorveglianza sanitaria non adibiti alla mansione senza giudizio di idoneità", ['18:c1-bb']),
    ]),
])
mod('luoghi', 'Luoghi di lavoro (All. IV)', [
    sub('lg-vie', 'Vie di circolazione ed esodo', [
        ('lg-circ',  "Vie di circolazione, zone di pericolo e passaggi conformi", ['64:c1-a'], 'IV/p1.4', 'IV:1.4'),
        ('lg-usc',   "Vie e uscite di emergenza conformi (numero, larghezza, segnaletica, apertura)", ['64:c1-a'], 'IV/p1.5', 'IV:1.5'),
        ('lg-sgom',  "Vie di circolazione verso le uscite e uscite di emergenza sgombre", ['64:c1-b']),
    ]),
    sub('lg-amb', 'Ambienti', [
        ('lg-pav',   "Pavimenti, pareti, finestre e lucernari", ['64:c1-a'], 'IV/p1.3', 'IV:1.3'),
        ('lg-porte', "Porte e portoni", ['64:c1-a'], 'IV/p1.6', 'IV:1.6'),
        ('lg-scale', "Scale fisse e parapetti", ['64:c1-a'], 'IV/p1.7', 'IV:1.7'),
        ('lg-posti', "Posti di lavoro e di passaggio (cadute, urti, materiali dall'alto)", ['64:c1-a'], 'IV/p1.8', 'IV:1.8'),
        ('lg-clima', "Aerazione, temperatura e umidità", ['64:c1-a'], 'IV/p1.9', 'IV:1.9'),
        ('lg-luce',  "Illuminazione naturale e artificiale", ['64:c1-a'], 'IV/p1.10', 'IV:1.10'),
    ]),
    sub('lg-serv', 'Servizi', [
        ('lg-spog',  "Spogliatoi e armadi per il vestiario", ['64:c1-a'], 'IV/p1.12', 'IV:1.12'),
        ('lg-igien', "Servizi igienico-assistenziali (acqua, docce, gabinetti, lavabi)", ['64:c1-a'], 'IV/p1.13', 'IV:1.13'),
        ('lg-refez', "Locali di riposo e refettorio, ove previsti", ['64:c1-a'], 'IV/p1.11', 'IV:1.11'),
    ]),
    sub('lg-manut', 'Manutenzione e pulizia', [
        ('lg-man',   "Luoghi, impianti e dispositivi sottoposti a regolare manutenzione tecnica", ['64:c1-c']),
        ('lg-pul',   "Luoghi, impianti e dispositivi sottoposti a regolare pulitura", ['64:c1-d']),
        ('lg-dsic',  "Impianti e dispositivi di sicurezza manutenuti e controllati", ['64:c1-e']),
    ]),
])

# ===================== MODULI CONDIVISI =====================
mod('attr', 'Macchine, impianti e DPI', [
    sub('at-macc', 'Macchine e attrezzature', [
        ('attr-ce',   "Attrezzature conformi alle direttive di prodotto (marcatura CE)", ['70:c1']),
        ('attr-v',    "Attrezzature costruite prima delle direttive o in loro assenza: conformi all'All. V", ['70:c2'], 'V'),
        ('attr-ido',  "Attrezzature idonee e adeguate al lavoro da svolgere", ['71:c1']),
        ('attr-man',  "Attrezzature installate e usate secondo le istruzioni e oggetto di idonea manutenzione", ['71:c4-a']),
        ('attr-inc',  "Attrezzature con rischi specifici usate solo da lavoratori incaricati e formati", ['71:c7']),
        ('attr-contr',"Controlli iniziali, dopo il montaggio e periodici, da persona competente", ['71:c8']),
        ('verif-vii', "Verifiche periodiche delle attrezzature dell'All. VII (sollevamento, PLE, pressione…)", ['71:c11'], 'VII'),
    ]),
    sub('at-el', 'Impianto elettrico', [
        ('elettr',    "Lavoratori protetti dai rischi elettrici (quadri, cavi, prese, protezioni)", ['80:c1']),
        ('terra',     "Impianti elettrici e di protezione dai fulmini sottoposti a controllo periodico", ['86:c1']),
    ]),
    sub('at-dpi', 'DPI', [
        ('dpi',       "DPI necessari e idonei forniti ai lavoratori", ['18:c1-d']),
        ('dpi-eff',   "DPI mantenuti in efficienza (manutenzione, riparazione, sostituzione)", ['77:c4-a']),
        ('dpi-form',  "Formazione e addestramento sull'uso dei DPI", ['77:c4-h']),
        ('dpi-uso',   "Uso dei DPI richiesto dal datore di lavoro e rispettato dai lavoratori", ['18:c1-f', '20:c2-d']),
    ]),
])

# ===================== EDILIZIA E CANTIERI =====================
mod('c-doc', 'Documenti e figure', [
    sub('cd-comm', 'Committente e coordinatori', [
        ('notifica',  "Notifica preliminare affissa in modo visibile in cantiere e custodita a disposizione dell'organo di vigilanza", ['99:c2']),
        ('csp-cse',   "CSP e CSE designati (più imprese esecutrici, anche non contemporanee)", ['90:c3', '90:c4']),
        ('itp',       "Idoneità tecnico-professionale di affidatarie, esecutrici e autonomi verificata dal committente/RL", ['90:c9-a'], 'XVII'),
        ('patente',   "Patente a crediti (art. 27) di imprese esecutrici e autonomi verificata", ['90:c9-b-bis']),
        ('psc',       "PSC redatto dal CSP con i contenuti dell'All. XV", ['91:c1-a'], 'XV/p2'),
        ('cse-a',     "CSE: verifica, con azioni di coordinamento e controllo, dell'applicazione del PSC", ['92:c1-a']),
        ('cse-b',     "CSE: verifica dell'idoneità dei POS e adeguamento del PSC", ['92:c1-b']),
    ]),
    sub('cd-impr', 'Imprese', [
        ('pos',       "POS redatto da ciascuna impresa esecutrice", ['96:c1-g'], 'XV/p3.2'),
        ('affid',     "Impresa affidataria: verifica delle condizioni di sicurezza dei lavori affidati e dell'applicazione del PSC", ['97:c1']),
        ('cong-pos',  "Impresa affidataria: congruenza dei POS delle esecutrici verificata prima della trasmissione al CSE", ['97:c3-b']),
        ('attua-psc', "Imprese esecutrici e lavoratori autonomi attuano PSC e POS", ['100:c3']),
    ]),
    sub('cd-pers', 'Personale', [
        ('preposto',  "Preposto individuato per l'attività di vigilanza", ['18:c1-b-bis']),
        ('emerg',     "Addetti ad antincendio, evacuazione e primo soccorso designati preventivamente", ['43:c1-b']),
        ('tessera',   "Tessera di riconoscimento con fotografia (appalto/subappalto)", ['26:c8', '20:c3']),
        ('formaz',    "Formazione dei lavoratori (art. 37 c. 1) e di dirigenti e preposti (art. 37 c. 7)", ['37:c1', '37:c7']),
        ('idoneita',  "Lavoratori soggetti a sorveglianza sanitaria non adibiti alla mansione senza giudizio di idoneità", ['18:c1-bb']),
    ]),
])
mod('c-area', 'Area di cantiere', [
    sub('ca-rec', 'Recinzione, viabilità e depositi', [
        ('recinz',    "Recinzione idonea a impedire l'accesso agli estranei", ['109:c1']),
        ('accesso',   "Accesso e recinzione chiaramente visibili e individuabili", ['96:c1-b']),
        ('viab',      "Viabilità di persone e veicoli (All. XVIII, punto 1)", ['108:c1'], 'XVIII/p1'),
        ('accat',     "Materiali e attrezzature accatastati senza pericolo di crollo o ribaltamento", ['96:c1-c']),
        ('macerie',   "Stoccaggio ed evacuazione corretti di detriti e macerie", ['96:c1-f']),
    ]),
    sub('ca-serv', 'Servizi e baraccamenti', [
        ('igiene',    "Servizi igienico-assistenziali e posti di lavoro conformi all'All. XIII", ['96:c1-a'], 'XIII'),
    ]),
    sub('ca-car', 'Posti di carico e sollevamento materiali', [
        ('impalc-pr', "Posti di lavoro continuativi vicino ai ponteggi o al posto di carico protetti da solido impalcato sovrastante", ['114:c1']),
        ('argani',    "Posto di carico e manovra degli argani a terra delimitato con barriera", ['114:c2']),
    ], opz=True),
    sub('ca-linee', 'Lavori vicino a linee elettriche', [
        ('linee-el',  "Fuori tensione, ostacoli rigidi o distanze di sicurezza (All. IX)", ['117:c1'], 'IX'),
    ], opz=True),
])
mod('c-quota', 'Lavori in quota', [
    sub('cq-prot', 'Protezioni contro le cadute', [
        ('opere-pr',  "Impalcature, ponteggi o opere provvisionali adeguate contro la caduta di persone e cose (All. XVIII)", ['122:c1'], 'XVIII/p2'),
        ('collett',   "Priorità alle protezioni collettive rispetto ai DPI", ['111:c1-a']),
        ('prot-cad',  "Parapetti o reti; in alternativa DPI idonei", ['115:c1']),
        ('ancorag',   "DPI anticaduta collegati a un punto di ancoraggio sicuro", ['115:c4']),
        ('parapetti', "Parapetti su impalcati, ponti di servizio, passerelle e andatoie posti oltre 2 m", ['126:c1']),
        ('aperture',  "Aperture nei solai protette con parapetto e fermapiede o con tavolato fissato", ['146:c1']),
        ('ap-muri',   "Aperture nei muri verso il vuoto (profondità oltre 0,50 m) protette", ['146:c3']),
        ('scale-mur', "Scale in muratura in costruzione con parapetti normali e fermapiede", ['147:c1']),
    ], opz=True, d=True),
    sub('cq-pont', 'Ponteggi fissi', [
        ('pimus',     "PiMUS redatto da persona competente", ['136:c1'], 'XXII'),
        ('doc-pont',  "In cantiere: autorizzazione ministeriale/libretto del ponteggio e PiMUS", ['134:c1']),
        ('progetto',  "Progetto firmato per ponteggi oltre 20 m o fuori dagli schemi tipo", ['133:c1']),
        ('mont-pont', "Montaggio, smontaggio e trasformazione sotto la sorveglianza di un preposto, da lavoratori formati", ['136:c6'], 'XXI'),
        ('non-pronto',"Parti di ponteggio non pronte per l'uso segnalate e delimitate", ['136:c5']),
        ('sottop',    "Sottoponte di sicurezza a non più di 2,50 m", ['128:c1']),
        ('montanti',  "Montanti oltre l'ultimo impalcato (1,20 m; 1 m nei ponteggi metallici) con corrente e fermapiede", ['125:c4']),
        ('ancoraggi', "Ponteggio ancorato alla costruzione (almeno ogni due piani e due montanti, a rombo)", ['125:c6']),
        ('distacco',  "Distacco delle tavole dalla muratura non superiore a 20 cm", ['138:c2']),
        ('tavole',    "Tavole dell'impalcato fissate, non scivolano sui traversi", ['138:c1']),
        ('verif-pr',  "Controllo del preposto (verticalità, giunti, ancoraggi) dopo perturbazioni o interruzioni", ['137:c1']),
        ('reimpiego', "Elementi di ponteggio verificati prima del reimpiego (All. XIX)", ['112:c2'], 'XIX'),
        ('mantovana', "Mantovana (impalcato di sicurezza) nei luoghi di transito o stazionamento", ['129:c3']),
    ], opz=True),
    sub('cq-trab', 'Trabattelli e ponti su cavalletti', [
        ('trab-ruote',"Ponti su ruote: ruote bloccate e spostamento involontario impedito", ['140:c3']),
        ('trab-anc',  "Ponti su ruote ancorati ogni due piani (salvo conformità All. XXIII)", ['140:c4'], 'XXIII'),
        ('trab-spost',"Ponti su ruote non spostati con lavoratori o carichi sopra", ['140:c6']),
        ('cavalletti',"Ponti su cavalletti: altezza fino a 2 m, non montati sugli impalcati dei ponteggi", ['139:c1'], 'XVIII/p2.2.2'),
    ], opz=True),
    sub('cq-scale', 'Scale portatili', [
        ('scale-port',"Scale a pioli stabili, con antiscivolo, sporgenti oltre il livello di accesso", ['113:c6'], 'XX'),
    ], opz=True),
    sub('cq-cop', 'Coperture e lucernari', [
        ('coperture', "Resistenza verificata e protezioni collettive predisposte", ['148:c1']),
    ], opz=True),
])
mod('c-scavi', 'Scavi', [
    sub('cs-scavi', 'Scavi, trincee e sbancamenti', [
        ('sbanc',     "Pareti di splateamento/sbancamento con inclinazione o armature contro i franamenti", ['118:c1']),
        ('escav',     "Nessuno nel campo d'azione dell'escavatore o sul ciglio del fronte di attacco", ['118:c3']),
        ('armature',  "Armature nello scavo di pozzi e trincee profondi più di 1,50 m", ['119:c1']),
        ('tav-riv',   "Tavole di rivestimento che sporgono almeno 30 cm dal bordo", ['119:c2']),
        ('ciglio',    "Nessun deposito di materiali sul ciglio dello scavo (o puntellature)", ['120:c1']),
    ], opz=True),
    sub('cs-pozzi', 'Pozzi, fogne e cunicoli', [
        ('gas',       "Misure contro gas e vapori tossici, asfissianti o esplosivi", ['121:c1']),
    ], opz=True),
])
mod('c-dem', 'Demolizioni', [
    sub('cdm', 'Demolizioni', [
        ('dem-verif', "Verifica preliminare di conservazione e stabilità delle strutture da demolire", ['150:c1']),
        ('dem-ord',   "Demolizione condotta con ordine e sotto la sorveglianza di un preposto", ['151:c1']),
        ('dem-prog',  "Programma delle demolizioni nel POS, disponibile in cantiere", ['151:c2']),
        ('dem-muri',  "Nessun lavoratore sui muri in demolizione", ['152:c2']),
        ('dem-zona',  "Zona sottostante sbarrata: divieto di sosta e transito", ['154:c1']),
    ], opz=True),
])
mod('c-aut', 'Lavoratori autonomi', [
    sub('cau', 'Lavoratori autonomi in cantiere', [
        ('aut-cse',   "Si adeguano alle indicazioni del CSE", ['94:c1']),
        ('aut-21',    "Attrezzature conformi al Titolo III e DPI utilizzati", ['21:c1-a', '21:c1-b']),
    ], opz=True),
])

# ===================== METALMECCANICO E MANIFATTURIERO =====================
mod('m-macc', 'Macchine di produzione', [
    sub('mm-gest', 'Gestione delle attrezzature', [
        ('mm-reg',    "Registro di controllo delle attrezzature tenuto e aggiornato, dove previsto", ['71:c4-b']),
    ]),
    sub('mm-ut', 'Macchine utensili per metalli (torni, frese, trapani, seghe)', [
        ('mm-utens',  "Macchine anteriori alle direttive: protezioni dell'All. V, parte II, punto 5.4", ['70:c2'], 'V/pII-5.4', 'V:5.4'),
    ], opz=True, d=True),
    sub('mm-mole', 'Mole abrasive e smerigliatrici', [
        ('mm-mola',   "Mole anteriori alle direttive: cuffie e poggiapezzi (All. V, parte II, punto 5.1)", ['70:c2'], 'V/pII-5.1', 'V:5.1'),
    ], opz=True),
    sub('mm-presse', 'Presse e cesoie', [
        ('mm-pressa', "Presse e cesoie anteriori alle direttive: ripari e dispositivi (All. V, parte II, punto 5.6)", ['70:c2'], 'V/pII-5.6', 'V:5.6'),
    ], opz=True),
    sub('mm-legno', 'Macchine per il legno', [
        ('mm-legn',   "Macchine per il legno anteriori alle direttive: protezioni (All. V, parte II, punto 5.5)", ['70:c2'], 'V/pII-5.5', 'V:5.5'),
    ], opz=True),
    sub('mm-sald', 'Saldatura e taglio', [
        ('mm-saldat', "Impianti di saldatura e taglio conformi all'All. V, parte II, punto 5.14", ['70:c2'], 'V/pII-5.14', 'V:5.14'),
        ('mm-fumi',   "Fumi di saldatura: aspirazione localizzata e misure collettive alla fonte", ['225:c1-b']),
    ], opz=True),
])
mod('m-soll', 'Sollevamento, trasporto e magazzino', [
    sub('ms-gru', 'Carroponti, gru e paranchi', [
        ('ms-verif',  "Verifiche periodiche degli apparecchi di sollevamento (All. VII)", ['71:c11'], 'VII'),
        ('ms-funi',   "Funi e catene sottoposte a controlli trimestrali (All. VI, punto 3.1.2)", ['71:c3'], 'VI/p3.1.2', 'VI:3.1'),
        ('ms-carichi',"Nessun carico sospeso sopra i lavoratori (All. VI, punto 3.1.5)", ['71:c3'], 'VI/p3.1.5', 'VI:3.1'),
    ], opz=True),
    sub('ms-carr', 'Carrelli elevatori', [
        ('ms-carrel', "Carrelli usati solo da lavoratori incaricati e formati", ['71:c7']),
        ('ms-carr-v', "Carrelli anteriori alle direttive: protezione del conducente (All. V, parte II, punto 2.5)", ['70:c2'], 'V/pII-2.5', 'V:2'),
    ], opz=True),
    sub('ms-press', 'Compressori e recipienti a pressione', [
        ('ms-pres',   "Verifiche periodiche delle attrezzature a pressione (All. VII)", ['71:c11'], 'VII'),
    ], opz=True),
    sub('ms-mmc', 'Movimentazione manuale dei carichi', [
        ('ms-mmcar',  "Mezzi meccanici o misure organizzative per evitare o ridurre la MMC", ['168:c1', '168:c2']),
    ], opz=True),
])
mod('m-fis', 'Rumore e vibrazioni', [
    sub('mf-rum', 'Rumore', [
        ('mf-rval',   "Esposizione al rumore valutata", ['190:c1']),
        ('mf-rprog',  "Programma di misure se sono superati i valori superiori di azione", ['192:c2']),
        ('mf-rdpi',   "DPI dell'udito forniti", ['193:c1']),
        ('mf-rsan',   "Sorveglianza sanitaria oltre i valori superiori di azione", ['196:c1']),
    ], opz=True, d=True),
    sub('mf-vib', 'Vibrazioni', [
        ('mf-vval',   "Esposizione a vibrazioni (mano-braccio, corpo intero) valutata", ['202:c1']),
        ('mf-vprog',  "Programma di misure se sono superati i valori di azione", ['203:c1']),
    ], opz=True),
])
mod('m-chim', 'Agenti chimici ed esplosioni', [
    sub('mc-chim', 'Agenti chimici (oli, solventi, vernici, fumi)', [
        ('mc-val',    "Agenti chimici pericolosi individuati e rischio valutato", ['223:c1']),
        ('mc-mis',    "Misure di prevenzione e protezione (sostituzione, aspirazione, ventilazione)", ['225:c1']),
        ('mc-san',    "Sorveglianza sanitaria dei lavoratori esposti", ['229:c1']),
    ], opz=True, d=True),
    sub('mc-atex', 'Atmosfere esplosive (verniciatura, polveri, gas)', [
        ('mc-atexval', "Rischio da atmosfere esplosive valutato", ['290:c1']),
        ('mc-dpce',   "Documento sulla protezione contro le esplosioni elaborato e aggiornato", ['294:c1']),
    ], opz=True),
])


# ===================== AUTORIPARAZIONE E CARROZZERIA =====================
mod('a-off', 'Officina e carrozzeria', [
    sub('ao-ponti', 'Ponti sollevatori e sollevatori', [
        ('ao-ponte-man', "Ponti sollevatori installati e usati secondo le istruzioni e oggetto di idonea manutenzione", ['71:c4-a']),
        ('ao-ponte-contr', "Ponti sollevatori: controlli iniziali e periodici da persona competente", ['71:c8']),
    ], opz=True, d=True),
    sub('ao-fosse', 'Fosse di ispezione', [
        ('ao-fossa', "Fosse provviste di solide coperture o di parapetti quando non utilizzate (All. IV, punto 1.5.14.1)", ['64:c1-a'], 'IV/p1.5.14.1', 'IV:1.5'),
    ], opz=True),
    sub('ao-gas', 'Gas di scarico dei veicoli', [
        ('ao-scarico', "Captazione dei gas di scarico alla fonte (aspirazione localizzata) e ventilazione", ['225:c1-b']),
    ], opz=True, d=True),
    sub('ao-vern', 'Verniciatura e preparazione', [
        ('ao-vern-val', "Rischio chimico di vernici, solventi e catalizzatori valutato", ['223:c1']),
        ('ao-vern-cab', "Cabina e zona di preparazione con aspirazione efficace; DPI delle vie respiratorie", ['225:c1']),
        ('ao-vern-atex', "Rischio da atmosfere esplosive nella cabina e nel deposito vernici valutato", ['290:c1']),
    ], opz=True),
    sub('ao-gomme', 'Gommista', [
        ('ao-smont', "Smontagomme ed equilibratrici installate e usate secondo le istruzioni (protezioni, gabbia di gonfiaggio)", ['71:c4-a']),
    ], opz=True),
])

# ===================== AGRICOLTURA E FORESTALE =====================
mod('g-macc', 'Trattori e macchine agricole', [
    sub('gm-tratt', 'Trattori', [
        ('gm-tr-inc', "Trattori condotti solo da lavoratori incaricati, formati e abilitati", ['71:c7']),
        ('gm-tr-rops', "Trattori anteriori alle direttive: protezione contro il ribaltamento e cinture (All. V, parte II, punto 2.4)", ['70:c2'], 'V/pII-2.4', 'V:2'),
        ('gm-tr-man', "Trattori e macchine usati secondo le istruzioni e oggetto di idonea manutenzione", ['71:c4-a']),
    ], opz=True, d=True),
    sub('gm-pdf', 'Presa di forza e albero cardanico', [
        ('gm-cardano', "Albero cardanico e presa di forza protetti (cuffie integre, catenelle di ritegno)", ['71:c4-a']),
    ], opz=True, d=True),
    sub('gm-oper', 'Macchine operatrici (raccoglitrici, trince, rotoimballatrici…)', [
        ('gm-op-ce', "Macchine conformi alle direttive di prodotto (marcatura CE)", ['70:c1']),
        ('gm-op-v', "Macchine anteriori alle direttive: protezioni degli organi in movimento (All. V)", ['70:c2'], 'V'),
    ], opz=True),
])
mod('g-amb', 'Ambienti e rischi agricoli', [
    sub('ga-silos', 'Silos, vasche, serbatoi e vasche liquami', [
        ('ga-vasche', "Vasche, serbatoi e silos con aperture protette e accessi sicuri (All. IV, punto 3)", ['64:c1-a'], 'IV/p3', 'IV:3'),
        ('ga-confin', "Nessun accesso in silos, pozzi, vasche o fosse con possibili gas senza le cautele dell'art. 66", ['66:c1']),
    ], opz=True),
    sub('ga-stalle', 'Stalle e concimaie', [
        ('ga-stalle-ok', "Stalle e concimaie conformi (All. IV, punto 6.5)", ['64:c1-a'], 'IV/p6.5', 'IV:6.5'),
    ], opz=True),
    sub('ga-fito', 'Prodotti fitosanitari', [
        ('ga-fito-val', "Rischio chimico dei fitosanitari valutato", ['223:c1']),
        ('ga-fito-mis', "Misure di protezione (deposito chiuso, DPI, tempi di rientro)", ['225:c1']),
        ('ga-fito-san', "Sorveglianza sanitaria dei lavoratori esposti", ['229:c1']),
    ], opz=True, d=True),
    sub('ga-bio', 'Agenti biologici (allevamento)', [
        ('ga-bio-val', "Rischio biologico valutato", ['271:c1']),
        ('ga-bio-mis', "Misure tecniche, organizzative e igieniche per evitare l'esposizione", ['272:c1']),
    ], opz=True),
    sub('ga-bosco', 'Lavori forestali e motoseghe', [
        ('ga-moto-inc', "Motoseghe usate da lavoratori incaricati e formati", ['71:c7']),
        ('ga-moto-dpi', "DPI specifici forniti (antitaglio, casco con visiera, otoprotettori)", ['18:c1-d']),
    ], opz=True),
    sub('ga-serv', 'Abitazioni, dormitori e servizi aziendali', [
        ('ga-dorm', "Abitazioni e dormitori, anche temporanei, conformi (All. IV, punti 6.1 e 6.2)", ['64:c1-a'], 'IV/p6.1', 'IV:6.1'),
        ('ga-acqua', "Acqua potabile e latrine (All. IV, punti 6.3 e 6.4)", ['64:c1-a'], 'IV/p6.3', 'IV:6.3'),
    ], opz=True),
])

# ===================== PUBBLICI ESERCIZI E COMMERCIO =====================
mod('p-loc', 'Locali e cucina', [
    sub('pl-sotto', 'Locali sotterranei o semisotterranei', [
        ('pl-interr', "Locali sotterranei o semisotterranei usati solo nei casi ammessi (art. 65)", ['65:c1']),
    ], opz=True),
    sub('pl-cucina', 'Cucina e laboratorio', [
        ('pl-attr', "Attrezzature (affettatrici, impastatrici, tritacarne, forni) conformi e con protezioni efficienti", ['70:c1']),
        ('pl-attr-man', "Attrezzature usate secondo le istruzioni e oggetto di idonea manutenzione", ['71:c4-a']),
        ('pl-pav', "Pavimenti non sdrucciolevoli e privi di ingombri (All. IV, punto 1.3)", ['64:c1-a'], 'IV/p1.3', 'IV:1.3'),
        ('pl-clima', "Aerazione e temperatura (cappe, celle frigorifere) (All. IV, punto 1.9)", ['64:c1-a'], 'IV/p1.9', 'IV:1.9'),
    ], opz=True, d=True),
    sub('pl-chim', 'Detergenti e prodotti chimici', [
        ('pl-chim-val', "Rischio chimico dei detergenti e sanificanti valutato", ['223:c1']),
    ], opz=True),
])
mod('p-erg', 'Organizzazione e posti di lavoro', [
    sub('pe-mmc', 'Movimentazione manuale (scarico merci, magazzino)', [
        ('pe-mmcar', "Mezzi o misure organizzative per evitare o ridurre la MMC", ['168:c1', '168:c2']),
    ], opz=True, d=True),
    sub('pe-vdt', 'Casse e videoterminali', [
        ('pe-vdt-val', "Posti di lavoro al videoterminale analizzati e misure adottate", ['174:c2']),
        ('pe-vdt-san', "Sorveglianza sanitaria dei videoterminalisti", ['176:c1']),
    ], opz=True),
    sub('pe-rum', 'Musica e intrattenimento', [
        ('pe-rum-val', "Esposizione al rumore valutata (art. 190; linee guida art. 198)", ['190:c1']),
    ], opz=True),
    sub('pe-stress', 'Stress lavoro-correlato e lavoro solitario/notturno', [
        ('pe-stress-val', "DVR comprensivo dello stress lavoro-correlato e dei rischi del lavoro solitario o notturno", ['17:c1-a']),
    ], opz=True),
])

# ===================== LOGISTICA E MAGAZZINI =====================
mod('l-mag', 'Magazzino e movimentazione', [
    sub('lm-carr', 'Carrelli elevatori e transpallet', [
        ('lm-carr-inc', "Carrelli usati solo da lavoratori incaricati, formati e abilitati", ['71:c7']),
        ('lm-carr-man', "Carrelli usati secondo le istruzioni e oggetto di idonea manutenzione", ['71:c4-a']),
        ('lm-carr-v', "Carrelli anteriori alle direttive: protezione del conducente (All. V, parte II, punto 2.5)", ['70:c2'], 'V/pII-2.5', 'V:2'),
        ('lm-tele', "Carrelli semoventi a braccio telescopico: verifiche periodiche (All. VII)", ['71:c11'], 'VII'),
    ], opz=True, d=True),
    sub('lm-scaff', 'Scaffalature', [
        ('lm-scaffal', "Scaffalature installate e usate secondo le istruzioni (portate esposte, ancoraggi) e controllate", ['71:c4-a']),
    ], opz=True, d=True),
    sub('lm-viab', 'Viabilità interna, banchine e baie di carico', [
        ('lm-vie', "Vie di circolazione separate per pedoni e mezzi, segnalate (All. IV, punto 1.4)", ['64:c1-a'], 'IV/p1.4', 'IV:1.4'),
        ('lm-banch', "Banchine e rampe di carico adeguate e protette contro le cadute (All. IV, punti 1.3.11–1.3.13)", ['64:c1-a'], 'IV/p1.3.13', 'IV:1.3'),
        ('lm-segn', "Segnaletica di sicurezza dove i rischi non sono altrimenti evitabili", ['163:c1']),
    ], opz=True, d=True),
    sub('lm-mmc', 'Movimentazione manuale dei carichi', [
        ('lm-mmcar', "Mezzi o misure organizzative per evitare o ridurre la MMC", ['168:c1', '168:c2']),
    ], opz=True, d=True),
])
mod('l-app', 'Appalti e cooperative', [
    sub('la-app', 'Lavori affidati in appalto (cooperative, facchinaggio, pulizie)', [
        ('la-itp', "Idoneità tecnico-professionale delle imprese appaltatrici verificata", ['26:c1-a']),
        ('la-duvri', "Cooperazione e coordinamento; DUVRI elaborato dal committente", ['26:c3']),
        ('la-tess', "Tessera di riconoscimento del personale in appalto", ['26:c8', '20:c3']),
    ], opz=True, d=True),
])

SETTORI = [
    {'id': 'edil', 't': 'Edilizia e cantieri', 'd': 'Cantieri edili e stradali, impiantisti in cantiere', 'm': ['c-doc', 'c-area', 'c-quota', 'c-scavi', 'attr', 'c-dem', 'c-aut']},
    {'id': 'mecc', 't': 'Metalmeccanico e manifatturiero', 'd': 'Officine, carpenteria, lavorazione legno e plastica, produzione', 'm': ['gen', 'luoghi', 'attr', 'm-macc', 'm-soll', 'm-fis', 'm-chim']},
    {'id': 'auto', 't': 'Autoriparazione e carrozzeria', 'd': 'Meccanici, carrozzerie, gommisti, elettrauto', 'm': ['gen', 'luoghi', 'attr', 'a-off', 'm-soll', 'm-fis']},
    {'id': 'agri', 't': 'Agricoltura e forestale', 'd': 'Aziende agricole, allevamenti, lavori boschivi', 'm': ['gen', 'attr', 'g-macc', 'g-amb', 'm-fis']},
    {'id': 'pubb', 't': 'Pubblici esercizi e commercio', 'd': 'Bar, ristoranti, negozi, supermercati', 'm': ['gen', 'luoghi', 'attr', 'p-loc', 'p-erg']},
    {'id': 'logi', 't': 'Logistica e magazzini', 'd': 'Carrelli elevatori, scaffalature, carico e scarico', 'm': ['gen', 'luoghi', 'attr', 'l-mag', 'l-app']},
]

# controllo: id unici tra tutti i moduli usati da ciascun settore
for s in SETTORI:
    seen = set()
    for m in s['m']:
        for sb in MOD[m]['sub']:
            assert sb['id'] not in seen, sb['id']; seen.add(sb['id'])
            for it in sb['i']:
                assert it['id'] not in seen, (s['id'], it['id']); seen.add(it['id'])

json.dump({'v': 2, 'mod': MOD, 'set': SETTORI}, open('checklist.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print({s['id']: sum(len(sb['i']) for m in s['m'] for sb in MOD[m]['sub']) for s in SETTORI})

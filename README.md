# Testo Unico Sulla Sicurezza Sul Lavoro

App web installabile (PWA) per consultare offline su iPhone il **D.Lgs. 9 aprile 2008, n. 81**: articoli, allegati, riquadri sanzionatori, sospensione dell'attività (art. 14 e Allegato I), termini della procedura ex D.Lgs. 758/1994, formazione secondo l'Accordo Stato-Regioni 17/04/2025 e consultazione dei codici ATECO 2025/2007 con classe di rischio.

Non usa App Store, server o account: è una pagina statica. Una volta installata funziona senza rete.

## Pubblicazione su GitHub Pages (una tantum)

1. Su github.com crea un repository **pubblico**, ad esempio `tu81` (senza README).
2. Nel repository: **Add file → Upload files**. Il caricamento dal sito accetta al massimo 100 file per volta, quindi carica in due passaggi:
   - prima tutto **tranne** la cartella `pg` (`index.html`, `data.json`, `sw.js`, `manifest.webmanifest`, `README.md`, cartelle `icons` e `tools`) → **Commit changes**;
   - poi la cartella `pg` (93 immagini) → **Commit changes**.
3. **Settings → Pages** → *Build and deployment*: Source = **Deploy from a branch**, Branch = **main**, cartella **/(root)** → Save.
4. Dopo 1-2 minuti l'app è su `https://TUONOME.github.io/tu81/`.

## Installazione su iPhone

1. Apri l'indirizzo in **Safari**.
2. **Condividi → Aggiungi alla schermata Home**.
3. Apri l'app dall'icona e vai in **Strumenti → Impostazioni e fonti**: alla voce *Uso offline* deve comparire "Tutto salvato sul dispositivo".

## Aggiornamenti

- Nuova versione dell'app o del testo: si caricano i file nuovi sul repository e si cambia `VERSION` in `sw.js` (es. `tu81-1.0.1`). All'apertura successiva con rete l'app mostra "Nuova versione disponibile → Aggiorna".
- Nuova edizione del PDF Amato–Di Fiore: con Python 3, `pdfplumber`, `Pillow` e `pdftoppm` (poppler), dalla radice del repository con il PDF salvato come `tu.pdf`:
  ```
  python3 tools/extract.py
  python3 tools/render.py
  python3 tools/build.py
  ```
  Prima vanno aggiornati gli intervalli di pagine in `tools/extract.py` (`rng`) e l'etichetta `EDITION` in `tools/build.py`. Poi bisogna controllare a campione il risultato.

## Fonte e licenza

Testo: *D.lgs. 81/08 – Testo coordinato, Rev. ottobre 2026*, a cura di G. Amato e F. Di Fiore (http://www.8108amatodifiore.it), rilasciato con licenza **Creative Commons BY-SA 4.0**. Questo progetto ne è un'opera derivata, distribuita con la stessa licenza (https://creativecommons.org/licenses/by-sa/4.0/deed.it).

Il testo non ha carattere di ufficialità: fanno fede la Gazzetta Ufficiale e Normattiva. L'app è uno strumento personale di consultazione, non ufficiale e non riconducibile all'Ispettorato Nazionale del Lavoro. Il contenuto è estratto automaticamente dal PDF: tabelle, figure e note vanno verificate sulla pagina originale quando servono a un atto. I calcoli delle somme sono un ausilio e vanno verificati.

Icone: [Icons8](https://icons8.com), licenza gratuita con obbligo di attribuzione.

Dati ATECO: ISTAT, struttura e note esplicative ATECO 2025, tavola di raccordo ATECO 2025-2022 e tabella operativa (aggiornamento 2026), licenza CC BY 4.0. Accordo Stato-Regioni rep. 59/CSR del 17/04/2025 (G.U. n. 119 del 24/05/2025): pagine in `asr/`, sintesi in `formazione.json` generata da `tools/formazione_src.py`.

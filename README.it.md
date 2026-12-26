[README.it.md](README.it.md)

# Muse Wake Word

**dev by F4k3M4n** — https://github.com/F4k3M4n

Italiano · [English](README.md)

Dici il nome del tuo assistente e il PC Windows apre Muse nel browser Chromium scelto (Brave, Chrome, Opera, Edge, Vivaldi, oppure Automatico), avvia la chiamata vocale e lascia solo l'avatar in una finestrella sul desktop.

L'audio viene elaborato **solo sul tuo PC** con [Vosk](https://alphacephei.com/vosk/): niente viene registrato e niente viene mandato su internet.

## Cosa fa

- Ascolta in locale il **nome del tuo assistente**, scelto da te al primo avvio (scrivilo come si pronuncia). Nessun nome è preimpostato; ascolta solo quel nome.
- Interfaccia e modello vocale in **italiano o inglese** (pulsanti IT/EN nella finestrella).
- **Tooltip ovunque**: passa il mouse sopra ogni pulsante o campo per vedere cosa fa, nella tua lingua. Per esempio "Tara pulsante" spiega i 5 secondi per mettere il mouse sul pulsante chiamata.
- Riusa la scheda Muse già aperta nel browser scelto e chiude le schede Muse doppie, tenendone una sola.
- Sequenza rigorosa: schede Muse doppie chiuse e verificate, pulsante chiamata aspettato finché è davvero visibile e cliccato, chiamata confermata dal microfono del browser (pulsante ancora visibile = click mancato, riprova; mai Avatar PiP senza chiamata partita), poi finestrella avatar.
- Mette l'avatar in una finestrella picture-in-picture pulita **senza barra del titolo**, nasconde il browser fuori schermo e mostra una nuvoletta solo col testo di attività vero scritto nella pagina Muse (mai messaggi di chat, mai testo generico/inventato: se la pagina non dice che sta lavorando, non compare niente).
- Mette in pausa l'ascolto da solo durante la chiamata e riprende da solo dopo. A fine chiamata la finestrella si chiude, il browser torna sullo schermo e la scheda Muse della chiamata viene chiusa.
- **Mostra <browser>** riporta il browser in qualsiasi momento; nella finestrella ci sono anche **Pausa ascolto**, **Tara pulsante** e **Reset** (se si impalla, riavvia pulito come chiuderlo e riaprirlo, senza perdere nome/lingua/browser/taratura) e **Nascondi** nella system tray di Windows: a setup completo il pannello parte nascosto nelle icone in basso a destra, click sull'icona Muse lo riapre/chiude, tasto destro menu completo (Apri pannello, Pausa/Riprendi, Reset, Mostra browser, Chiudi), la X nasconde nella tray.
- Controlli a ogni passaggio: dopo ogni chiusura verifica che Muse esista ancora; se non c'è più scheda Muse riapre muse.ai con l'URL e aspetta il pulsante; il pulsante chiamata è controllato in continuo e cliccato appena diventa visibile.
- Il pulsante GitHub apre il profilo dell'autore: https://github.com/F4k3M4n

## Requisiti

- PC Windows con microfono
- Un browser Chromium: Brave, Chrome, Opera, Edge o Vivaldi
- [Python](https://www.python.org/downloads/) con **"Add python.exe to PATH"** spuntato durante l'installazione
- Un account Muse su [muse.ai](https://muse.ai)
- Internet solo per la prima installazione (librerie + solo il modello vocale della lingua scelta, circa 50 MB)

## Installazione (passo passo)

1. Scarica ed estrai questo progetto.
2. Doppio click su **`INSTALLA.bat`**, scegli la lingua e aspetta. Installa le librerie Python e scarica SOLO il modello vocale Vosk della lingua scelta (italiano -> solo italiano, inglese -> solo inglese) e salva la lingua. Se poi cambi lingua nella finestrella, chiede di scaricare solo il modello mancante. Chiede anche se partire da solo con Windows.
3. Installa l'estensione Avatar PiP nello **stesso browser** scelto nella finestrella: Chrome `chrome://extensions`, Brave `brave://extensions`, Opera `opera://extensions`, Edge `edge://extensions`, Vivaldi `vivaldi://extensions`. Attiva **Modalità sviluppatore**, clicca **Carica estensione non pacchettizzata** e scegli la cartella **`avatar-pip`**.
4. Doppio click su **`AVVIA.bat`**. Si apre la finestrella **Muse Wake Word** in alto a sinistra sul desktop.
5. Il primo avvio ti guida: scegli **IT/EN**, scrivi il **nome del tuo assistente** come si pronuncia e premi **Salva nome**.
6. Tara il pulsante chiamata una volta: apri muse.ai nel browser scelto, premi **Tara pulsante** e metti il mouse esattamente sopra il pulsante di avvio chiamata entro 5 secondi. Non toccare il mouse finché la taratura finisce.
7. Dì il nome del tuo assistente e fai una breve pausa. La chiamata dovrebbe aprirsi da sola.

## Configurazione

Le impostazioni stanno in `config.json`, creato automaticamente (nessun nome preimpostato). Chiavi utili:

- `nome_assistente` / `parola`: nome assistente e parola ascoltata (si impostano dalla finestrella).
- `lingua`: `"it"` oppure `"en"`.
- `github_url`: pagina aperta dal pulsante GitHub (default https://github.com/F4k3M4n).
- `confidenza_minima`: soglia di riconoscimento. Più alta (0,85–0,9) = meno falsi avvii; più bassa (0,6–0,65) = ti sente più facilmente. Mai metterla a `0`.

Il tuo `config.json` personale, le immagini di taratura, i log (`muse_log.txt`) e i modelli vocali sono esclusi da `.gitignore`: non caricarli su GitHub.

## Privacy e limiti onesti

- **Solo Windows + browser Chromium** (Brave/Chrome/Opera/Edge/Vivaldi; Automatico usa quello già aperto con Muse, altrimenti il primo installato; chi aggiorna resta su Brave). Il riconoscimento vocale è locale; nessun audio viene salvato o inviato.
- Il rilevamento della chiamata guarda nel registro di Windows se il browser scelto sta usando il microfono (solo sì/no, nessun audio letto). Qualsiasi uso del microfono in quel browser mette in pausa l'ascolto.
- Il pulsante chiamata viene trovato con confronto immagine più coordinate tarate. Se muse.ai cambia aspetto, o cambi zoom/risoluzione, rifai la taratura.
- Scegli un nome che il modello vocale possa riconoscere, scritto come si pronuncia. Nomi molto insoliti possono non essere sentiti in modo affidabile.
- Il browser viene spostato quasi tutto fuori schermo, non minimizzato, così l'avatar continua a muoversi. Resta visibile una strisciolina di 120×2 pixel sopra la barra delle applicazioni.
- Progetto non ufficiale, non affiliato ad Anthropic, Muse, i produttori dei browser o Vosk.

## Versioni

Attuali: programma **v3.4**, estensione Avatar PiP **v2.8**.

## Licenza

Nessuna licenza è stata ancora scelta. Finché non viene aggiunta, tutti i diritti sono riservati all'autore.

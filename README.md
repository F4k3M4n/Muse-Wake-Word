[README.md](https://github.com/user-attachments/files/36874306/README.md)
# Muse Wake Word

**dev by F4k3M4n** — https://github.com/F4k3M4n

[Italiano](README.it.md) · English

Say your assistant's name and your Windows PC opens Muse in your chosen Chromium browser (Brave, Chrome, Opera, Edge, Vivaldi, or Automatic), starts the voice call, and leaves only the avatar in a small desktop window.

Audio is processed **only on your PC** with [Vosk](https://alphacephei.com/vosk/): nothing is recorded and nothing is sent to the internet.

## What it does

- Listens locally for **your assistant's name**, chosen by you on first run (write it as it is pronounced). No name is preset; it listens only for that name.
- Interface and speech model in **Italian or English** (IT/EN buttons in the widget).
- **Tooltips everywhere**: hover any button or field to see what it does, in your language. For example, "Calibrate button" explains the 5 seconds to put the mouse over the call button.
- Reuses an already-open Muse tab in the chosen browser and closes duplicate Muse tabs, keeping one.
- Strict sequence: duplicate Muse tabs are closed and verified, the call button is waited for until really visible and clicked, the call is confirmed from the browser microphone (button still visible = missed click, it retries; never Avatar PiP without a started call), then the avatar window opens.
- Puts the avatar in a clean picture-in-picture window **with no title bar**, hides the browser off-screen, and shows a thought bubble only with the real activity text written in the Muse page (never chat messages, never generic/invented text: if the page does not say it is working, nothing is shown).
- Pauses listening automatically during the call and resumes by itself afterwards. When the call ends, the avatar window closes, the browser comes back, and the Muse tab of the call is closed.
- **Show <browser>** brings the browser back at any time; **Pause listening**, **Calibrate button** and **Reset** and **Hide** are in the widget too (Reset restarts clean, like closing and reopening, keeping name/language/browser/calibration). Once setup is complete the panel starts hidden in the Windows system tray (bottom right): click the Muse icon to reopen/close it, right-click for the full menu (Open panel, Pause/Resume, Reset, Show browser, Close); the panel X hides it to the tray.
- Checks at every step: after every tab closing it verifies Muse still exists; if no Muse tab is left it reopens muse.ai by URL and waits for the button; the call button is checked continuously and clicked as soon as it becomes visible.
- GitHub button opens the author's profile: https://github.com/F4k3M4n

## Requirements

- Windows PC with a microphone
- A Chromium browser: Brave, Chrome, Opera, Edge or Vivaldi
- [Python](https://www.python.org/downloads/) with **"Add python.exe to PATH"** ticked during installation
- A Muse account on [muse.ai](https://muse.ai)
- Internet only for the first installation (libraries + the speech model of your chosen language only, about 50 MB)

## Install (step by step)

1. Download and extract this project.
2. Double-click **`INSTALLA.bat`**, choose your language, and wait. It installs the Python libraries and downloads ONLY the Vosk speech model of the chosen language (Italian -> only Italian, English -> only English) and saves the language. If you later switch language in the widget, it asks to download only the missing model. It also asks whether to start automatically with Windows.
3. Install the Avatar PiP extension in the **same browser** you select in the widget: Chrome `chrome://extensions`, Brave `brave://extensions`, Opera `opera://extensions`, Edge `edge://extensions`, Vivaldi `vivaldi://extensions`. Enable **Developer mode**, click **Load unpacked**, and select the **`avatar-pip`** folder.
4. Double-click **`AVVIA.bat`**. The **Muse Wake Word** widget opens at the top-left of the desktop.
5. First run guides you: choose **IT/EN**, write your **assistant name** as it is pronounced, and click **Save name**.
6. Calibrate the call button once: open muse.ai in the chosen browser, click **Calibrate button**, and put the mouse exactly over the call-start button within 5 seconds. Do not touch the mouse until calibration finishes.
7. Say your assistant's name and pause briefly. The call should open by itself.

## Configuration

Settings live in `config.json`, created automatically (no name preset). Useful keys:

- `nome_assistente` / `parola`: assistant name and listened word (set from the widget).
- `lingua`: `"it"` or `"en"`.
- `github_url`: page opened by the GitHub button (default https://github.com/F4k3M4n).
- `confidenza_minima`: recognition threshold. Higher (0.85–0.9) means fewer false starts; lower (0.6–0.65) means it hears you more easily. Never set it to `0`.

Your personal `config.json`, calibration images, logs (`muse_log.txt`), and speech models are excluded by `.gitignore`: do not commit them.

## Privacy and honest limits

- **Windows + Chromium browser only** (Brave/Chrome/Opera/Edge/Vivaldi; Automatic picks the one already open with Muse, otherwise the first installed; updating stays on Brave). Speech recognition is local; no audio is saved or sent anywhere.
- Call detection checks whether the chosen browser is using the microphone in the Windows registry (yes/no only, no audio is read). Any microphone use in that browser pauses listening.
- The call button is found by image matching plus calibrated coordinates. If muse.ai changes its layout, or you change zoom/resolution, recalibrate.
- Choose a name the speech model can recognize, written as pronounced. Very unusual names may not be heard reliably.
- The browser is moved almost completely off-screen, not minimized, so the avatar keeps moving. A tiny 120×2 pixel strip stays visible above the taskbar.
- Unofficial project, not affiliated with Anthropic, Muse, any browser vendor, or Vosk.

## Versions

Current: program **v3.4**, Avatar PiP extension **v2.8**

## License

No license has been chosen yet. Until one is added, all rights are reserved by the author.

[README.it.md](https://github.com/user-attachments/files/36874308/README.it.md)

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

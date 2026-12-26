#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Muse Wake Word v3.5 - resta in ascolto sul PC e, quando sente il nome
dell'assistente scelto nella finestrella (nessun nome di default),
apre Muse (muse.ai) nel browser Chromium scelto
(Brave, Chrome, Opera, Edge o Vivaldi; oppure automatico) e clicca il pulsante di avvio chiamata.

Privacy: l'audio e' elaborato SOLO in locale con Vosk. Nessuna registrazione
viene salvata e nessun audio viene inviato a server esterni.

Pausa automatica in chiamata: quando parte una chiamata (da "il nome scelto" o a
mano) l'ascolto si mette in pausa da solo, e quando la chiamata finisce
riprende da solo. Il rilevamento guarda nel registro di Windows se Brave
sta usando il microfono (CapabilityAccessManager): nessun audio letto,
solo "microfono in uso si'/no" per Brave. Il nostro programma usa il
microfono per ascoltare "il nome scelto", ma viene ignorato: conta solo Brave.

Scheda Muse gia' aperta: se in Brave c'e' gia' una finestra/scheda Muse
(anche solo la schermata chat, senza chiamata), viene portata davanti
QUELLA e il pulsante viene cliccato li', senza aprire un pannello nuovo.
Se la scheda Muse non e' quella attiva, il programma gira le schede
della finestra Brave (Ctrl+PagGiu') finche' il titolo della finestra
diventa quello di Muse. Solo se Muse non e' aperto da nessuna parte
apre muse.ai come prima.

Pulsante davvero disponibile: dopo aver aperto/portato davanti Muse
non clicca dopo un'attesa fissa. Cerca ripetutamente l'immagine
tarata del pulsante e clicca solo quando la trova davvero sullo
schermo: cosi' se Brave era chiuso e browser + pagina ci mettono
tempo a caricarsi, aspetta quanto serve (fino al timeout
configurabile) senza cliccare a vuoto.

Bug "trova il pulsante solo se ci metto il mouse sopra" (segnalato,
26/12/2026): la taratura catturava il pulsante con il mouse sopra
(stato hover, aspetto diverso) e la ricerca chiedeva confidence=0.85
senza opencv installato: l'eccezione faceva ripiegare sul confronto
esatto pixel per pixel, che con il mouse altrove (pulsante normale)
non combacia mai. Ora la taratura cattura ENTRAMBE le versioni
(normale con mouse spostato lontano + hover), la ricerca sposta il
mouse lontano dal pulsante, cerca prima intorno alle coordinate
tarate e poi a schermo intero, in scala di grigi e con tolleranza
configurabile se opencv e' disponibile. E se l'immagine non si
trova entro pochi secondi ma Muse e' in primo piano, caricato e
stabile, clicca alle coordinate tarate invece di aspettare il
timeout intero. Inoltre portare davanti Brave non lo smassimizza
piu' (SW_RESTORE incondizionato spostava il pulsante), e se la
ricerca della scheda Muse e' inconcludente NON si apre una scheda
nuova: si apre muse.ai solo se Brave e' chiuso o la ricerca
completa delle schede non ha trovato Muse.

Bug "Brave gia' aperto con Muse non riconosciuto" (segnalato,
26/12/2026): a freddo (Brave chiuso) tutto funzionava, ma con
Brave gia' aperto e pagina Muse gia' aperta non la riconosceva.
Il riconoscimento si fidava SOLO del titolo della scheda: se il
titolo reale non contiene "muse" (es. titolo della conversazione),
il giro delle schede non trovava mai Muse e finiva per aprire una
scheda nuova, o restava inconcludente senza cliccare. Ora l'ordine
e': 1) se il pulsante chiamata tarato e' gia' visibile sullo
schermo, clicca subito li' (il pulsante visibile E' la prova che
Muse e' davanti, qualunque titolo abbia la scheda); 2) altrimenti
porta davanti Brave e gira le schede cercando, a ogni scheda, il
titolo Muse OPPURE il pulsante visibile; 3) apre muse.ai solo se
Brave e' chiuso o il giro completo non ha trovato ne' titolo ne'
pulsante. Il log muse_log.txt registra finestre trovate
(processo + titolo esatto) ed esito di ogni passo.

Avatar PiP automatico + Brave nascosto (segnalato, 26/12/2026): appena
la chiamata si apre, il programma clicca da solo il pulsante
"Avatar PiP" dell'estensione Brave (in basso a destra nella pagina,
posizione fissa) e poi nasconde la finestra Brave, lasciando solo
la finestrella avatar sul desktop. Vale SEMPRE, in entrambi i
percorsi: Brave gia' aperto con Muse (pulsante gia' visibile o
scheda riusata) e Brave chiuso aperto dal programma (avvio a
freddo). Il click del mouse simulato a livello di sistema conta
come gesto utente per le API picture-in-picture, come gia' accade
per il click sul pulsante chiamata. L'estensione segnala l'apertura
riuscita mettendo "Avatar PiP attivo" nel titolo della scheda: il
programma lo aspetta (con riprove di click ogni pochi secondi se
l'avatar non e' ancora pronto) e nasconde Brave solo dopo la
conferma. Prima del PRIMO click aspetta qualche secondo
("ritardo_prima_avatar_pip_secondi", default 5): prova reale di
l'utente 26/12/2026, cliccando subito il video avatar non era ancora
quello giusto e in finestrella si vedeva solo un fotogramma fermo.
In piu' l'estensione stessa, prima di aprire la finestrella,
aspetta che il video stia davvero producendo fotogrammi nuovi
(currentTime che avanza); se non e' pronto non apre niente e il
programma riprova il click dopo pochi secondi.
conferma. Bug "il programma funziona pero' non mi minimizza il
browser" (segnalato, pomeriggio 26/12/2026): chiamata e Avatar PiP
funzionavano ma Brave restava visibile. Cause possibili: il
marcatore nel titolo non viene letto (titolo riscritto dal sito,
estensione non ricaricata, finestra diversa da quella cliccata)
e allora Brave non veniva MAI spostato; oppure lo spostamento
fuori schermo veniva respinto/annullato dal browser senza che il
programma se ne accorgesse (nessuna verifica dopo SetWindowPos).
Ora: se dopo "nascondi_brave_senza_conferma_secondi" (default 7)
dal primo click Avatar PiP non arriva conferma ma la chiamata e'
in corso (microfono Brave attivo) e almeno un click e' stato
fatto, Brave viene nascosto comunque (e i click si fermano, cosi'
un riclick tardivo non richiude la finestrella). Lo spostamento
viene verificato rileggendo il rettangolo della finestra: se
Brave e' tornato visibile, riprova, poi prova SetWindowPlacement,
poi riduce la finestra e la sposta in basso a destra lasciando
solo il pezzettino visibile. Ogni passo (click, titoli Brave
visti, conferma si'/no, microfono, rettangoli prima/dopo, esito)
finisce in muse_log.txt.

PERCHE' NON MINIMIZZARE (bug segnalato, 26/12/2026: "con
la nuova versione di Avatar PiP il video non si muove"): con Brave
minimizzato la pagina diventa nascosta, il browser ferma il
rendering (requestAnimationFrame e compositing) e l'avatar in
finestrella resta congelato sull'ultimo fotogramma, sia che sia
un canvas specchiato con captureStream sia che il sito smetta di
alimentare il video quando la pagina non e' visibile. A mano
funzionava perche' Brave restava aperto dietro la finestrella.
Quindi Brave NON si minimizza: si sposta quasi tutto fuori
schermo verso il basso a destra, lasciando visibile solo un
pezzettino minuscolo (120x2 pixel) nell'angolo in basso a destra
sopra la barra delle applicazioni: sul desktop si vede il desktop
e solo la finestrella avatar. La pagina resta
"visibile" per il browser, l'avatar continua a muoversi, e sul
desktop resta solo la finestrella (piu' la strisciolina).
Disattivabile con "avatar_pip_automatico": false in config.json.

Bug "Brave nascosto non si riapre piu'" (segnalato, pomeriggio
26/12/2026): Brave veniva nascosto fuori schermo, ma cliccando
la sua icona nella barra delle applicazioni si vedeva solo
l'anteprima e la finestra non tornava sullo schermo (Windows+
freccia su sulla sua tastiera alza il volume, non massimizza).
Una finestra fuori schermo non si recupera con i click normali:
Windows la "riapre" nella posizione fuori schermo dove sta.
Ora Brave nascosto e' sempre recuperabile in tre modi:
1) pulsante "Mostra Brave" nella finestrella di stato del
programma: riporta Brave sullo schermo nella posizione salvata
(anche massimizzato se lo era) e lo porta in primo piano;
2) a fine chiamata (microfono Brave libero, stesso rilevamento
della pausa automatica) Brave torna visibile da solo, se
"riporta_brave_a_fine_chiamata" e' attivo (default si');
3) se l'utente clicca l'icona Brave nella barra delle applicazioni
(o sceglie Brave con Alt+Tab) mentre e' fuori schermo, il
programma se ne accorge dal cambio di finestra in primo piano
e lo riporta sullo schermo. Attenzione al falso positivo:
appena nascosto Brave puo' essere ancora la finestra in primo
piano, quindi conta solo il passaggio di primo piano DA un'altra
finestra A Brave nascosto, dopo qualche secondo di grazia dal
nascondimento: cosi' non rimbalza subito indietro durante la
chiamata. Se il primo click sull'icona minimizza Brave (click
su finestra gia' attiva), il secondo lo riattiva fuori schermo
e a quel punto il programma lo rimette sullo schermo.
Il ripristino viene verificato rileggendo il rettangolo: se
Brave resta fuori schermo, riprova con la posizione di ripiego
e poi massimizzando. Se il programma riparte e trova Brave
ancora fuori schermo da una sessione precedente, senza
chiamata in corso lo riporta subito sullo schermo.

Bug "l'avatar sparisce e il browser non sparisce" (segnalato,
26/12/2026, versione con i tre modi di riaprire Brave): effetto
invertito, finestrella avatar da ricercare con Alt+Tab e Brave
visibile. Cause probabili, tutte nei nuovi ripristini: il
ripristino "click sull'icona Brave" si fidava di un cambio di
finestra in primo piano campionato ogni 2 secondi con soli 3
secondi di grazia: dopo il nascondimento il primo piano puo'
passare alla finestrella PiP e poi tornare a Brave da solo
(assestamento del browser, anche oltre i 3 secondi), e quel
passaggio era indistinguibile dal click dell'utente sull'icona:
Brave tornava sullo schermo durante la chiamata e il
riportarlo davanti (con il ripiego minimizza/ripristina)
mandava dietro/minimizzava la finestrella avatar. In piu' il
ripristino a fine chiamata scattava appena il microfono
risultava libero oltre il breve debounce: uno sfarfallio del
rilevamento a meta' chiamata riportava Brave davanti. E la
finestra da nascondere era la prima col marcatore nel titolo:
se la finestrella PiP porta lo stesso titolo, rischiava di
essere spostata fuori schermo LEI invece di Brave.
Correzioni: ripristino da click icona SPENTO di default (e
anche se riattivato in config, MAI durante la chiamata, con
15 secondi di grazia); a fine chiamata Brave torna solo dopo
una seconda conferma di microfono libero per alcuni secondi
(se il microfono torna in uso, ripristino annullato); la
finestra da nascondere e' sempre la finestra Brave principale
(grande), mai una finestrella piccola tipo PiP; riportare
Brave davanti non usa piu' il trucco minimizza/ripristina, che
poteva minimizzare anche la finestrella avatar. Restano
pulsante "Mostra Brave" (sempre) e ritorno a fine chiamata.
Ogni ripristino (e ogni ripristino bloccato) finisce in
muse_log.txt con motivo e tempi.

Bug "Mostra Brave mostra l'avatar, non Brave" (segnalato,
26/12/2026): "Lui calcola questo avatar come Brave, quindi
quando clicco mostra Brave mi mostra questo". La finestrella
PiP e' dello stesso processo Brave, puo' portare lo stesso
titolo col marcatore ed e' sempre in primo piano: se nessuna
finestra risultava "nascosta" (Brave ancora visibile, o
posizione salvata gia' consumata da un tentativo precedente),
"Mostra Brave" portava davanti la PRIMA finestra Brave in
ordine di schermo, cioe' proprio la finestrella avatar, e la
finestra principale non veniva mai calcolata. Ora ogni
finestra Brave viene classificata principale/PiP con piu'
segnali insieme (handle esatto salvato al nascondimento,
posizione fuori schermo, finestra proprietaria, stili
sempre-in-primo-piano/tool-window, dimensioni, titolo) e la
stessa classificazione vale per nascondimento, "Mostra
Brave", ripristino a fine chiamata e recupero all'avvio:
la finestrella avatar non viene mai scelta come Brave, e
se si vede solo lei il programma lo dice invece di mostrarla
come fosse il browser. A ogni nascondimento e a ogni
"Mostra Brave" muse_log.txt elenca le finestre Brave viste
(handle, titolo, dimensioni, posizione, classe, proprietario,
stili, classificazione) e la scelta fatta.
"""
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import tkinter as tk
import unicodedata
import webbrowser
from pathlib import Path

# Versione del programma (richiesta dell'utente 26/12/2026: numero
# chiaro e visibile, cosi' se una funzione si perde si capisce in
# che versione c'era; storico completo in LEGGIMI.txt). La v2.0 e'
# la versione confermata funzionante dall'utente il 26/12/2026; la
# v2.1 aggiunge solo il secondo click separato per la finestrella
# "assistente al lavoro" (estensione v1.6) e non nasconde piu' Brave
# senza conferma se non si vede nessuna finestrella avatar.
# v2.2: solo interfaccia verticale tipo widget da angolo desktop
# (posizione/dimensione ricordate, "sempre davanti" opzionale);
# logica identica alla v2.1 confermata funzionante dall'utente.
# v2.3: la finestrella all'avvio va sempre nell'angolo in alto
# a sinistra (richiesta dell'utente); se la trascina altrove resta
# dov'e' finche' il programma e' aperto, al prossimo avvio
# torna in alto a sinistra. Logica identica alla v2.1/v2.2.
# v2.4: a fine chiamata confermata chiude anche le finestrelle
# PiP avatar; difesa alla riattivazione:
# una PiP vecchia rimasta aperta viene chiusa prima dei click,
# cosi' non copre piu' il pulsante Avatar PiP (bug segnalato
# 26/12/2026). Con l'estensione v1.8 e' la versione perfetta di
# riferimento confermata dall'utente.
# v2.5: stessa sequenza v2.4, poi chiude anche la scheda Muse
# della chiamata (richiesta dell'utente): prima PiP, poi Brave
# riportato sullo schermo, infine Ctrl+W solo sulla scheda
# Muse identificata (finestra nascosta/marcatore/codice unico).
# Rimossa la seconda finestrella "assistente al lavoro" (non
# funzionava): niente secondo click, niente marcatore
# "+ lavoro". Con l'estensione v1.9 la finestrella avatar si
# intitola "il nome scelto" e mostra la nuvoletta "sta lavorando".
# v2.6: correzioni su prova sul campo della v2.5+v1.9 (titolo
# finestrella restava "Muse AI", nuvoletta con messaggi di
# chat e presente a riposo, schede Muse doppie non piu'
# chiuse). Il programma rinomina la finestrella PiP in
# "il nome scelto" da Windows (SetWindowText) e la tiene rinominata
# durante la chiamata, anche con PiP classica. Chiusura
# doppioni piu' robusta: porta davanti la finestra da tenere
# se non e' in primo piano, aspetta il marcatore scheda
# dell'estensione e, se la scheda attiva e' Muse senza
# codice, chiude comunque le altre schede Muse col codice
# tenendo quella attiva. Con l'estensione v2.0 la nuvoletta
# mostra solo lo stato di attivita' corrente della pagina
# (es. "Verificando programma 2.5"), mai messaggi, e sparisce
# a riposo. Resto identico alla v2.4+v1.8 perfetta.
# v2.7: titolo finestrella ancora "Muse AI" su prova sul campo
# (v2.6+v2.1). Cause probabili: la scritta visibile nella
# barra della PiP la disegna Brave dai metadati media/titolo
# della pagina (SetWindowText cambia solo il titolo Windows),
# e una Document PiP grande senza proprietario/tool-window
# veniva classificata principale e mai rinominata. Ora:
# l'estensione v2.2 legge il nome dell'assistente mostrato
# in alto nella pagina Muse (per l'utente "il nome scelto", per un altro
# il suo nome; ripiego "il nome scelto" solo se non si trova), lo
# mette nei metadati media e nel marcatore
# "<nome> | Avatar PiP attivo"; il programma ricava il nome
# dal marcatore (niente nome fisso), rinomina TUTTE le
# finestre PiP candidate (anche grandi/topmost, anche
# figlie col titolo "Muse AI"), verifica il titolo dopo e
# riapplica ogni secondo in chiamata, con diagnostica in
# muse_log.txt (finestre viste, tentativi, titolo dopo).
# v2.8: l'utente sceglie la finestrella SENZA barra del titolo
# come strada principale (nel titolo gli appariva "Muse AI"
# / il link, e il nome NON deve stare come etichetta dentro
# la finestrella). L'estensione v2.3 toglie l'etichetta
# interna, mette il nome assistente in titolo pagina +
# metadati media prima di aprire (titolo vero) e aggiunge
# controlli a comparsa al passaggio del mouse (chiusura,
# microfono, fine chiamata) + trascinamento dall'avatar.
# Il programma toglie la barra del titolo (WS_CAPTION) da
# tutte le finestre PiP candidate, anche col titolo-link
# "muse.ai", e rinomina comunque la finestra col nome:
# finestrella pulita, solo avatar e nuvoletta.
# v2.9: programma per tutti (richiesta dell'utente): campo "Nome
# assistente" nella finestrella widget, salvato in config.json
# (nome_assistente + parola), grammatica Vosk ricostruita con
# quel nome + distrattori e ascolto solo di quella parola.
# Per l'utente resta nessun nome di default, senza dover fare niente
# e senza perdere taratura/config. Titolo e testi del widget
# seguono il nome scelto; "dev by F4k3M4n" resta. Rimossa
# "Prova apertura" (utente: non funziona), "Pausa ascolto"
# resta; pulsanti/interfaccia piu' curati. Logica confermata
# invariata: click chiamata, PiP senza barra, nuvoletta,
# schede doppie, chiusura scheda/PiP a fine chiamata,
# widget alto-sinistra, Mostra Brave, Tara, Chiudi,
# Sempre davanti. Estensione non toccata.
# v3.0: progetto per tutti / GitHub (richiesta dell'utente):
# interfaccia italiano/inglese con scelta semplice IT/EN
# salvata in config ("lingua"), modello vocale e distrattori
# della lingua scelta, firma "dev by F4k3M4n",
# pulsante GitHub nella finestrella collegato al
# profilo dell'autore ("github_url" in config.json). README italiano/inglese e pacchetto
# pulito senza config personale/taratura/log. Resto
# confermato invariato.
# v3.1: firma corretta "dev by F4k3M4n" e pulsante GitHub
# collegato a https://github.com/F4k3M4n. Il programma si
# chiama "Muse Wake Word" (titolo finestrella e nome in
# fondo): il nome scelto dall'utente resta solo la parola
# di attivazione. Tooltip bilingui su ogni pulsante/campo
# (passa il mouse sopra: spiega cosa fa, es. "Tara
# pulsante"). Pacchetto pubblico generico: nessun nome
# preimpostato, al primo avvio chiede lingua e nome
# assistente e guida alla taratura; chi aggiorna conserva
# nome, lingua e taratura dalla propria config. File e log
# rinominati con Muse (muse_wake_word.py, muse_log.txt,
# con migrazione del vecchio log).
# v3.5: repository GitHub creata (26/12/2026): pulsante
# GitHub e link nei README puntano alla repository del
# progetto https://github.com/F4k3M4n/Muse-Wake-Word
# invece che al profilo dell'autore. Chi aggiorna con la
# vecchia config (github_url = profilo) viene migrato da
# solo al link della repository, senza toccare nome,
# lingua, browser o taratura; un github_url personalizzato
# diverso resta com'e'. Resto confermato invariato,
# estensione invariata v2.8.
# v3.4: correzioni da prova reale (26/12/2026): controlli a
# ogni passaggio (dopo chiusura scheda/doppie verifica che
# Muse esista ancora; se non c'e' piu' scheda Muse riapre
# muse.ai con l'URL e aspetta il pulsante; prima di ogni
# click verifica finestra/scheda/pulsante; se qualcosa manca
# recupera invece di fermarsi, log chiaro). Pulsante chiama
# controllato in continuo e rapido (polling stretto, click
# appena visibile) come nelle versioni precedenti: via le
# attese fisse lunghe v3.3 (stabilita'/ripiego coordinate
# tornati rapidi). Tasto RESET nella finestrella: riavvia il
# programma pulito come chiuderlo e riaprirlo, senza perdere
# nome/lingua/browser/taratura. Icona nelle icone nascoste
# di Windows (system tray, pystray): click apre/chiude il
# pannello, menu con Apri pannello/Pausa-Riprendi/Reset/
# Mostra browser/Chiudi; pannello nascosto di default a
# configurazione completa, X lo nasconde nella tray.
# Estensione invariata v2.8.
# v3.3: correzioni da prova reale GitHub (26/12/2026):
# installer scarica SOLO il modello della lingua scelta (cambio
# lingua nel programma: chiede e scarica solo quello mancante);
# sequenza rigorosa: schede doppie chiuse e verificate, poi
# attesa pulsante chiama davvero visibile (timeout lungo),
# click, conferma chiamata dal microfono (se il pulsante e'
# ancora visibile il click e' mancato: riprova, mai Avatar PiP
# senza chiamata partita), attesa secondi giusti, Avatar PiP.
# Schede doppie: attese vere a ogni cambio titolo, riprove e
# verifica di chiusura, log dei titoli visti, mai non-Muse.
# Estensione v2.8: nuvoletta SOLO col testo di attivita' vero
# scritto nella pagina Muse, niente testo generico/inventato.
# v3.2: browser Chromium per tutti (richiesta dell'utente):
# Brave, Chrome, Opera, Edge e Vivaldi. Scelta nella
# finestrella o automatica, salvata in config ("browser");
# chi aggiorna da una versione precedente resta su Brave
# con nome, lingua e taratura conservati. Riuso scheda,
# schede doppie, nascondi/mostra, PiP senza barra e
# microfono in uso generalizzati al browser scelto.
VERSIONE = "3.5"
NOME_PROGRAMMA = "Muse Wake Word"
FIRMA = "dev by F4k3M4n"
GITHUB_URL = "https://github.com/F4k3M4n/Muse-Wake-Word"
# Link usato fino alla v3.4 (profilo autore): migrato da solo
# alla repository in carica_config, vedi migra_url_github.
GITHUB_URL_VECCHIO_PROFILO = "https://github.com/F4k3M4n"

# Browser Chromium supportati (v3.2). Ordine = preferenza in
# modalita' automatica quando nessuno e' gia' aperto con Muse.
BROWSERS = {
    "brave": {
        "nome": "Brave", "exe": ("brave.exe",),
        "titoli": ("brave",), "microfono": ("brave.exe",),
        "percorsi": (("ProgramFiles", r"BraveSoftware\Brave-Browser\Application\brave.exe"),
                     ("ProgramFiles(x86)", r"BraveSoftware\Brave-Browser\Application\brave.exe"),
                     ("LOCALAPPDATA", r"BraveSoftware\Brave-Browser\Application\brave.exe")),
        "estensioni": "brave://extensions",
    },
    "chrome": {
        "nome": "Chrome", "exe": ("chrome.exe",),
        "titoli": ("google chrome", "chrome"), "microfono": ("chrome.exe",),
        "percorsi": (("ProgramFiles", r"Google\Chrome\Application\chrome.exe"),
                     ("ProgramFiles(x86)", r"Google\Chrome\Application\chrome.exe"),
                     ("LOCALAPPDATA", r"Google\Chrome\Application\chrome.exe")),
        "estensioni": "chrome://extensions",
    },
    "opera": {
        "nome": "Opera", "exe": ("opera.exe",),
        "titoli": ("opera gx", "opera"), "microfono": ("opera.exe",),
        "percorsi": (("LOCALAPPDATA", r"Programs\Opera\opera.exe"),
                     ("LOCALAPPDATA", r"Programs\Opera GX\opera.exe"),
                     ("ProgramFiles", r"Opera\opera.exe")),
        "estensioni": "opera://extensions",
    },
    "edge": {
        "nome": "Edge", "exe": ("msedge.exe",),
        "titoli": ("microsoft edge", "edge"), "microfono": ("msedge.exe",),
        "percorsi": (("ProgramFiles(x86)", r"Microsoft\Edge\Application\msedge.exe"),
                     ("ProgramFiles", r"Microsoft\Edge\Application\msedge.exe")),
        "estensioni": "edge://extensions",
    },
    "vivaldi": {
        "nome": "Vivaldi", "exe": ("vivaldi.exe",),
        "titoli": ("vivaldi",), "microfono": ("vivaldi.exe",),
        "percorsi": (("LOCALAPPDATA", r"Vivaldi\Application\vivaldi.exe"),
                     ("ProgramFiles", r"Vivaldi\Application\vivaldi.exe")),
        "estensioni": "vivaldi://extensions",
    },
}
BROWSER_ORDINE = tuple(BROWSERS)
# Browser attivo adesso: "brave" finche' la config non dice
# altro (chi aggiorna resta su Brave); "auto" = qualsiasi
# Chromium. Lo aggiornano carica_config e la finestrella.
_BROWSER_SELEZIONATO = "brave"


def normalizza_browser(valore):
    """Id browser da config/interfaccia: auto/brave/chrome/
    opera/edge/vivaldi. Alias comuni accettati; sconosciuto
    o vuoto = automatico."""
    testo = str(valore or "").strip().lower()
    alias = {"": "auto", "automatico": "auto", "automatic": "auto",
             "google chrome": "chrome", "microsoft edge": "edge",
             "opera gx": "opera"}
    testo = alias.get(testo, testo)
    return testo if testo == "auto" or testo in BROWSERS else "auto"


def browser_selezionato():
    return _BROWSER_SELEZIONATO


def applica_browser(cfg, valore):
    """Imposta il browser in cfg e come attivo, senza toccare
    nome, lingua o taratura. Ritorna l'id normalizzato."""
    global _BROWSER_SELEZIONATO
    scelto = normalizza_browser(valore)
    cfg["browser"] = scelto
    _BROWSER_SELEZIONATO = scelto
    return scelto


def nome_browser(browser=None):
    """Nome da mostrare: 'Brave', 'Chrome', ... o 'browser'
    in automatico (pulsante 'Mostra browser')."""
    scelto = normalizza_browser(
        _BROWSER_SELEZIONATO if browser is None else browser)
    return "browser" if scelto == "auto" else BROWSERS[scelto]["nome"]


def browser_da_processo(processo):
    """Id browser dal percorso/nome eseguibile, o None."""
    if not processo:
        return None
    nome = processo.replace("\\", "/").rstrip("/").split("/")[-1].lower()
    for bid, dati in BROWSERS.items():
        if nome in dati["exe"] or (bid == "brave" and "brave" in nome):
            return bid
    return None


def browser_da_titolo(titolo):
    """Id browser dal suffisso titolo finestra ('- Chrome',
    '- Microsoft Edge', ...), o None."""
    titolo_norm = (titolo or "").strip().lower()
    for bid, dati in BROWSERS.items():
        for suffisso in dati["titoli"]:
            if titolo_norm == suffisso or re.search(
                    r"[-\u2013\u2014]\s*" + re.escape(suffisso) + r"\s*$",
                    titolo_norm):
                return bid
    return None


def browser_da_finestra(titolo, processo):
    return browser_da_processo(processo) or browser_da_titolo(titolo)


def rileva_browser(finestre):
    """Browser Chromium in esecuzione dalle finestre viste,
    in ordine di preferenza. finestre: [(hwnd,titolo,processo)]."""
    visti = {browser_da_finestra(t, pr) for _h, t, pr in finestre}
    return [b for b in BROWSER_ORDINE if b in visti]


def percorsi_candidati_browser(browser, env=None):
    """Percorsi installazione noti del browser su Windows."""
    env = os.environ if env is None else env
    scelto = normalizza_browser(browser)
    if scelto == "auto":
        return []
    candidati = []
    for variabile, relativo in BROWSERS[scelto]["percorsi"]:
        radice = env.get(variabile) or {
            "ProgramFiles": r"C:\Program Files",
            "ProgramFiles(x86)": r"C:\Program Files (x86)",
        }.get(variabile, "")
        if radice:
            candidati.append(os.path.join(radice, relativo))
    return candidati


BASE = Path(__file__).resolve().parent
CONFIG_PATH = BASE / "config.json"
# Posizione/dimensione della finestrella: file a parte, cosi' non
# si tocca mai config.json (li' ci sono le coordinate tarate).
FINESTRA_PATH = BASE / "finestra.json"
MODEL_DIR = BASE / "modello"
TEMPLATE_PATH = BASE / "pulsante.png"          # pulsante normale (no hover)
TEMPLATE_HOVER_PATH = BASE / "pulsante_hover.png"  # pulsante con mouse sopra
LOG_PATH = BASE / "muse_log.txt"
LOG_PATH_VECCHIO = BASE / ("jarvis" + "_log.txt")  # nome fino alla v3.0, migrato a muse_log.txt

DEFAULT_CONFIG = {
    # Nome dell'assistente scelto dall'utente e parola ascoltata.
    # Vuoti di proposito: nessun nome preimpostato. Al primo
    # avvio il programma chiede lingua e nome; chi aggiorna da
    # una versione precedente conserva nome e taratura dalla
    # propria config.json.
    "nome_assistente": "",
    "parola": "",
    # Lingua interfaccia e modello vocale: "it" o "en".
    # Vuota = primo avvio, viene chiesta nella finestrella.
    "lingua": "",
    # Repository GitHub del progetto, aperta dal pulsante GitHub.
    "github_url": "https://github.com/F4k3M4n/Muse-Wake-Word",
    # Browser Chromium: "auto" (quello gia' aperto con Muse,
    # altrimenti il primo installato tra Brave/Chrome/Opera/
    # Edge/Vivaldi) oppure un nome preciso. Chi aggiorna da
    # una versione precedente senza questa chiave resta su
    # Brave (vedi carica_config).
    "browser": "auto",
    # Icona system tray Windows (v3.4): pannello nascosto di
    # default a configurazione completa; click icona lo
    # apre/chiude, menu con tutte le funzioni.
    "nascondi_in_tray": True,
    "url": "https://muse.ai",
    "cooldown_secondi": 10,
    # Soglia sulla confidenza della parola scelta nel risultato FINALE.
    # Mai 0: con la grammatica ristretta il riconoscitore tende a forzare
    # quasi ogni parlato sulla parola scelta, e senza soglia parte con qualsiasi
    # parola. Se parte troppo spesso alza (0.85-0.9), se non ti sente
    # abbassa (0.6-0.65).
    "confidenza_minima": 0.75,
    "versione_config": 4,
    # Vecchia attesa fissa dopo l'apertura: non decide piu' il click
    # (ora si aspetta che il pulsante compaia davvero). Resta come
    # attesa minima nel ripiego senza immagine tarata, vedi sotto.
    "attesa_dopo_apertura_secondi": 4,
    # --- attesa attiva del pulsante chiamata ---
    # Dopo aver aperto/portato davanti Muse, cerca l'immagine tarata
    # del pulsante ogni tot secondi e clicca solo quando la trova.
    # Il timeout copre l'avvio a freddo di Brave + caricamento pagina.
    "attesa_pulsante_timeout_secondi": 120,
    "controllo_pulsante_secondi": 0.1,
    # Tolleranza del confronto immagine (0-1). Usata solo se opencv
    # e' installato (INSTALLA.bat lo installa); senza, il confronto e'
    # esatto ma in scala di grigi e con entrambe le immagini tarate
    # (normale + hover), e resta il ripiego sulle coordinate qui sotto.
    "confidenza_immagine_pulsante": 0.8,
    # Se l'immagine non si trova entro questi secondi MA Muse e' in
    # primo piano, caricato e stabile, clicca alle coordinate tarate
    # invece di aspettare tutto il timeout. 0 = mai ripiego rapido.
    "attesa_fallback_coordinate_secondi": 10,
    # Per quanto la finestra Muse deve restare pronta in continuazione
    # prima del click alle coordinate (niente click durante un cambio
    # scheda o mentre la pagina si sta ancora sistemando).
    "stabilita_finestra_secondi": 1.0,
    # La ricerca immagine guarda prima in questa regione (raggio in
    # pixel) intorno alle coordinate tarate, poi a schermo intero.
    "raggio_ricerca_pulsante_pixel": 240,
    # Dimensioni finestra Brave al momento della taratura: se alla
    # attivazione la finestra ha dimensioni molto diverse, le
    # coordinate tarate non sono affidabili e il ripiego sulle
    # coordinate viene saltato (resta la ricerca immagine).
    "finestra_taratura_larghezza": None,
    "finestra_taratura_altezza": None,
    # Ripiego SENZA immagine tarata (pulsante.png mancante): aspetta
    # che la finestra Muse sia in primo piano e che siano passati
    # almeno questi secondi, poi clicca alle coordinate tarate.
    # None = usa "attesa_dopo_apertura_secondi" (anche dalla vecchia
    # config dell'utente, se l'aveva alzata).
    "attesa_minima_coordinate_secondi": None,
    "click_x": None,                   # coordinate tarate (calibrazione)
    "click_y": None,
    "usa_coordinate_se_non_trova": True,
    "percorso_browser": "",            # vuoto = ricerca automatica
    "percorso_brave": "",              # vecchia chiave, solo Brave
    # --- scheda Muse gia' aperta in Brave ---
    # Se Muse e' gia' aperto (finestra o scheda non attiva), porta
    # davanti quello invece di aprire un pannello nuovo.
    "cerca_scheda_muse": True,
    # Quante schede girare al massimo per finestra Brave cercando Muse.
    "max_schede_da_cercare": 20,
    # Attesa dopo ogni cambio scheda, per leggere il nuovo titolo.
    "attesa_cambio_scheda_secondi": 0.25,
    # --- pausa automatica durante la chiamata ---
    "pausa_automatica_chiamata": True,
    # Dopo l'attivazione, quanto aspettare che Brave inizi a usare il
    # microfono prima di concludere che la chiamata non e' partita.
    "attesa_rilevamento_chiamata_secondi": 45,
    # v3.3 sequenza rigorosa: dopo il click chiamata si aspetta la
    # conferma dal microfono del browser prima di Avatar PiP.
    # Se dopo attesa_pulsante_dopo_click_secondi il pulsante
    # chiamata e' ancora visibile, il click e' mancato (pulsante
    # non ancora disponibile): si riclicca, fino a
    # tentativi_click_chiamata volte. Avatar PiP MAI senza
    # conferma di chiamata partita.
    "conferma_chiamata_timeout_secondi": 45,
    "attesa_pulsante_dopo_click_secondi": 10,
    "tentativi_click_chiamata": 3,
    # Se il rilevamento dal registro non e' disponibile, dopo
    # un'attivazione l'ascolto resta in pausa per questo tempo.
    "pausa_fallback_secondi": 600,
    # La chiamata e' "finita" solo se il microfono risulta libero
    # in continuazione per almeno questi secondi (anti-sfarfallio).
    "fine_chiamata_debounce_secondi": 3,
    "controllo_chiamata_secondi": 2,   # ogni quanto controllare
    # Sicurezza: dopo tot minuti di pausa continua riprende comunque
    # (0 = nessun limite). Evita di restare in pausa per sempre se
    # il rilevamento si blocca.
    "pausa_massima_minuti": 180,
    # --- Avatar PiP automatico + Brave nascosto ---
    # Appena la chiamata si apre (Brave gia' aperto con Muse oppure
    # Brave chiuso aperto dal programma: sempre), clicca da solo il
    # pulsante "Avatar PiP" dell'estensione e nasconde Brave
    # (fuori schermo, NON minimizzato: minimizzato l'avatar si
    # congela), lasciando solo la finestrella avatar sul desktop.
    # false = niente automatismo: Brave resta visibile e Avatar PiP
    # si clicca a mano come prima.
    "avatar_pip_automatico": True,
    # Dopo la conferma Avatar PiP, sposta Brave fuori schermo
    # (non minimizzato e non chiuso: la chiamata resta attiva e
    # l'avatar continua a muoversi). false = lascia Brave visibile
    # dietro la finestrella avatar.
    "nascondi_brave_dopo_pip": True,
    # Secondi da aspettare DOPO il click chiamata prima di cliccare
    # Avatar PiP: subito il video avatar non e' ancora quello giusto
    # e in finestrella si vede solo un fotogramma fermo (prova di
    # l'utente 26/12/2026). Se l'avatar resta fermo alza a 7-8.
    "ritardo_prima_avatar_pip_secondi": 5,
    # Quanto aspettare in totale che l'avatar compaia e la
    # finestrella si apra, riprovando il click ogni tot secondi.
    "attesa_avatar_pip_secondi": 30,
    "riprova_click_avatar_pip_secondi": 3,
    # Schede Muse doppie (richiesta dell'utente 26/12/2026): se ci
    # sono altre schede Muse aperte, chiudile tutte e tienine
    # una sola, quella attiva/con la chiamata. Si chiudono solo
    # schede col marcatore unico dell'estensione v1.6 nel titolo
    # ("Muse·xxxxxx — ...", l'estensione gira solo su muse.ai):
    # schede non-Muse mai toccate. Con chiamata gia' in corso
    # non si chiude niente. false = lascia le schede come sono.
    "chiudi_schede_muse_doppie": True,
    # Ripiego se la conferma "Avatar PiP attivo" nel titolo non
    # arriva (bug segnalato 26/12/2026 pomeriggio: Avatar PiP funzionava
    # ma Brave restava visibile): dopo questi secondi dal PRIMO
    # click Avatar PiP, se la chiamata e' in corso (microfono Brave
    # attivo), Brave viene nascosto comunque e i click si fermano
    # (un riclick tardivo richiuderebbe la finestrella). 0 = mai:
    # nasconde solo con la conferma nel titolo.
    "nascondi_brave_senza_conferma_secondi": 7,
    # --- Brave nascosto sempre recuperabile (bug segnalato 26/12/2026:
    # cliccando l'icona Brave nella barra si vedeva solo
    # l'anteprima e la finestra fuori schermo non si riapriva) ---
    # A fine chiamata (microfono Brave libero) Brave torna da
    # solo sullo schermo, nella posizione salvata. false = resta
    # nascosto finche' non premi "Mostra Brave" nella finestrella
    # o non dici di nuovo "il nome scelto".
    "riporta_brave_a_fine_chiamata": True,
    # Seconda conferma prima di riportare Brave a fine chiamata:
    # dopo la fine rilevata (microfono libero oltre il debounce),
    # il microfono deve restare libero ancora questi secondi.
    # Se torna in uso, era uno sfarfallio a meta' chiamata e il
    # ripristino viene annullato: Brave resta nascosto e
    # l'avatar resta davanti (bug segnalato 26/12/2026: "l'avatar
    # sparisce e il browser non sparisce").
    "conferma_fine_chiamata_brave_secondi": 6,
    # Se clicchi l'icona Brave nella barra delle applicazioni (o
    # scegli Brave con Alt+Tab) mentre e' fuori schermo, il
    # programma lo riporta sullo schermo. SPENTO di default dal
    # 26/12/2026: il cambio di primo piano dopo il nascondimento
    # (finestrella PiP, assestamento del browser) era
    # indistinguibile dal click dell'utente e Brave tornava visibile
    # durante la chiamata coprendo l'avatar. Anche se lo
    # riattivi (true), durante la chiamata non scatta mai: per
    # riaprire Brave in chiamata c'e' il pulsante "Mostra Brave".
    "ripristina_brave_se_cliccato": False,
    # A fine chiamata confermata (microfono Brave libero oltre
    # debounce + seconda conferma) chiudi anche le finestrelle
    # PiP avatar (bug segnalato 26/12/2026:
    # chiusa la chiamata senza toccare il mouse, la PiP restava
    # aperta e alla chiamata dopo copriva il pulsante Avatar
    # PiP, cosi' il programma non riusciva a cliccarlo).
    # false = le finestrelle restano aperte a fine chiamata.
    "chiudi_pip_a_fine_chiamata": True,
    # A fine chiamata confermata, dopo aver chiuso le
    # finestrelle PiP e riportato Brave sullo schermo, chiudi
    # anche la scheda Muse della chiamata (richiesta dell'utente
    # 26/12/2026). Solo quella scheda: finestra Brave nascosta
    # durante la chiamata / marcatore Avatar PiP / codice
    # unico "Muse·xxxxxx" nel titolo; schede non-Muse mai
    # toccate e mai con chiamata in corso. Alla prossima
    # attivazione "il nome scelto" muse.ai si riapre da solo a
    # freddo. false = la scheda Muse resta aperta.
    "chiudi_scheda_muse_a_fine_chiamata": True,
}


# Parole italiane comuni (e alcune dal suono simile a "il nome scelto") messe
# nella grammatica come alternative: senza, il riconoscitore puo' solo
# scegliere tra "il nome scelto" e [unk] e forza quasi ogni parlato su "il nome scelto".
# Con le alternative, il parlato normale ha dove "andare" senza attivare.
PAROLE_DISTRATTORI_EN = [
    "hello", "okay", "yes", "no", "thanks", "well", "wait",
    "look", "listen", "tell", "good", "ready", "hey", "oh", "ah",
    "mom", "now", "later", "before", "why", "how", "what",
    "where", "when", "who", "this", "that", "done", "go",
    "come", "see", "already", "right", "please", "sorry",
]

PAROLE_DISTRATTORI = [
    "ciao", "okay", "sì", "no", "grazie", "allora", "ecco", "aspetta",
    "guarda", "senti", "dimmi", "bene", "pronto", "ehi", "oh", "ah",
    "eh", "mamma", "adesso", "dopo", "prima", "perché", "come", "cosa",
    "dove", "quando", "chi", "questo", "quello", "fatto", "vai",
    "andiamo", "vediamo", "già", "giro", "giovedì", "giardino",
    "servizio", "avviso", "visto", "giusto", "giugno",
]


def normalizza_nome_assistente(nome):
    """Valida il nome scelto e ritorna (nome_da_mostrare, parola).

    La parola ascoltata e' il nome in minuscolo, con trattini e
    apostrofi ridotti a spazi: supporta anche nomi di due parole.
    Solo lettere (con accenti), spazi, apostrofi e trattini: cifre
    e simboli non sono parole che Vosk puo' riconoscere in modo
    affidabile. None se il nome non e' utilizzabile."""
    if not isinstance(nome, str):
        return None
    display = re.sub(r"\s+", " ", nome.replace("\u2019", "'")).strip()
    if not (2 <= len(display) <= 30):
        return None
    if not re.fullmatch(r"[^\W\d_]+(?:[ '\-][^\W\d_]+)*",
                        display, flags=re.UNICODE):
        return None
    parola = re.sub(r"\s+", " ",
                    display.lower().replace("-", " ")
                    .replace("'", " ")).strip()
    if len(parola.replace(" ", "")) < 2 or parola == "unk":
        return None
    if display.islower() or display.isupper():
        display = display.title()
    return display, parola


def nome_assistente_da_config(cfg):
    """(nome da mostrare, parola ascoltata) dalla config.
    ("", "") se nessun nome e' stato scelto: primo avvio."""
    return (normalizza_nome_assistente(cfg.get("nome_assistente"))
            or normalizza_nome_assistente(cfg.get("parola"))
            or ("", ""))


def configurazione_completa(cfg):
    """True se lingua e nome assistente sono gia' scelti:
    niente guida di primo avvio."""
    return (str(cfg.get("lingua") or "").lower() in ("it", "en")
            and bool(nome_assistente_da_config(cfg)[1]))


def applica_nome_assistente(cfg, nome):
    """Imposta nome + parola in cfg senza toccare il resto
    (taratura compresa). Ritorna (nome, parola) o None."""
    normalizzato = normalizza_nome_assistente(nome)
    if normalizzato is None:
        return None
    cfg["nome_assistente"], cfg["parola"] = normalizzato
    return normalizzato


def normalizza_lingua(lingua):
    return "en" if str(lingua or "").lower().startswith("en") else "it"


def grammatica(parola, lingua="it"):
    """Grammatica Vosk: parola chiave + distrattori della
    lingua scelta + [unk]."""
    normalizzato = normalizza_nome_assistente(parola)
    chiave = normalizzato[1] if normalizzato else ""
    distrattori = (PAROLE_DISTRATTORI_EN
                   if normalizza_lingua(lingua) == "en"
                   else PAROLE_DISTRATTORI)
    parole = ([chiave] if chiave else []) + [p for p in distrattori
                         if p != chiave] + ["[unk]"]
    return json.dumps(parole, ensure_ascii=False)


def percorso_modello(lingua):
    """Cartella modello Vosk per la lingua. Italiano: anche la
    vecchia cartella "modello" delle versioni precedenti, cosi'
    l'utente non deve riscaricare niente. None se manca."""
    if normalizza_lingua(lingua) == "en":
        candidato = BASE / "modello-en"
        return candidato if candidato.exists() else None
    for candidato in (BASE / "modello-it", MODEL_DIR):
        if candidato.exists():
            return candidato
    return None


# Modelli Vosk per lingua (v3.3): l'installer scarica SOLO
# quello della lingua scelta; se poi si cambia lingua nel
# programma e manca, si scarica solo quello mancante.
MODELLI_VOSK = {
    "it": ("modello-it", "vosk-model-small-it-0.22.zip",
           "https://alphacephei.com/vosk/models/"
           "vosk-model-small-it-0.22.zip"),
    "en": ("modello-en", "vosk-model-small-en-us-0.15.zip",
           "https://alphacephei.com/vosk/models/"
           "vosk-model-small-en-us-0.15.zip"),
}


def info_modello(lingua):
    """(cartella, nome zip, URL) del modello della lingua."""
    cartella, zip_nome, url = MODELLI_VOSK[normalizza_lingua(lingua)]
    return BASE / cartella, zip_nome, url


def scarica_modello(lingua, segnala=None, apri_url=None):
    """Scarica SOLO il modello Vosk della lingua data (v3.3).

    Ritorna la cartella del modello. Se e' gia' presente non
    scarica niente. Estrazione sicura (niente percorsi fuori
    dalla cartella temporanea) e verifica am/final.mdl prima
    di dichiarare successo."""
    presente = percorso_modello(lingua)
    if presente is not None:
        return presente
    cartella, zip_nome, url = info_modello(lingua)
    zip_path = BASE / zip_nome
    tmp = BASE / "modello_tmp"
    if segnala is not None:
        segnala("download %s" % zip_nome)
    if apri_url is None:
        import urllib.request
        apri_url = urllib.request.urlopen
    with apri_url(url) as risposta, open(zip_path, "wb") as out:
        while True:
            blocco = risposta.read(1024 * 256)
            if not blocco:
                break
            out.write(blocco)
    try:
        import shutil
        import zipfile
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        with zipfile.ZipFile(zip_path) as archivio:
            for nome in archivio.namelist():
                destinazione = (tmp / nome).resolve()
                if tmp.resolve() not in destinazione.parents \
                        and destinazione != tmp.resolve():
                    raise ValueError("percorso non sicuro nello zip")
            archivio.extractall(tmp)
        radici = [d for d in tmp.iterdir() if d.is_dir()]
        sorgente = radici[0] if len(radici) == 1 else tmp
        if cartella.exists():
            shutil.rmtree(cartella)
        shutil.move(str(sorgente), str(cartella))
        if not (cartella / "am" / "final.mdl").exists():
            raise ValueError("modello scaricato incompleto")
        return cartella
    finally:
        try:
            zip_path.unlink()
        except OSError:
            pass
        try:
            import shutil
            if tmp.exists():
                shutil.rmtree(tmp)
        except OSError:
            pass


# Vecchio link segnaposto (fino alla v3.0): se resta in una
# config vecchia, viene sostituito col profilo reale.
GITHUB_URL_PLACEHOLDER = "https://github.com/USERNAME/REPOSITORY"


def url_github_valido(url):
    """URL GitHub reale (profilo o repository) o None."""
    url = str(url or "").strip()
    if not url or url == GITHUB_URL_PLACEHOLDER:
        return None
    if not re.fullmatch(
            r"https://github\.com/[^\s/]+(?:/[^\s/]+)?/?", url):
        return None
    return url.rstrip("/")


# Testi interfaccia italiano/inglese (v3.0).
TESTI_UI = {
    "it": {
        "sempre_davanti": "Sempre davanti",
        "avvio": "Avvio...",
        "nome_assistente": "NOME ASSISTENTE",
        "pronuncia": "Scrivilo come si pronuncia",
        "salva_nome": "Salva nome",
        "mostra_brave": "\u25a3  Mostra %s",
        "pausa": "\u23f8  Pausa ascolto",
        "riprendi": "\u25b6  Riprendi ascolto",
        "tara": "\u25ce  Tara pulsante",
        "reset": "\u21bb  Reset",
        "nascondi_tray": "\u25be  Nascondi",
        "apri_pannello": "Apri pannello",
        "chiudi_pannello": "Chiudi pannello",
        "tray_nascosto": "Pannello nascosto nella tray: clicca l'icona Muse in basso a destra per riaprirlo.",
        "reset_in_corso": "Reset: riavvio il programma...",
        "reset_dettaglio": "Stato pulito come chiuderlo e riaprirlo. Nome, lingua, browser e taratura restano.",
        "chiudi": "\u2715  Chiudi",
        "github": "GitHub",
        "pausa_manuale": "Ascolto in pausa (manuale)",
        "chiamata_in_corso": "Chiamata in corso, ascolto in pausa",
        "chiamata_dettaglio": "Quando chiudi la chiamata, riprendo "
                              "ad ascoltare da solo e il browser torna "
                              "sullo schermo.",
        "avvio_chiamata": "Avvio chiamata, ascolto in pausa",
        "in_ascolto": "In ascolto: di' \u00ab%s\u00bb",
        "nome_non_valido": "Nome non valido",
        "nome_non_valido_dettaglio":
            "Usa solo lettere, spazi, apostrofi o trattini "
            "(almeno 2 lettere), scritto come si pronuncia.",
        "gia_ascolto": "Ascolto gia' solo \u00ab%s\u00bb.",
        "nome_non_salvato": "Nome non salvato",
        "ora_ascolto": "Ora ascolto solo \u00ab%s\u00bb.",
        "github_da_inserire": "Link GitHub da inserire",
        "github_da_inserire_dettaglio":
            "Metti il link esatto in config.json, chiave "
            "\"github_url\".",
        "modello_mancante": "Modello vocale mancante",
        "modello_mancante_dettaglio":
            "Manca il modello vocale di questa lingua: "
            "esegui INSTALLA.bat scegliendo questa lingua, "
            "oppure accetta il download quando te lo chiedo.",
        "modello_scarica_titolo": "Scaricare il modello vocale?",
        "modello_scarica_dettaglio":
            "Per questa lingua manca il modello vocale "
            "(circa 50 MB, solo questo). Lo scarico ora?",
        "modello_scaricando": "Scarico il modello vocale...",
        "modello_scaricato": "Modello vocale pronto.",
        "modello_download_fallito": "Download modello fallito",
        "librerie_mancanti": "Mancano le librerie",
        "installa_prima": "Esegui prima INSTALLA.bat (%s)",
        "errore_modello": "Errore modello vocale",
        "errore_microfono": "Errore microfono",
        "audio_locale": "Audio elaborato solo sul PC, niente "
                        "viene salvato.",
        "ultimo_sentito": "Ultimo sentito",
        "confidenza": "confidenza",
        "soglia": "soglia",
        "setup_lingua_titolo": "Benvenuto / Welcome",
        "setup_lingua_dettaglio": "1) Scegli la lingua con IT/EN in alto. / Choose your language with IT/EN above.",
        "setup_nome_titolo": "Come si chiama il tuo assistente?",
        "setup_nome_dettaglio": "2) Scrivi il suo nome qui sotto, come si pronuncia, e premi Salva nome. Ascoltero' solo quella parola.",
        "setup_tara_titolo": "Ultimo passo: tara il pulsante",
        "setup_tara_dettaglio": "3) Scegli il browser qui sotto, apri muse.ai in quel browser, premi Tara pulsante e metti il mouse sul pulsante di avvio chiamata entro 5 secondi.",
        "scegli_lingua_prima": "Scegli prima la lingua / Choose language first",
        "tara_conto": "Taratura: metti il mouse sul pulsante chiamata... %d",
        "tara_fatto": "Pulsante tarato (%d, %d)",
        "tara_fatto_dettaglio": "Catturato con e senza mouse sopra. Ora di' \u00ab%s\u00bb per provare.",
        "tara_fallita": "Taratura fallita",
        "tip_lingua": "Scegli la lingua dell'interfaccia e del riconoscimento vocale: IT italiano, EN inglese.",
        "tip_stato": "Stato del programma: in ascolto, in pausa o chiamata in corso. Sotto trovi l'ultimo dettaglio utile.",
        "tip_nome": "Nome del tuo assistente, scritto come si pronuncia. Il programma ascolta solo questa parola per avviare la chiamata.",
        "tip_salva_nome": "Salva il nome: da ora il programma ascolta solo questa parola, senza riavvio.",
        "tip_mostra": "Riporta %s sullo schermo. Durante la chiamata il browser e' nascosto fuori schermo e resta solo l'avatar.",
        "browser": "BROWSER",
        "browser_auto": "Automatico",
        "tip_browser": "Browser Chromium da usare: Brave, Chrome, Opera, Edge o Vivaldi. Automatico usa quello gia' aperto con Muse, altrimenti il primo installato. Installa l'estensione Avatar PiP nello stesso browser.",
        "tip_pausa": "Mette in pausa l'ascolto: dire il nome non avvia la chiamata finche' non premi Riprendi ascolto.",
        "tip_riprendi": "Riprende ad ascoltare il nome dell'assistente.",
        "tip_tara": "Insegna al programma dove cliccare: premi, poi metti il mouse esattamente sul pulsante di avvio chiamata in muse.ai entro 5 secondi e non toccare il mouse finche' finisce. Da rifare se cambi zoom, risoluzione o se muse.ai cambia aspetto.",
        "tip_reset": "Se il programma si impalla, Reset lo riavvia pulito come chiuderlo e riaprirlo: ascolto riattivo, niente pausa bloccata. Nome, lingua, browser e taratura restano salvati.",
        "tip_tray": "Nasconde il pannello nelle icone nascoste di Windows in basso a destra (system tray). Il programma resta in ascolto: clicca l'icona Muse nella tray per riaprire il pannello, tasto destro per il menu con Pausa, Reset, Mostra browser e Chiudi.",
        "tip_chiudi": "Chiude il programma: smette di ascoltare il nome. La chiamata in corso non viene toccata.",
        "tip_github": "Apre la repository GitHub del progetto (dev by F4k3M4n) nel browser.",
        "tip_sempre": "Tiene questa finestrella sopra le altre finestre, cosi' resta visibile nell'angolo del desktop.",
    },
    "en": {
        "sempre_davanti": "Always on top",
        "avvio": "Starting...",
        "nome_assistente": "ASSISTANT NAME",
        "pronuncia": "Write it as it is pronounced",
        "salva_nome": "Save name",
        "mostra_brave": "\u25a3  Show %s",
        "pausa": "\u23f8  Pause listening",
        "riprendi": "\u25b6  Resume listening",
        "tara": "\u25ce  Calibrate button",
        "reset": "\u21bb  Reset",
        "nascondi_tray": "\u25be  Hide",
        "apri_pannello": "Open panel",
        "chiudi_pannello": "Close panel",
        "tray_nascosto": "Panel hidden in the tray: click the Muse icon at the bottom right to reopen it.",
        "reset_in_corso": "Reset: restarting the program...",
        "reset_dettaglio": "Clean state, like closing and reopening it. Name, language, browser and calibration are kept.",
        "chiudi": "\u2715  Close",
        "github": "GitHub",
        "pausa_manuale": "Listening paused (manual)",
        "chiamata_in_corso": "Call in progress, listening paused",
        "chiamata_dettaglio": "When you end the call, listening "
                              "resumes by itself and the browser comes "
                              "back on screen.",
        "avvio_chiamata": "Starting call, listening paused",
        "in_ascolto": "Listening: say \u00ab%s\u00bb",
        "nome_non_valido": "Invalid name",
        "nome_non_valido_dettaglio":
            "Use only letters, spaces, apostrophes or hyphens "
            "(at least 2 letters), written as pronounced.",
        "gia_ascolto": "Already listening only for \u00ab%s\u00bb.",
        "nome_non_salvato": "Name not saved",
        "ora_ascolto": "Now listening only for \u00ab%s\u00bb.",
        "github_da_inserire": "GitHub link not set yet",
        "github_da_inserire_dettaglio":
            "Put the exact link in config.json, key "
            "\"github_url\".",
        "modello_mancante": "Speech model missing",
        "modello_mancante_dettaglio":
            "The speech model for this language is missing: "
            "run INSTALLA.bat choosing this language, or "
            "accept the download when asked.",
        "modello_scarica_titolo": "Download the speech model?",
        "modello_scarica_dettaglio":
            "The speech model for this language is missing "
            "(about 50 MB, only this one). Download it now?",
        "modello_scaricando": "Downloading the speech model...",
        "modello_scaricato": "Speech model ready.",
        "modello_download_fallito": "Model download failed",
        "librerie_mancanti": "Libraries missing",
        "installa_prima": "Run INSTALLA.bat first (%s)",
        "errore_modello": "Speech model error",
        "errore_microfono": "Microphone error",
        "audio_locale": "Audio is processed only on this PC; "
                        "nothing is saved.",
        "ultimo_sentito": "Last heard",
        "confidenza": "confidence",
        "soglia": "threshold",
        "setup_lingua_titolo": "Welcome / Benvenuto",
        "setup_lingua_dettaglio": "1) Choose your language with IT/EN above. / Scegli la lingua con IT/EN in alto.",
        "setup_nome_titolo": "What is your assistant called?",
        "setup_nome_dettaglio": "2) Write its name below, as it is pronounced, and click Save name. I will listen only for that word.",
        "setup_tara_titolo": "Last step: calibrate the button",
        "setup_tara_dettaglio": "3) Choose the browser below, open muse.ai in that browser, click Calibrate button and put the mouse over the call-start button within 5 seconds.",
        "scegli_lingua_prima": "Choose language first / Scegli prima la lingua",
        "tara_conto": "Calibration: put the mouse over the call button... %d",
        "tara_fatto": "Button calibrated (%d, %d)",
        "tara_fatto_dettaglio": "Captured with and without hover. Now say \u00ab%s\u00bb to try it.",
        "tara_fallita": "Calibration failed",
        "tip_lingua": "Choose the interface and speech-recognition language: IT Italian, EN English.",
        "tip_stato": "Program status: listening, paused, or call in progress. The latest useful detail is shown below.",
        "tip_nome": "Your assistant's name, written as it is pronounced. The program listens only for this word to start the call.",
        "tip_salva_nome": "Save the name: from now on the program listens only for this word, no restart needed.",
        "tip_mostra": "Bring %s back on screen. During the call the browser is hidden off-screen and only the avatar remains.",
        "browser": "BROWSER",
        "browser_auto": "Automatic",
        "tip_browser": "Chromium browser to use: Brave, Chrome, Opera, Edge or Vivaldi. Automatic uses the one already open with Muse, otherwise the first installed. Install the Avatar PiP extension in the same browser.",
        "tip_pausa": "Pause listening: saying the name will not start a call until you click Resume listening.",
        "tip_riprendi": "Resume listening for the assistant's name.",
        "tip_tara": "Teach the program where to click: click here, then put the mouse exactly over the call-start button in muse.ai within 5 seconds and do not touch the mouse until it finishes. Redo it if you change zoom, resolution, or muse.ai changes layout.",
        "tip_reset": "If the program gets stuck, Reset restarts it clean, like closing and reopening it: listening active again, no stuck pause. Name, language, browser and calibration stay saved.",
        "tip_tray": "Hide the panel into the Windows system tray at the bottom right. The program keeps listening: click the Muse tray icon to reopen the panel, right-click for the menu with Pause, Reset, Show browser and Close.",
        "tip_chiudi": "Close the program: it stops listening for the name. A call in progress is not touched.",
        "tip_github": "Open the project GitHub repository (dev by F4k3M4n) in the browser.",
        "tip_sempre": "Keep this little window above other windows, so it stays visible in the desktop corner.",
    },
}


def testo_ui(lingua, chiave):
    return TESTI_UI[normalizza_lingua(lingua)][chiave]


# Frasi di dettaglio generate dalla logica in italiano:
# traduzione per l'interfaccia inglese (v3.0).
_TRADUZIONI_DETTAGLIO_EN = [
    ("Chiamata finita: browser riportato sullo schermo, scheda "
     "Muse chiusa, ascolto ripreso.",
     "Call ended: browser is back on screen, Muse tab closed, "
     "listening resumed."),
    ("Chiamata finita: browser riportato sullo schermo, ascolto "
     "ripreso.",
     "Call ended: browser is back on screen, listening resumed."),
    ("Chiamata finita: ascolto ripreso.",
     "Call ended: listening resumed."),
    ("Non ho rilevato la chiamata: ascolto ripreso.",
     "I did not detect the call: listening resumed."),
    ("Pausa a tempo finita: ascolto ripreso.",
     "Timed pause over: listening resumed."),
    ("Pausa massima raggiunta: ascolto ripreso.",
     "Maximum pause reached: listening resumed."),
    ("Browser era rimasto fuori schermo: riportato sullo schermo.",
     "Browser had been left off-screen: brought back on screen."),
    ("browser riportato sullo schermo.",
     "Brave brought back on screen."),
    ("scheda Muse chiusa", "Muse tab closed"),
    ("Ultimo sentito", "Last heard"),
    ("confidenza", "confidence"),
    ("soglia", "threshold"),
]


def traduci_dettaglio(testo, lingua):
    if normalizza_lingua(lingua) != "en" or not testo:
        return testo
    for italiano, inglese in _TRADUZIONI_DETTAGLIO_EN:
        testo = testo.replace(italiano, inglese)
    return testo


def decisione_attivazione(risultato, parola, soglia):
    """Decide se un risultato FINALE Vosk deve attivare la chiamata.

    Attiva solo se tra le parole riconosciute c'e' esattamente la parola
    chiave con confidenza >= soglia. [unk] e le altre parole non
    attivano mai; se la confidenza manca, non attiva (prima mancante
    valeva 1.0 e con soglia 0.0 partiva con qualsiasi parola).
    Ritorna (attiva, confidenza_della_parola_o_None)."""
    normalizzato = normalizza_nome_assistente(parola)
    if normalizzato is None:
        return False, None
    cercate = normalizzato[1].split()
    parole = risultato.get("result", []) or []
    for inizio in range(len(parole) - len(cercate) + 1):
        gruppo = parole[inizio:inizio + len(cercate)]
        if [(w.get("word") or "").lower() for w in gruppo] != cercate:
            continue
        confidenze = [w.get("conf") for w in gruppo]
        if any(conf is None for conf in confidenze):
            return False, None
        conf = min(confidenze)
        return conf >= float(soglia), conf
    return False, None


def migra_config(cfg, raw):
    """Aggiorna una config vecchia senza perdere la taratura.

    La versione 1 aveva confidenza_minima 0.0 (il bug: partiva con
    qualsiasi parola). Se l'utente sostituisce solo muse_wake_word.py
    tenendo la sua config.json con la taratura, la soglia vecchia
    resterebbe 0.0: qui viene portata al nuovo default una volta sola.
    Ritorna True se cfg e' cambiata e va salvata."""
    versione = raw.get("versione_config", 1)
    if versione >= 4:
        return False
    cambiata = False
    if versione < 2 and not cfg.get("confidenza_minima"):
        cfg["confidenza_minima"] = DEFAULT_CONFIG["confidenza_minima"]
        cambiata = True
    if versione < 3:
        # Timeout lungo a freddo resta; ripiego/stabilita' sono
        # tornati rapidi in v3.4 (come prima della v3.3).
        if raw.get("attesa_pulsante_timeout_secondi") == 60:
            cfg["attesa_pulsante_timeout_secondi"] = \
                DEFAULT_CONFIG["attesa_pulsante_timeout_secondi"]
            cambiata = True
    if versione == 3:
        # v3.4: via le attese fisse lunghe introdotte in v3.3
        # (controllo pulsante 0,5s, ripiego coordinate 30s,
        # stabilita' 4s): pulsante controllato in continuo e
        # rapido, click appena visibile. Solo i valori uguali
        # ai default v3.3 vengono aggiornati: scelte
        # personalizzate e taratura restano intatte.
        for chiave, vecchio in (
                ("controllo_pulsante_secondi", 0.5),
                ("attesa_fallback_coordinate_secondi", 30),
                ("stabilita_finestra_secondi", 4.0)):
            if raw.get(chiave) == vecchio:
                cfg[chiave] = DEFAULT_CONFIG[chiave]
                cambiata = True
    cfg["versione_config"] = 4
    return True


def migra_url_github(cfg):
    """v3.5: vecchio link GitHub (segnaposto o profilo autore,
    usato fino alla v3.4) -> repository del progetto. Un
    github_url personalizzato diverso resta com'e'. Ritorna
    True se cfg e' cambiata e va salvata."""
    url = str(cfg.get("github_url") or "").strip().rstrip("/")
    if url in (GITHUB_URL_PLACEHOLDER, GITHUB_URL_VECCHIO_PROFILO):
        cfg["github_url"] = GITHUB_URL
        return True
    return False


def carica_config():
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        try:
            raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            cfg.update(raw)
            # Nome assistente: se la config vecchia ha solo
            # "parola", il nome da mostrare deriva da quella;
            # se ha il nome, la parola ascoltata deriva dal nome.
            # Per l'utente (nessun nome salvato, parola "il nome scelto")
            # resta tutto com'era, taratura compresa.
            if "nome_assistente" in raw:
                if not applica_nome_assistente(
                        cfg, raw.get("nome_assistente")):
                    applica_nome_assistente(cfg, raw.get("parola"))
            elif "parola" in raw:
                applica_nome_assistente(cfg, raw.get("parola"))
            # Browser (v3.2): config vecchia senza chiave =
            # utente esistente su Brave, resta Brave senza
            # toccare nome/lingua/taratura. Config nuova o
            # generica senza nome: automatico.
            if "browser" in raw:
                applica_browser(cfg, raw.get("browser"))
            elif any(raw.get(k) for k in
                     ("nome_assistente", "parola",
                      "click_x", "percorso_brave")):
                applica_browser(cfg, "brave")
                salva_config(cfg)
            else:
                applica_browser(cfg, "auto")
            # Vecchio link GitHub (segnaposto/profilo) ->
            # repository del progetto (v3.5), taratura intatta.
            cambiata = migra_url_github(cfg)
            if migra_config(cfg, raw):
                cambiata = True
            if cambiata:
                salva_config(cfg)  # click_x/click_y restano quelli tarati
        except Exception:
            pass
    else:
        applica_browser(cfg, cfg.get("browser"))
    return cfg


def salva_config(cfg):
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False),
                           encoding="utf-8")


# --- finestrella widget: posizione/dimensione ricordate ---
# Solo interfaccia (v2.2): stato salvato in finestra.json, mai in
# config.json, cosi' la taratura dell'utente non viene toccata.
FINESTRA_LARGHEZZA = 232
FINESTRA_ALTEZZA = 712


def posizione_finestra_valida(x, y, larghezza, altezza,
                              schermo_larghezza, schermo_altezza):
    """Riporta (x, y, larghezza, altezza) sempre dentro lo schermo:
    se la posizione salvata era su un monitor che non c'e' piu' o
    fuori schermo, la finestrella rientra invece di sparire."""
    larghezza = max(200, min(int(larghezza or FINESTRA_LARGHEZZA),
                             max(200, schermo_larghezza)))
    altezza = max(692, min(int(altezza or FINESTRA_ALTEZZA),
                           max(692, schermo_altezza)))
    x = max(0, min(int(x), max(0, schermo_larghezza - larghezza)))
    y = max(0, min(int(y), max(0, schermo_altezza - altezza)))
    return x, y, larghezza, altezza


FINESTRA_MARGINE = 12  # margine dall'angolo in alto a sinistra


def posizione_avvio_finestra(schermo_larghezza, schermo_altezza,
                             larghezza, altezza):
    """Posizione di avvio (v2.3, richiesta dell'utente): sempre
    nell'angolo in alto a sinistra, con un piccolo margine dal
    bordo. Dimensione ricordata, posizione no: se l'utente trascina
    la finestrella altrove resta dov'e' finche' il programma e'
    aperto, ma al prossimo avvio torna in alto a sinistra."""
    x, y, larghezza, altezza = posizione_finestra_valida(
        FINESTRA_MARGINE, FINESTRA_MARGINE, larghezza, altezza,
        schermo_larghezza, schermo_altezza)
    return x, y, larghezza, altezza


def carica_stato_finestra(schermo_larghezza, schermo_altezza):
    """Stato finestrella da finestra.json: dimensione e "sempre
    davanti" ricordati; la posizione all'avvio e' sempre in
    alto a sinistra (v2.3), quella salvata viene ignorata."""
    stato = {"x": FINESTRA_MARGINE,
             "y": FINESTRA_MARGINE,
             "larghezza": FINESTRA_LARGHEZZA,
             "altezza": FINESTRA_ALTEZZA,
             "sempre_davanti": False}
    try:
        raw = json.loads(FINESTRA_PATH.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            stato.update({k: raw[k] for k in
                          ("larghezza", "altezza", "sempre_davanti")
                          if k in raw})
    except Exception:
        pass
    x, y, larghezza, altezza = posizione_avvio_finestra(
        schermo_larghezza, schermo_altezza,
        stato["larghezza"], stato["altezza"])
    stato.update(x=x, y=y, larghezza=larghezza, altezza=altezza,
                 sempre_davanti=bool(stato["sempre_davanti"]))
    return stato


def salva_stato_finestra(stato):
    try:
        FINESTRA_PATH.write_text(
            json.dumps(stato, indent=2, ensure_ascii=False),
            encoding="utf-8")
    except Exception:
        pass  # la posizione e' un comfort: mai bloccare il programma


def contiene_parola(testo, parola):
    """True se la parola chiave compare come parola intera nel testo."""
    if not testo:
        return False
    return re.search(r"\b" + re.escape(parola.lower()) + r"\b",
                     testo.lower()) is not None


def cooldown_scaduto(ultima_attivazione, adesso, cooldown):
    return (adesso - ultima_attivazione) >= cooldown


def microfono_browser_in_uso_da_voci(voci, browser=None):
    """voci: [(nome_chiave, last_used_start, last_used_stop)] dal registro.
    True se una voce del browser scelto (o di qualsiasi Chromium
    in automatico) ha start > 0 e stop == 0 (in uso adesso).
    Le voci di altri programmi (incluso questo) vengono ignorate."""
    scelto = normalizza_browser(
        _BROWSER_SELEZIONATO if browser is None else browser)
    ids = BROWSER_ORDINE if scelto == "auto" else (scelto,)
    token = [t for bid in ids for t in BROWSERS[bid]["microfono"]]
    for nome, start, stop in voci:
        nome_norm = (nome or "").lower()
        if start and not stop and any(t in nome_norm for t in token):
            return True
    return False


def microfono_brave_in_uso_da_voci(voci, browser=None):
    """Nome storico: ora vale per il browser scelto."""
    return microfono_browser_in_uso_da_voci(voci, browser)


def _normalizza_titolo(titolo):
    """Minuscolo, senza accenti e con punteggiatura ridotta a spazi:
    cosi' 'Muse', 'MUSE.AI', 'Muse — Brave' e varianti con trattini
    diversi si riconoscono tutti allo stesso modo."""
    testo = unicodedata.normalize("NFKD", titolo or "")
    testo = "".join(c for c in testo if not unicodedata.combining(c))
    testo = re.sub(r"[^a-z0-9]+", " ", testo.lower())
    return " " + testo.strip() + " "


# Titoli noti della pagina Muse (normalizzati). "muse" da solo copre
# gia' "Muse", "muse.ai" e "Muse AI"; la lista resta per chiarezza e
# per eventuali titoli futuri senza la parola muse.
TITOLI_MUSE_NOTI = (" muse ", " muse ai ")


def e_titolo_muse(titolo):
    """True se il titolo di finestra/scheda sembra quello di Muse:
    cerca "muse" in qualsiasi parte del titolo, senza distinzione
    di maiuscole, accenti o tipo di trattino. ATTENZIONE: il titolo
    reale della scheda puo' NON contenere "muse" (es. titolo della
    conversazione): per questo il riconoscimento non si fida solo
    del titolo, ma cerca anche il pulsante chiamata visibile."""
    normalizzato = _normalizza_titolo(titolo)
    return any(t in normalizzato for t in TITOLI_MUSE_NOTI)


def e_finestra_browser(titolo, processo, browser=None):
    """True se la finestra e' del browser scelto (o di un
    Chromium qualsiasi in automatico). Processo eseguibile
    prima, suffisso titolo come ripiego."""
    scelto = normalizza_browser(
        _BROWSER_SELEZIONATO if browser is None else browser)
    trovato = browser_da_finestra(titolo, processo)
    if trovato:
        return scelto == "auto" or trovato == scelto
    if not processo:
        titolo_norm = (titolo or "").strip().lower()
        ids = BROWSER_ORDINE if scelto == "auto" else (scelto,)
        return any(nome in titolo_norm for bid in ids
                   for nome in BROWSERS[bid]["titoli"])
    return False


def e_finestra_brave(titolo, processo, browser=None):
    """Nome storico: ora vale per il browser scelto."""
    return e_finestra_browser(titolo, processo, browser)


def piano_apertura(finestre, browser=None):
    """Decide come arrivare a Muse senza aprire pannelli nuovi.

    finestre: [(hwnd, titolo, processo)] delle finestre visibili.
    Ritorna (azione, hwnd_o_lista):
    - ("esistente", hwnd): una finestra mostra gia' Muse come scheda
      attiva -> porta davanti quella, niente nuova apertura.
    - ("cerca_schede", [hwnd, ...]): Il browser e' aperto ma Muse non e'
      la scheda attiva -> gira le schede di quelle finestre cercando
      Muse; solo se non si trova si apre muse.ai.
    - ("apri_nuova", None): nessuna finestra Brave -> apri muse.ai."""
    brave = []
    for hwnd, titolo, processo in finestre:
        # "Muse" nel titolo conta solo se la finestra e' Brave (o se
        # il processo non e' leggibile): una cartella o un documento
        # con "muse" nel nome non e' la scheda Muse.
        if e_titolo_muse(titolo) and (not processo
                                      or e_finestra_brave(titolo, processo, browser)):
            return "esistente", hwnd
        if e_finestra_brave(titolo, processo, browser):
            brave.append(hwnd)
    if brave:
        return "cerca_schede", brave
    return "apri_nuova", None


def piano_attivazione(pulsante_visibile, finestre):
    """Ordine robusto all'attivazione (bug segnalato 26/12/2026: Brave
    gia' aperto con Muse non riconosciuto dal solo titolo):
    1. ("clicca_subito", None): il pulsante chiamata tarato e' gia'
       visibile sullo schermo -> Muse e' davanti, clicca li' senza
       guardare titoli e senza aprire niente.
    2. Altrimenti piano_apertura(): finestra Muse attiva, oppure
       giro schede Brave (cercando titolo O pulsante a ogni scheda),
       oppure apertura muse.ai se Brave e' chiuso."""
    if pulsante_visibile:
        return "clicca_subito", None
    return piano_apertura(finestre)


def deve_aprire_nuova_scheda(esito_ricerca):
    """True solo se aprire muse.ai in una scheda nuova e' giustificato:
    Brave chiuso ("nessuna_finestra") o ricerca completa delle schede
    senza trovare Muse ("non_trovata_completa"). Se la ricerca e'
    inconcludente (finestra non portata in primo piano, giro schede
    non completato) NON si apre niente: Muse potrebbe gia' esserci,
    e una scheda nuova era proprio il bug segnalato."""
    return esito_ricerca in ("nessuna_finestra", "non_trovata_completa")


def muse_presente(finestre, pulsante_visibile=False, browser=None):
    """True se Muse esiste ancora davvero (v3.4): pulsante
    chiamata visibile, oppure una finestra del browser scelto
    col titolo Muse/marcatore scheda/Avatar PiP. Serve dopo
    ogni chiusura (scheda chiamata, doppie): se Muse non
    c'e' piu', va riaperto con l'URL invece di fermarsi."""
    if pulsante_visibile:
        return True
    for _hwnd, titolo, processo in finestre or []:
        if (e_titolo_muse(titolo) or id_scheda_muse(titolo)
                or e_titolo_avatar_pip(titolo)) and (
                not processo
                or e_finestra_browser(titolo, processo, browser)):
            return True
    return False


def decidi_recupero(esito_apertura, presente, click_ok=None):
    """Prossimo passo quando qualcosa manca (v3.4).
    Ritorna "click" (Muse c'e': aspetta/clicca il pulsante),
    "riapri_url" (Muse non c'e' piu': riapri muse.ai),
    "riprova_apertura" (ricerca inconcludente ma Muse
    potrebbe esserci: ricontrolla) oppure "ferma" (Muse c'e'
    ma il pulsante non si trova: taratura, niente doppioni)."""
    if click_ok:
        return "ferma"
    if presente:
        return "ferma" if click_ok is False else "click"
    if esito_apertura == "non_trovata" and click_ok is None:
        return "riprova_apertura"
    return "riapri_url"


def comando_riavvio(eseguibile, script, argv=()):
    """Comando per riavviare il programma pulito (tasto Reset,
    v3.4): stesso Python e stesso file, senza --selftest.
    Nome/lingua/browser/taratura restano in config.json."""
    argomenti = [a for a in (argv or ()) if a != "--selftest"]
    return [str(eseguibile), str(script)] + argomenti


def deve_partire_nascosto(cfg, tray_disponibile,
                          piattaforma=None):
    """Pannello nascosto nella tray all'avvio (v3.4) solo se:
    Windows, tray disponibile, opzione attiva e configurazione
    completa con pulsante tarato. Al primo avvio/setup il
    pannello resta visibile, cosi' nessuno resta bloccato."""
    if piattaforma is None:
        piattaforma = sys.platform
    return bool(piattaforma == "win32" and tray_disponibile
                and cfg.get("nascondi_in_tray", True)
                and configurazione_completa(cfg)
                and cfg.get("click_x") is not None)


def voci_menu_tray(lingua, pausa_manuale=False,
                   pannello_visibile=True, browser_nome="Brave"):
    """Etichette menu tray nella lingua scelta (v3.4)."""
    return {
        "pannello": testo_ui(
            lingua, "chiudi_pannello" if pannello_visibile
            else "apri_pannello"),
        "pausa": testo_ui(
            lingua, "riprendi" if pausa_manuale else "pausa"),
        "reset": testo_ui(lingua, "reset"),
        "mostra": testo_ui(lingua, "mostra_brave") % browser_nome,
        "chiudi": testo_ui(lingua, "chiudi"),
    }


def titoli_debug(finestre, max_titoli=8):
    """Riassunto dei titoli visti, per finestrella/log se la ricerca
    della scheda Muse fallisce: senza, da fuori non si capisce perche'."""
    titoli = []
    for _hwnd, titolo, _processo in finestre:
        titolo = (titolo or "").strip()
        if titolo:
            titoli.append(titolo[:60])
    if not titoli:
        return "nessuna finestra con titolo"
    extra = "" if len(titoli) <= max_titoli else (
        " (+%d altre)" % (len(titoli) - max_titoli))
    return "; ".join(titoli[:max_titoli]) + extra


def punto_lontano(x, y, larghezza, altezza, margine=30):
    """Angolo dello schermo piu' lontano dal pulsante: dove parcheggiare
    il mouse per togliere l'hover dal pulsante prima di cercarlo o di
    catturarne l'immagine normale in taratura."""
    angoli = [(margine, margine), (larghezza - margine, margine),
              (margine, altezza - margine),
              (larghezza - margine, altezza - margine)]
    return max(angoli, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)


def regione_ricerca(x, y, raggio, larghezza, altezza):
    """Regione (left, top, width, height) intorno alle coordinate
    tarate, tagliata ai bordi dello schermo; None se non ha senso."""
    if x is None or y is None or not raggio or raggio <= 0:
        return None
    left = max(0, int(x - raggio))
    top = max(0, int(y - raggio))
    right = min(int(larghezza), int(x + raggio))
    bottom = min(int(altezza), int(y + raggio))
    if right - left < 10 or bottom - top < 10:
        return None
    return (left, top, right - left, bottom - top)


def coordinate_affidabili(cfg, larghezza_finestra, altezza_finestra):
    """Le coordinate tarate valgono solo se la finestra Brave ha circa
    le stesse dimensioni della taratura (massimizzata allora e adesso,
    per esempio). Senza dimensioni registrate (vecchia taratura) o
    senza misura attuale non si puo' verificare: affidabili."""
    tw = cfg.get("finestra_taratura_larghezza")
    th = cfg.get("finestra_taratura_altezza")
    if not tw or not th or not larghezza_finestra or not altezza_finestra:
        return True
    return (abs(int(tw) - int(larghezza_finestra)) <= 8
            and abs(int(th) - int(altezza_finestra)) <= 8)


def cerca_scheda_muse_dettaglio(leggi_titolo, cambia_scheda, max_schede,
                                attesa_secondi=0.25, dormi=time.sleep,
                                pulsante_visibile=None, log=None):
    """Gira le schede di una finestra Brave finche' trova Muse.

    Muse e' trovato se il titolo della scheda e' quello di Muse
    OPPURE se il pulsante chiamata tarato e' visibile sullo schermo
    (pulsante_visibile, se data): il titolo reale della scheda puo'
    non contenere "muse" (titolo della conversazione), e fidarsi
    solo del titolo era il bug "Brave gia' aperto con Muse non
    riconosciuto". Il controllo pulsante si fa anche sulla scheda
    di partenza, prima di girare: se Muse e' gia' la scheda attiva
    non si tocca niente.
    Ritorna (trovata, giro_completo).

    giro_completo True solo se si e' tornati alla scheda di partenza
    dopo aver visto titoli diversi: solo allora "Muse non c'e'" e'
    certo. Se il titolo non cambia mai (una scheda sola, schede
    omonime, o Ctrl+PagGiu' non arrivato a Brave) o si sbatte contro
    il limite, giro_completo e' False: ricerca inconcludente, e non
    si deve aprire una scheda nuova come se Muse non ci fosse.
    Eccezione: con una scheda sola e titolo che non cambia, se il
    pulsante non e' visibile il giro resta inconcludente apposta.

    Dopo ogni cambio scheda aspetta che il titolo cambi davvero
    (controlli ripetuti fino a ~1 secondo): su un PC lento 0,25s
    fissi possono non bastare, e leggere il titolo vecchio faceva
    saltare la scheda Muse o chiudere il giro troppo presto."""
    def muse_qui(titolo):
        if e_titolo_muse(titolo):
            return True
        return bool(pulsante_visibile and pulsante_visibile())

    titolo_iniziale = leggi_titolo()
    if log is not None:
        log("ricerca scheda Muse: partenza titolo=%r"
            % (titolo_iniziale,))
    if muse_qui(titolo_iniziale):
        return True, True
    titolo_precedente = titolo_iniziale
    visto_diverso = False
    for passo in range(max(0, int(max_schede))):
        cambia_scheda()
        # Attesa vera del cambio titolo (v3.3): su PC lento
        # 0,25s fissi non bastano e la scheda Muse veniva
        # saltata leggendo il titolo vecchio.
        titolo = _attendi_cambio_titolo(
            leggi_titolo, titolo_precedente, attesa_secondi, dormi)
        if log is not None:
            log("ricerca scheda Muse: passo %d titolo=%r"
                % (passo + 1, titolo))
        if muse_qui(titolo):
            return True, True
        if titolo != titolo_iniziale:
            visto_diverso = True
        elif visto_diverso:
            return False, True  # tornati alla partenza: giro completo
        titolo_precedente = titolo
    return False, False


def cerca_scheda_muse(leggi_titolo, cambia_scheda, max_schede,
                      attesa_secondi=0.25, dormi=time.sleep,
                      pulsante_visibile=None):
    """Come cerca_scheda_muse_dettaglio, ma ritorna solo trovata."""
    trovata, _completo = cerca_scheda_muse_dettaglio(
        leggi_titolo, cambia_scheda, max_schede,
        attesa_secondi=attesa_secondi, dormi=dormi,
        pulsante_visibile=pulsante_visibile)
    return trovata


# Marcatore scheda Muse dell'estensione v1.6: prefisso titolo
# "Muse·xxxxxx — " con codice unico per scheda. Solo le schede
# con questo prefisso possono essere chiuse come doppioni: una
# scheda non-Muse con "muse" nel titolo non viene mai chiusa.
_RE_MARCATORE_SCHEDA = re.compile(
    r"^\s*Muse[\u00b7.\-]\s*([A-Za-z0-9]{4,8})\s*[\u2014\-|]",
    re.IGNORECASE)


def id_scheda_muse(titolo):
    """Codice unico della scheda Muse dal titolo finestra, o None
    se la scheda non ha il marcatore dell'estensione (non-Muse o
    estensione vecchia: in quel caso non si chiude niente)."""
    m = _RE_MARCATORE_SCHEDA.match(titolo or "")
    return m.group(1).lower() if m else None


def _attendi_cambio_titolo(leggi_titolo, precedente, attesa, dormi,
                           timeout_secondi=1.0):
    """Aspetta che il titolo cambi davvero, controllando in
    continuo e rapido (v3.4: prima dormiva 0,25s a ogni
    controllo e richiedeva due letture stabili a 0,25s di
    distanza, fino a 3s a scheda: il giro schede/doppie
    rallentava tutto e il pulsante sembrava aspettato a
    lungo). Ora: controllo subito, poi ogni 0,05s, ritorno
    appena il titolo e' cambiato e stabile su due letture
    rapide; timeout breve se non cambia (scheda unica,
    titoli uguali o cambio non arrivato: decide chi chiama).
    `attesa` resta accettata per compatibilita' ma non
    rallenta piu' il controllo."""
    passo = 0.05
    controlli = max(2, int(float(timeout_secondi) / passo))
    titolo = leggi_titolo()
    if titolo != precedente:
        stabile = titolo
    else:
        stabile = None
    for _ in range(controlli):
        if stabile is not None and titolo == stabile:
            # Una seconda lettura rapida uguale conferma.
            dormi(passo)
            titolo = leggi_titolo()
            if titolo == stabile:
                return titolo
            if titolo == precedente:
                stabile = None
                continue
            stabile = titolo
            continue
        dormi(passo)
        titolo = leggi_titolo()
        if titolo != precedente:
            stabile = titolo
    return titolo


def chiudi_doppioni_muse(leggi_titolo, cambia_scheda, chiudi_scheda,
                         max_schede=20, attesa_secondi=0.25,
                         dormi=time.sleep, keeper_id=None,
                         keeper_senza_marcatore=False, log=None):
    """Chiude le schede Muse doppie in UNA finestra browser,
    tenendo solo quella da tenere. Ritorna (chiuse, completo).

    v3.3 (prova reale: "non sempre la becca e riesce a
    chiuderla, a volte si' a volte no"): niente piu' giro di
    conteggio basato sull'uguaglianza dei titoli (titoli
    uguali o riscritti dalla pagina lo chiudevano prima del
    tempo, e un titolo lento lo faceva fallire senza chiudere
    niente). Ora: giri completi fino a tornare alla scheda da
    tenere (codice unico nel titolo), attesa vera a ogni
    cambio titolo, chiusura VERIFICATA (il titolo/codice deve
    cambiare davvero, altrimenti riprova fino a 3 volte) e un
    giro di verifica finale senza doppioni. Ogni titolo visto
    va nel log. Si chiudono SOLO schede col marcatore
    estensione Muse·xxxxxx: non-Muse mai toccate, keeper mai
    toccato. keeper_id None = altra finestra: chiudi tutte le
    Muse col marcatore."""
    max_schede = max(1, int(max_schede))
    titolo = leggi_titolo()
    if keeper_id is not None and not keeper_senza_marcatore \
            and id_scheda_muse(titolo) != keeper_id:
        if log is not None:
            log("schede doppie: scheda attiva non e' il keeper "
                "(titolo=%r keeper=%s): non chiudo niente."
                % (titolo, keeper_id))
        return 0, False
    # Altra finestra (keeper None): il riferimento e' la prima
    # scheda NON-Muse incontrata (quella di partenza puo' essere
    # un doppione da chiudere subito).
    riferimento = titolo if keeper_id is not None else None
    chiuse = 0

    def e_doppione(t):
        codice = id_scheda_muse(t)
        return codice is not None and codice != keeper_id

    def e_riferimento(t):
        if keeper_id is not None and not keeper_senza_marcatore:
            return id_scheda_muse(t) == keeper_id
        return riferimento is not None and t == riferimento

    def chiudi_verificata(titolo_prima):
        """Ctrl+W + verifica: True solo se la scheda e' davvero
        sparita (titolo cambiato e codice non piu' attivo, o
        finestra chiusa). Riprova fino a 3 volte."""
        codice_prima = id_scheda_muse(titolo_prima)
        for tentativo in range(3):
            esito = chiudi_scheda()
            if esito is False:
                if log is not None:
                    log("schede doppie: chiusura saltata dalla "
                        "verifica finale su %r." % (titolo_prima,))
                return False, leggi_titolo()
            nuovo = _attendi_cambio_titolo(
                leggi_titolo, titolo_prima, attesa_secondi, dormi)
            if not (nuovo or "").strip():
                return True, nuovo  # finestra chiusa con la scheda
            if nuovo != titolo_prima \
                    and id_scheda_muse(nuovo) != codice_prima:
                if log is not None:
                    log("schede doppie: chiusa e verificata %r, "
                        "ora attiva %r." % (titolo_prima, nuovo))
                return True, nuovo
            if log is not None:
                log("schede doppie: chiusura NON verificata "
                    "(tentativo %d) titolo ancora %r: riprovo."
                    % (tentativo + 1, nuovo))
            titolo_prima = nuovo
        return False, leggi_titolo()

    # Giri: il primo chiude, il secondo verifica che non resti
    # nessun doppione (titolo lento/mancato al primo giro).
    for giro in range(3):
        chiuse_giro = 0
        completo_giro = False
        visto_diverso = False
        # Budget azioni: cambi + chiusure, con margine per le
        # schede con lo stesso titolo (il titolo non cambia ma
        # la scheda fisica avanza comunque a ogni Ctrl+PagGiu').
        budget = max_schede * 2 + 4
        azioni = 0
        while azioni < budget:
            if not (titolo or "").strip():
                completo_giro = True  # finestra chiusa
                break
            if riferimento is None and not e_doppione(titolo):
                riferimento = titolo
            if e_doppione(titolo):
                ok, titolo = chiudi_verificata(titolo)
                azioni += 1
                if ok:
                    chiuse += 1
                    chiuse_giro += 1
                    visto_diverso = True
                    continue  # prossima scheda gia' attiva
                # Non chiusa: passa oltre, giro incompleto.
                cambia_scheda()
                azioni += 1
                titolo = _attendi_cambio_titolo(
                    leggi_titolo, titolo, attesa_secondi, dormi)
                continue
            if azioni > 0 and visto_diverso and e_riferimento(titolo):
                completo_giro = True
                break
            precedente = titolo
            cambia_scheda()
            azioni += 1
            titolo = _attendi_cambio_titolo(
                leggi_titolo, precedente, attesa_secondi, dormi)
            if log is not None:
                log("schede doppie: giro %d titolo=%r"
                    % (giro + 1, titolo))
            if titolo != riferimento:
                visto_diverso = True
            if visto_diverso and e_riferimento(titolo):
                completo_giro = True
                break
            if not visto_diverso and azioni >= max_schede:
                # Titolo mai cambiato dopo un giro intero di
                # cambi: scheda unica (o tutte omonime senza
                # marcatore): niente doppioni chiudibili.
                completo_giro = True
                break
        if log is not None:
            log("schede doppie: giro %d finito chiuse=%d "
                "completo=%s titolo=%r"
                % (giro + 1, chiuse_giro, completo_giro, titolo))
        if not completo_giro:
            # Prova a tornare al keeper prima di arrendersi.
            for _ in range(max_schede):
                if e_riferimento(titolo):
                    break
                precedente = titolo
                cambia_scheda()
                titolo = _attendi_cambio_titolo(
                    leggi_titolo, precedente, attesa_secondi, dormi)
            return chiuse, False
        if chiuse_giro == 0:
            break  # giro di verifica pulito
    return chiuse, True


def deve_cliccare_chiamata(stato_chiamata, microfono_brave_in_uso):
    """False se una chiamata e' gia' in corso: in quel caso Muse va
    solo portato davanti, senza cliccare di nuovo il pulsante (che
    potrebbe chiudere o riavviare la chiamata)."""
    if stato_chiamata == "chiamata":
        return False
    if microfono_brave_in_uso:
        return False
    return True


# --- Avatar PiP automatico -------------------------------------------
# L'estensione Avatar PiP (cartella avatar-pip) mette il suo pulsante
# in posizione fissa: 140x44 pixel, 14 pixel dal bordo destro e dal
# basso della pagina. Il centro del pulsante si ricava quindi dal
# rettangolo della finestra Brave, senza taratura.
AVATAR_PIP_LARGHEZZA = 140
AVATAR_PIP_ALTEZZA = 44
AVATAR_PIP_MARGINE = 14
# Segnale di riuscita: l'estensione mette questa scritta nel titolo
# della scheda quando la finestrella avatar e' aperta. Il programma
# nasconde Brave solo dopo averla vista: mai nascondere Brave se
# l'avatar non e' davvero in finestrella.
MARCATORE_AVATAR_PIP = "avatar pip attivo"


def punto_pulsante_avatar_pip(sinistra, alto, destra, basso):
    """Centro del pulsante "Avatar PiP" dato il rettangolo della
    finestra Brave. None se la finestra e' troppo piccola per
    contenere il pulsante (click a caso vietato)."""
    if destra - sinistra < AVATAR_PIP_LARGHEZZA + 2 * AVATAR_PIP_MARGINE:
        return None
    if basso - alto < AVATAR_PIP_ALTEZZA + 2 * AVATAR_PIP_MARGINE:
        return None
    return (int(destra - AVATAR_PIP_MARGINE - AVATAR_PIP_LARGHEZZA // 2),
            int(basso - AVATAR_PIP_MARGINE - AVATAR_PIP_ALTEZZA // 2))



def finestrella_avatar_presente(candidati):
    """True se tra le finestre Brave si vede una finestrella PiP
    che puo' essere l'avatar (piccola/sempre in primo piano).
    Serve nel ripiego senza conferma nel titolo:
    log dell'utente 26/12/2026 16:08 (estensione v1.5): nessuna
    conferma e NESSUNA finestrella, ma Brave veniva nascosto
    comunque e restava il desktop vuoto senza avatar. Ora senza
    conferma si nasconde solo se una finestrella avatar si vede
    davvero; altrimenti Brave resta visibile e si continua a
    provare il click."""
    for voce in candidati:
        c = _normalizza_candidato(voce)
        if classifica_finestra_brave(c) != "pip":
            continue
        return True
    return False


def e_titolo_avatar_pip(titolo):
    """True se il titolo scheda contiene il marcatore dell'estensione
    Avatar PiP (finestrella aperta)."""
    return MARCATORE_AVATAR_PIP in _normalizza_titolo(titolo)


def deve_attivare_avatar_pip(cfg, click_chiamata_ok, esito_apertura):
    """L'automatismo vale SEMPRE, in entrambi i percorsi chiesti da
    utente: Brave gia' aperto con Muse (esito "esistente",
    "scheda_trovata" o pulsante gia' visibile "clicca_subito") e
    Brave chiuso aperto dal programma (esito "nuova"). Serve solo
    che il click sul pulsante chiamata sia riuscito e che
    l'opzione non sia disattivata in config."""
    if not cfg.get("avatar_pip_automatico", True):
        return False
    if not click_chiamata_ok:
        return False
    return esito_apertura in ("clicca_subito", "esistente",
                              "scheda_trovata", "nuova")


def decidi_click_avatar_pip(trascorsi, microfono_in_uso, ultimo_click,
                            riprova_secondi, ritardo_secondi=5,
                            chiamata_confermata=False):
    """Quando cliccare il pulsante Avatar PiP durante l'attesa:
    - MAI prima di ritardo_secondi dal click chiamata: subito il
      video avatar non e' ancora quello giusto e in finestrella
      si vede solo un fotogramma fermo (prova sul campo 26/12/2026);
    - mai prima che la chiamata sia partita davvero: microfono
      Brave in uso, oppure qualche secondo dal click chiamata
      (il registro microfono puo' arrivare in ritardo);
    - poi riprova ogni riprova_secondi finche' l'estensione non
      conferma con il marcatore nel titolo (se l'avatar non era
      ancora pronto, l'estensione non apre niente e si riprova)."""
    if trascorsi < float(ritardo_secondi):
        return False
    # v3.3, prova reale: MAI Avatar PiP se la chiamata non e'
    # partita davvero. Prima dopo 4-5 secondi si cliccava
    # comunque e l'estensione rispondeva "avatar non
    # disponibile" perche' il click chiamata era mancato
    # (pulsante non ancora disponibile). Ora serve microfono
    # del browser in uso, oppure conferma alternativa gia'
    # verificata da aspetta_conferma_chiamata.
    if not microfono_in_uso and not chiamata_confermata:
        return False
    if ultimo_click is None:
        return True
    return (trascorsi - ultimo_click) >= float(riprova_secondi)


def decidi_nascondi_senza_conferma(trascorsi, primo_click, click_fatti,
                                   microfono_in_uso, attesa_secondi=7):
    """Ripiego "Brave resta visibile" (segnalato, 26/12/2026 pomeriggio):
    True quando nascondere Brave anche senza il marcatore nel titolo.
    Servono TUTTE: ripiego attivo (attesa > 0), almeno un click
    Avatar PiP gia' fatto, attesa trascorsa dal primo click, e
    chiamata in corso (microfono Brave attivo: senza, la chiamata
    potrebbe non essere partita e nascondere Brave lascerebbe l'utente
    senza pagina e senza avatar). Nascondere ferma anche i click
    di riprova: oltre la guardia di 6 secondi dell'estensione un
    riclick richiuderebbe la finestrella appena aperta."""
    if not attesa_secondi or float(attesa_secondi) <= 0:
        return False
    if primo_click is None or not click_fatti:
        return False
    if not microfono_in_uso:
        return False
    return (trascorsi - primo_click) >= float(attesa_secondi)


def aspetta_conferma_chiamata(microfono_fn,
                              pulsante_visibile_fn=None,
                              timeout_secondi=45,
                              attesa_pulsante_secondi=10,
                              intervallo_secondi=0.5,
                              segnala=None, log=None,
                              adesso_fn=time.monotonic,
                              dormi=time.sleep):
    """Aspetta che la chiamata sia partita DAVVERO (v3.3).

    Ritorna (esito, secondi_trascorsi):
    - "microfono": il browser sta usando il microfono, la
      chiamata e' partita: solo ora si puo' cliccare Avatar PiP;
    - "pulsante_ancora_visibile": dopo l'attesa il pulsante
      chiamata e' ancora sullo schermo, quindi il click e'
      mancato (pulsante non ancora disponibile, scheda lenta):
      va ricliccato, MAI passare ad Avatar PiP;
    - "microfono_non_disponibile": il rilevamento microfono
      non e' disponibile su questo PC (None) ma il pulsante
      chiamata e' sparito dall'interfaccia su due controlli
      di fila: la chiamata e' partita, conferma alternativa;
    - "timeout": nessuna conferma: niente Avatar PiP.
    microfono_fn/pulsante_visibile_fn iniettabili per i test."""
    inizio = adesso_fn()
    timeout = max(0.0, float(timeout_secondi))
    attesa_pulsante = max(0.0, float(attesa_pulsante_secondi))
    intervallo = max(0.05, float(intervallo_secondi))
    prossimo_controllo_pulsante = attesa_pulsante
    pulsante_sparito_controlli = 0
    while True:
        trascorsi = adesso_fn() - inizio
        if segnala is not None:
            segnala(trascorsi)
        microfono = microfono_fn()
        if microfono:
            if log is not None:
                log("conferma chiamata: microfono browser in uso "
                    "dopo %.1fs, chiamata partita." % trascorsi)
            return "microfono", trascorsi
        if pulsante_visibile_fn is not None \
                and trascorsi >= prossimo_controllo_pulsante:
            prossimo_controllo_pulsante = trascorsi + 2.0
            visibile = bool(pulsante_visibile_fn())
            if log is not None:
                log("conferma chiamata: %.1fs microfono=%s "
                    "pulsante chiamata ancora visibile=%s"
                    % (trascorsi, microfono, visibile))
            if visibile:
                pulsante_sparito_controlli = 0
                if microfono is not None \
                        or trascorsi >= max(attesa_pulsante * 2,
                                            timeout / 2):
                    return "pulsante_ancora_visibile", trascorsi
            else:
                pulsante_sparito_controlli += 1
                if microfono is None \
                        and pulsante_sparito_controlli >= 2:
                    if log is not None:
                        log("conferma chiamata: microfono non "
                            "rilevabile ma pulsante chiamata "
                            "sparito: chiamata partita.")
                    return "microfono_non_disponibile", trascorsi
        if trascorsi >= timeout:
            if log is not None:
                log("conferma chiamata: nessuna conferma entro "
                    "%.0fs (microfono=%s): niente Avatar PiP."
                    % (timeout, microfono))
            return "timeout", trascorsi
        dormi(min(intervallo, max(0.0, timeout - trascorsi)))


# Secondi di grazia dopo il nascondimento prima che un cambio di
# primo piano verso Brave nascosto conti come "l'utente ha cliccato
# l'icona Brave". Erano 3: troppo pochi (bug segnalato 26/12/2026,
# "l'avatar sparisce e il browser non sparisce"): il primo
# piano campionato ogni 2 secondi passa alla finestrella PiP e
# puo' tornare a Brave da solo anche dopo piu' di 3 secondi
# (assestamento del browser), e quel passaggio sembrava un
# click sull'icona: Brave tornava visibile in chiamata e
# copriva/mandava dietro l'avatar. Ora il ripristino da click
# e' spento di default, la grazia e' 15 secondi e durante la
# chiamata non scatta in nessun caso.
GRAZIA_RIPRISTINO_BRAVE_SECONDI = 15


def decidi_ripristino_brave_cliccato(hwnd_attivo, hwnd_precedente,
                                     nascosti_da, adesso,
                                     grazia=GRAZIA_RIPRISTINO_BRAVE_SECONDI,
                                     chiamata_in_corso=False):
    """Brave fuori schermo richiamato dall'utente (click sull'icona
    nella barra delle applicazioni o Alt+Tab): ritorna l'hwnd da
    riportare sullo schermo, o None.

    Conta SOLO la transizione: il primo piano passa da un'altra
    finestra a una finestra Brave nascosta. Appena nascosto,
    Brave puo' essere ancora in primo piano (lo spostamento non
    cambia il primo piano): se contasse anche quello, Brave
    tornerebbe subito visibile e l'automatismo si annullerebbe.
    Se il primo click sull'icona minimizza Brave (click su
    finestra gia' attiva), il primo piano passa altrove e il
    secondo click riattiva Brave fuori schermo: transizione
    vera, e qui lo si rimette sullo schermo.
    MAI durante la chiamata: li' un cambio di primo piano verso
    Brave e' quasi sempre l'assestamento PiP/browser, non un
    click dell'utente, e riportare Brave copre l'avatar (bug
    26/12/2026). In chiamata per riaprire Brave c'e' il
    pulsante "Mostra Brave".
    nascosti_da: {hwnd: istante del nascondimento}."""
    if chiamata_in_corso:
        return None
    if not hwnd_attivo or hwnd_attivo == hwnd_precedente:
        return None
    if hwnd_attivo not in nascosti_da:
        return None
    if (adesso - nascosti_da[hwnd_attivo]) < float(grazia):
        return None
    return hwnd_attivo


def decidi_ripristino_fine_chiamata(in_attesa_da, adesso,
                                    microfono_in_uso,
                                    conferma_secondi=6):
    """Seconda conferma per riportare Brave a fine chiamata.

    in_attesa_da: istante in cui la fine chiamata e' stata
    rilevata (microfono libero oltre il debounce), o None.
    Ritorna:
    - "ripristina": microfono ancora libero dopo conferma_secondi
      dalla fine rilevata: chiamata davvero finita, Brave torna;
    - "annulla": microfono tornato in uso: era uno sfarfallio a
      meta' chiamata, Brave resta nascosto e l'avatar davanti;
    - "aspetta": conferma non ancora completa (o rilevamento
      microfono non disponibile: nel dubbio non toccare Brave);
    - None: nessun ripristino in attesa.
    Senza questa conferma, uno sfarfallio del rilevamento
    riportava Brave sullo schermo durante la chiamata (bug
    l'utente 26/12/2026: avatar sparito, browser visibile)."""
    if in_attesa_da is None:
        return None
    if microfono_in_uso:
        return "annulla"
    if microfono_in_uso is None:
        return "aspetta"
    if (adesso - in_attesa_da) >= float(conferma_secondi):
        return "ripristina"
    return "aspetta"


# Dimensioni minime perche' una finestra Brave sia la finestra
# principale del browser e non la finestrella avatar PiP (che e'
# dello stesso processo brave.exe e puo' portare lo stesso
# titolo col marcatore).
LARGHEZZA_MINIMA_FINESTRA_BRAVE = 500
ALTEZZA_MINIMA_FINESTRA_BRAVE = 300

# Stili estesi Windows della finestrella PiP: sempre in primo
# piano (WS_EX_TOPMOST) e spesso tool-window (WS_EX_TOOLWINDOW,
# niente pulsante nella barra delle applicazioni). La finestra
# principale di Brave normalmente non ha nessuno dei due.
WS_EX_TOPMOST = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
# Barra del titolo Windows: WS_CAPTION. Toglierla lascia la
# finestrella pulita (scelta dell'utente 26/12/2026); WS_THICKFRAME
# resta per poterla ridimensionare dal bordo.
WS_CAPTION = 0x00C00000
WS_THICKFRAME = 0x00040000
GWL_STYLE = -16


def stile_senza_barra_titolo(stile):
    """Stile finestra senza barra del titolo: via WS_CAPTION,
    resto invariato (bordo ridimensionabile incluso)."""
    return (stile or 0) & ~WS_CAPTION


def titolo_da_pip(titolo, nome=None):
    """True se il titolo e' quello che Brave mette sulla
    finestrella PiP: marcatore, "Muse AI", nome assistente,
    oppure il LINK/origine (muse.ai, https://muse.ai...)
    che l'utente vedeva nel titolo."""
    t = (titolo or "").strip()
    if not t:
        return False
    if e_titolo_avatar_pip(t):
        return True
    if t.lower() in ("muse ai", "muse"):
        return True
    if nome and t == nome:
        return True
    return bool(re.match(
        r"^(https?://)?([\w-]+\.)*muse\.ai(/.*)?$", t, re.I)
        or re.search(r"\bmuse\.ai\b", t, re.I))


def _normalizza_candidato(voce):
    """Candidato finestra Brave in forma dizionario, da dizionario
    dettagliato (dettagli_finestre_brave) o dalle vecchie tuple:
    (hwnd, larghezza, altezza) per il nascondimento,
    (hwnd, nascosta) per "Mostra Brave" (vecchi test: finestra
    principale assunta). Chiavi: hwnd, titolo, larghezza, altezza,
    rect, classe, proprietario, exstyle, salvata (handle esatto
    nascosto da noi, posizione salvata), nascosta (rettangolo
    fuori schermo), minimizzata."""
    if isinstance(voce, dict):
        c = dict(voce)
    elif len(voce) >= 3:
        c = {"hwnd": voce[0], "larghezza": voce[1],
             "altezza": voce[2]}
    else:
        c = {"hwnd": voce[0], "nascosta": bool(voce[1]),
             "larghezza": 1920, "altezza": 1040}
    c.setdefault("titolo", "")
    c.setdefault("rect", None)
    c.setdefault("classe", "")
    c.setdefault("proprietario", 0)
    c.setdefault("exstyle", 0)
    c.setdefault("salvata", False)
    c.setdefault("nascosta", False)
    c.setdefault("minimizzata", False)
    if c.get("larghezza") is None and c.get("rect"):
        c["larghezza"] = c["rect"][2] - c["rect"][0]
    if c.get("altezza") is None and c.get("rect"):
        c["altezza"] = c["rect"][3] - c["rect"][1]
    c.setdefault("larghezza", 0)
    c.setdefault("altezza", 0)
    return c


def _area_candidato(c):
    return (c.get("larghezza") or 0) * (c.get("altezza") or 0)


def _finestra_piccola(c):
    return ((c.get("larghezza") or 0)
            < LARGHEZZA_MINIMA_FINESTRA_BRAVE
            or (c.get("altezza") or 0)
            < ALTEZZA_MINIMA_FINESTRA_BRAVE)


def e_pip_definita(candidato):
    """True se i segnali dicono finestrella PiP senza dubbio:
    finestra con proprietario (la PiP e' collegata alla finestra
    principale), tool-window, oppure sempre-in-primo-piano e
    (piccola o col marcatore Avatar PiP nel titolo). La finestra
    principale di Brave non ha proprietario, sta nella barra
    delle applicazioni e non e' sempre in primo piano."""
    c = _normalizza_candidato(candidato)
    if c.get("proprietario") and c["proprietario"] != c.get("hwnd"):
        return True
    exstyle = c.get("exstyle") or 0
    if exstyle & WS_EX_TOOLWINDOW:
        return True
    if exstyle & WS_EX_TOPMOST and (
            _finestra_piccola(c)
            or e_titolo_avatar_pip(c.get("titolo"))
            # Document PiP avatar: titolo col nome assistente
            # (qualsiasi nome scelto, 1-3 parole senza
            # " - Brave"), puo' essere grande quanto l'avatar.
            or titolo_da_pip(c.get("titolo"))
            or bool(re.fullmatch(
                r"[^\W\d_]+(?: [^\W\d_]+){0,2}",
                (c.get("titolo") or "").strip(),
                flags=re.UNICODE))
            # Document PiP grande col marcatore col nome
            # assistente (v2.7): topmost + marcatore = PiP,
            # anche senza proprietario/tool-window.
            or e_titolo_avatar_pip(c.get("titolo"))):
        return True
    return False


def classifica_finestra_brave(candidato):
    """'principale' o 'pip': distingue la finestra principale di
    Brave dalla finestrella avatar PiP (stesso processo, magari
    stesso titolo col marcatore, sempre in primo piano: bug
    l'utente 26/12/2026, "Mostra Brave mi mostra l'avatar").

    Ordine dei segnali, dal piu' forte:
    1. handle esatto salvato al nascondimento o rettangolo nella
       posizione nascosta fuori schermo: e' la principale che
       abbiamo nascosto noi (la PiP sta visibile sul desktop);
    2. segnali PiP certi (proprietario/tool-window/topmost):
       finestrella, anche se l'utente l'ha ingrandita oltre le
       dimensioni minime;
    3. piccola: finestrella (la principale ridotta di ripiego
       480x320 ricade nel segnale 1, perche' e' fuori schermo
       e/o salvata);
    4. altrimenti principale."""
    c = _normalizza_candidato(candidato)
    if c.get("salvata") or c.get("nascosta"):
        return "principale"
    if e_pip_definita(c):
        return "pip"
    if _finestra_piccola(c):
        return "pip"
    return "principale"


def _principali(candidati):
    """Candidati normalizzati che sono finestre principali Brave
    (mai la finestrella PiP, anche se salvata per errore da una
    versione precedente: i segnali PiP certi la escludono)."""
    risultato = []
    for voce in candidati:
        c = _normalizza_candidato(voce)
        if classifica_finestra_brave(c) == "principale" \
                and not e_pip_definita(c):
            risultato.append(c)
    return risultato


def scegli_finestra_da_nascondere(candidati, preferita=None):
    """Quale finestra Brave nascondere fuori schermo dopo Avatar
    PiP. candidati: dizionari dettagliati (o vecchie tuple
    (hwnd, larghezza, altezza)). Solo finestre principali: la
    finestrella avatar PiP (piccola, con proprietario, sempre in
    primo piano, magari stesso titolo col marcatore) non viene
    mai nascosta, nemmeno se ingrandita o se e' la finestra
    indicata dal marcatore nel titolo. Se la preferita (finestra
    cliccata) e' principale vince lei; altrimenti la principale
    piu' grande. Se non c'e' nessuna principale ma la preferita
    e' la finestra cliccata senza segnali PiP certi (Brave in
    finestra piccola scelta dall'utente), si nasconde quella. None
    altrimenti: meglio non nascondere niente che l'avatar."""
    principali = _principali(candidati)
    if preferita is not None and any(
            c["hwnd"] == preferita for c in principali):
        return preferita
    if principali:
        return max(principali, key=_area_candidato)["hwnd"]
    if preferita is not None:
        for voce in candidati:
            c = _normalizza_candidato(voce)
            if c["hwnd"] == preferita and not e_pip_definita(c):
                return preferita
    return None


def deve_riportare_brave(cfg, evento):
    """True se all'evento della macchina a stati chiamata Brave
    nascosto va riportato sullo schermo da solo. Solo a chiamata
    davvero finita (microfono libero oltre il debounce) o a
    pausa a tempo scaduta (rilevamento microfono non
    disponibile). NON a "chiamata_non_rilevata" (la chiamata
    potrebbe essere in corso senza microfono rilevato: Brave
    che ricompare a meta' chiamata disturberebbe) e NON a
    "pausa_massima" (chiamata ancora in corso). In quei casi
    resta il pulsante "Mostra Brave"."""
    if not cfg.get("riporta_brave_a_fine_chiamata", True):
        return False
    return evento in ("chiamata_finita", "fallback_scaduto")


def deve_chiudere_pip(cfg, evento):
    """True se all'evento le finestrelle PiP vanno chiuse da
    sole: solo a chiamata davvero finita o pausa a tempo
    scaduta, come il ripristino di Brave. NON a
    "chiamata_non_rilevata"/"pausa_massima": li' la chiamata
    potrebbe essere ancora in corso e chiudere l'avatar a
    meta' chiamata sarebbe il bug inverso."""
    if not cfg.get("chiudi_pip_a_fine_chiamata", True):
        return False
    return evento in ("chiamata_finita", "fallback_scaduto")


def deve_chiudere_scheda_muse(cfg, evento):
    """True se all'evento va chiusa anche la scheda Muse della
    chiamata (v2.5, richiesta dell'utente): solo a chiamata davvero
    finita o pausa a tempo scaduta, stessa conferma della
    chiusura PiP. Mai a "chiamata_non_rilevata"/"pausa_massima":
    li' la chiamata puo' essere ancora in corso."""
    if not cfg.get("chiudi_scheda_muse_a_fine_chiamata", True):
        return False
    return evento in ("chiamata_finita", "fallback_scaduto")


def scheda_muse_chiudibile(titolo, id_atteso=None):
    """True se il titolo attivo e' la scheda Muse da chiudere.

    Con codice atteso noto (catturato prima che l'estensione
    sostituisse il titolo col marcatore Avatar PiP) deve
    combaciare esattamente: un'altra scheda Muse aperta da
    l'utente a mano non viene mai chiusa. Il marcatore Avatar PiP
    conta solo insieme all'handle esatto della finestra della
    chiamata, verificato dal chiamante. Senza codice atteso
    servono il codice unico dell'estensione o un titolo Muse."""
    codice = id_scheda_muse(titolo)
    if id_atteso:
        return codice == id_atteso or e_titolo_avatar_pip(titolo)
    return (codice is not None or e_titolo_muse(titolo)
            or e_titolo_avatar_pip(titolo))


def scegli_scheda_chiamata(candidati, hwnd_nascosti=(),
                           hwnd_preferito=None):
    """Identifica la finestra principale Brave con la scheda
    della chiamata: quella nascosta fuori schermo durante la
    chiamata e/o col marcatore Avatar PiP nel titolo attivo.
    Ritorna un dizionario {hwnd, id_scheda, titolo, nascosta,
    marcatore} oppure None se non c'e' un candidato unico:
    con piu' finestre possibili e nessuna preferita nota non
    si chiude niente, meglio una scheda aperta in piu' che la
    scheda sbagliata chiusa all'utente."""
    nascosti = set(hwnd_nascosti or ())
    possibili = []
    for c in _principali(candidati):
        marcatore = e_titolo_avatar_pip(c.get("titolo"))
        nascosta = bool(c.get("nascosta") or c.get("salvata")
                        or c["hwnd"] in nascosti)
        if marcatore or nascosta:
            possibili.append({
                "hwnd": c["hwnd"],
                "id_scheda": id_scheda_muse(c.get("titolo")),
                "titolo": c.get("titolo") or "",
                "nascosta": nascosta,
                "marcatore": marcatore,
            })
    if hwnd_preferito is not None:
        for p in possibili:
            if p["hwnd"] == hwnd_preferito:
                return p
    # Finestra sia nascosta sia col marcatore: e' lei senza dubbi.
    entrambe = [p for p in possibili
                if p["nascosta"] and p["marcatore"]]
    if len(entrambe) == 1:
        return entrambe[0]
    if len(possibili) == 1:
        return possibili[0]
    return None


def decidi_chiusura_scheda_muse(dettaglio, hwnd_atteso, id_atteso,
                                primo_piano, microfono_in_uso,
                                consenti_microfono_sconosciuto=False):
    """Ultima decisione prima di Ctrl+W sulla scheda Muse.
    Ritorna (consentita, motivo). Servono TUTTE: handle esatto
    della finestra della chiamata, finestra principale Brave
    (mai PiP), visibile e non minimizzata, in primo piano
    (Ctrl+W va alla finestra attiva: mai mandarlo a un altro
    programma), microfono Brave libero (mai con chiamata in
    corso; sconosciuto solo nel fallback a tempo, come la
    chiusura PiP v2.4) e titolo della scheda Muse giusta."""
    if not dettaglio:
        return False, "finestra della chiamata non trovata"
    c = _normalizza_candidato(dettaglio)
    if c["hwnd"] != hwnd_atteso:
        return False, "handle diverso da quello della chiamata"
    if classifica_finestra_brave(c) != "principale" \
            or e_pip_definita(c):
        return False, "non e' la finestra principale Brave"
    if c.get("nascosta") or c.get("minimizzata"):
        return False, "Brave ancora nascosto/minimizzato"
    if primo_piano != hwnd_atteso:
        return False, "finestra della chiamata non in primo piano"
    if microfono_in_uso:
        return False, "chiamata ancora in corso (microfono in uso)"
    if microfono_in_uso is None \
            and not consenti_microfono_sconosciuto:
        return False, "microfono non verificabile"
    if not scheda_muse_chiudibile(c.get("titolo"), id_atteso):
        return False, "scheda attiva non e' la Muse della chiamata"
    return True, "scheda Muse della chiamata identificata"


def scegli_finestre_pip_da_chiudere(candidati):
    """Handle della finestrella PiP Brave da chiudere (avatar):
    solo finestre classificate PiP, mai la principale."""
    risultato = []
    for voce in candidati:
        c = _normalizza_candidato(voce)
        if classifica_finestra_brave(c) == "pip":
            if c["hwnd"] not in risultato:
                risultato.append(c["hwnd"])
    return risultato


def nome_assistente_da_candidati(candidati):
    """Nome dell'assistente letto dalla pagina dall'estensione
    v2.2 e passato nel marcatore titolo "<nome> | Avatar PiP
    attivo" (richiesta dell'utente: niente nome fisso nel codice,
    se un'altra persona lo ha chiamato in un altro modo deve
    prendere quel nome). None se il marcatore col nome non
    c'e' (estensione vecchia): il chiamante usa il ripiego."""
    for voce in candidati:
        titolo = (_normalizza_candidato(voce).get("titolo")
                  or "").strip()
        m = re.match(r"^(.{1,40}?)\s*\|\s*Avatar PiP attivo\b",
                     titolo)
        if m:
            nome = m.group(1).strip(" -\u2014|")
            if nome and nome.lower() not in ("muse", "muse ai"):
                return nome
    return None


def _candidata_pip_rinomina(c, nome):
    """True se la finestra Brave puo' essere la finestrella
    PiP da rinominare col nome assistente. Piu' larga della
    classificazione principale/PiP (v2.7, bug segnalato: titolo
    restava "Muse AI"): una Document PiP grande, senza
    proprietario e senza tool-window, veniva classificata
    principale e mai rinominata. Qui conta: mai la finestra
    salvata/nascosta da noi (quella e' Brave principale), e
    almeno uno tra PiP classificata, piccola, topmost con
    titolo da PiP (marcatore, "Muse AI", nome assistente)."""
    if c.get("salvata") or c.get("nascosta"):
        return False
    if classifica_finestra_brave(c) == "pip":
        return True
    titolo = (c.get("titolo") or "").strip()
    exstyle = c.get("exstyle") or 0
    if exstyle & WS_EX_TOPMOST and titolo_da_pip(titolo, nome):
        return True
    return False


def scegli_pip_da_rinominare(candidati, nome=None):
    """Handle delle finestrelle PiP il cui titolo non e' ancora
    il nome dell'assistente: vanno rinominate da Windows.
    nome: letto dal marcatore estensione se non passato;
    ripiego "il nome scelto" solo se il nome non si trova da nessuna
    parte. Mai la finestra principale Brave salvata/nascosta."""
    candidati = [_normalizza_candidato(v) for v in candidati]
    if not nome:
        nome = nome_assistente_da_candidati(candidati) or "Muse"
    risultato = []
    for c in candidati:
        if not _candidata_pip_rinomina(c, nome):
            continue
        if (c.get("titolo") or "").strip() == nome:
            continue
        if c["hwnd"] not in risultato:
            risultato.append(c["hwnd"])
    return risultato


# Diagnostica rinomina titolo: ultima firma finestre loggata e
# quando, per non riempire muse_log.txt a ogni secondo.
_DIAG_RINOMINA = {"firma": None, "alle": 0.0}


def _log_diagnostica_rinomina(candidati, nome, da_rinominare):
    firma = tuple(sorted(
        (c["hwnd"], c.get("titolo") or "", c.get("classe") or "",
         c.get("larghezza") or 0, c.get("altezza") or 0)
        for c in candidati))
    adesso = time.monotonic()
    if firma == _DIAG_RINOMINA["firma"] and \
            adesso - _DIAG_RINOMINA["alle"] < 30:
        return
    _DIAG_RINOMINA["firma"] = firma
    _DIAG_RINOMINA["alle"] = adesso
    registra_log(
        "titolo finestrella PiP: nome assistente da usare=%r, "
        "finestre Brave viste=%d, da rinominare=%s."
        % (nome, len(candidati), da_rinominare))
    for c in candidati:
        registra_log(
            "  titolo-pip hwnd=%s titolo=%r classe=%r "
            "dimensioni=%sx%s rect=%s proprietario=%s "
            "exstyle=0x%x salvata=%s nascosta=%s "
            "classificazione=%s candidata_rinomina=%s"
            % (c["hwnd"], c.get("titolo"), c.get("classe"),
               c.get("larghezza"), c.get("altezza"), c.get("rect"),
               c.get("proprietario"), c.get("exstyle") or 0,
               c.get("salvata"), c.get("nascosta"),
               classifica_finestra_brave(c),
               _candidata_pip_rinomina(c, nome)))


def _finestre_figlie(hwnd):
    """[(hwnd, titolo, classe)] delle finestre figlie (solo
    Windows): la barra visibile della PiP puo' essere una
    finestra figlia col titolo "Muse AI" mentre la finestra
    madre ha un altro titolo, e rinominare solo la madre non
    cambiava la scritta vista dall'utente."""
    if sys.platform != "win32" or not hwnd:
        return []
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        risultati = []

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND,
                            wintypes.LPARAM)
        def callback(figlia, _):
            risultati.append((figlia, titolo_di_hwnd(figlia),
                              classe_di_hwnd(figlia)))
            return True

        user32.EnumChildWindows(hwnd, callback, 0)
        return risultati
    except Exception:
        return []


def rinomina_finestre_pip(nome=None):
    """Titolo finestrella avatar = nome dell'assistente letto
    dalla pagina (estensione v2.2, marcatore
    "<nome> | Avatar PiP attivo"; ripiego "il nome scelto" solo se il
    nome non si trova). Bug l'utente 26/12/2026: con v2.6+v2.1 il
    titolo visibile restava "Muse AI". Cause probabili: la
    scritta nella barra PiP la disegna Brave dai metadati
    media/titolo pagina (ora li imposta l'estensione col
    nome) e/o la finestrella vera non veniva rinominata
    (Document PiP grande classificata principale, o titolo
    su una finestra figlia). Qui: rinomina TUTTE le candidate
    PiP e le figlie col titolo "Muse AI"/marcatore, verifica
    il titolo subito dopo e dopo una breve attesa (Brave puo'
    riscriverlo), logga finestre viste/tentativi/esiti in
    muse_log.txt. Chiamata ogni secondo in chiamata: se
    Brave riscrive, torna il nome entro un secondo. Mai la
    finestra principale Brave salvata/nascosta.
    Ritorna quante finestre ha rinominato adesso."""
    if sys.platform != "win32":
        return 0
    rinominate = 0
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.SetWindowTextW.argtypes = [wintypes.HWND,
                                          wintypes.LPCWSTR]
        user32.SetWindowTextW.restype = wintypes.BOOL
        candidati = [_normalizza_candidato(d)
                     for d in dettagli_finestre_brave()]
        if not nome:
            nome = (nome_assistente_da_candidati(candidati)
                    or "Muse")
        da_rinominare = scegli_pip_da_rinominare(candidati, nome)
        # Anche candidate gia' col nome giusto: le figlie
        # possono ancora dire "Muse AI".
        candidate = [c for c in candidati
                     if _candidata_pip_rinomina(c, nome)]
        _log_diagnostica_rinomina(candidati, nome, da_rinominare)
        # Strada principale scelta dall'utente: finestrella SENZA
        # barra del titolo. Toglie WS_CAPTION da tutte le
        # candidate PiP (mai principale salvata/nascosta):
        # resta solo l'avatar, controlli a comparsa al
        # passaggio del mouse (estensione v2.3 nella Document
        # PiP, overlay Brave nella classica). Riapplicato a
        # ogni giro se Brave rimette la barra; log solo al
        # cambio di stile, per non riempire muse_log.txt.
        for c in candidate:
            try:
                hwnd_c = c["hwnd"]
                get_long = getattr(user32, "GetWindowLongPtrW",
                                   user32.GetWindowLongW)
                set_long = getattr(user32, "SetWindowLongPtrW",
                                   user32.SetWindowLongW)
                stile = get_long(hwnd_c, GWL_STYLE)
                nuovo = stile_senza_barra_titolo(stile)
                if nuovo != stile:
                    ctypes.set_last_error(0)
                    set_long(hwnd_c, GWL_STYLE, nuovo)
                    errore_stile = ctypes.get_last_error()
                    user32.SetWindowPos(
                        hwnd_c, None, 0, 0, 0, 0,
                        0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020)
                    registra_log(
                        "finestrella PiP senza barra titolo: "
                        "hwnd=%s stile 0x%x -> 0x%x "
                        "errore_windows=%s."
                        % (hwnd_c, stile, nuovo, errore_stile))
            except Exception as e_stile:
                registra_log(
                    "finestrella PiP senza barra titolo: "
                    "hwnd=%s fallita (%r)."
                    % (c.get("hwnd"), e_stile))
        bersagli = [(hwnd, "finestrella")
                    for hwnd in da_rinominare]
        for c in candidate:
            for figlia, titolo_figlia, classe_figlia in \
                    _finestre_figlie(c["hwnd"]):
                if titolo_figlia.strip() and \
                        titolo_figlia.strip() != nome and \
                        titolo_da_pip(titolo_figlia, nome):
                    bersagli.append((figlia, "figlia di %s "
                                     "classe=%r"
                                     % (c["hwnd"], classe_figlia)))
        for hwnd, tipo in bersagli:
            titolo_prima = titolo_di_hwnd(hwnd)
            if titolo_prima.strip() == nome:
                continue
            ctypes.set_last_error(0)
            ok = bool(user32.SetWindowTextW(hwnd, nome))
            errore = ctypes.get_last_error()
            titolo_dopo = titolo_di_hwnd(hwnd)
            if ok and titolo_dopo.strip() == nome:
                rinominate += 1
            registra_log(
                "titolo finestrella PiP: %s hwnd=%s rinomina "
                "da %r a %r: SetWindowText ok=%s "
                "errore_windows=%s titolo_dopo=%r."
                % (tipo, hwnd, titolo_prima, nome, ok, errore,
                   titolo_dopo))
        if bersagli:
            # Verifica differita: Brave puo' riscrivere il
            # titolo subito dopo; se lo fa, il prossimo giro
            # (1 secondo) lo rimette, e qui resta nel log.
            time.sleep(0.35)
            for hwnd, tipo in bersagli:
                titolo_verifica = titolo_di_hwnd(hwnd)
                if titolo_verifica.strip() != nome:
                    registra_log(
                        "titolo finestrella PiP: %s hwnd=%s "
                        "titolo riscritto da Brave dopo la "
                        "rinomina: ora %r, lo rimetto al "
                        "prossimo giro." % (tipo, hwnd,
                                            titolo_verifica))
    except Exception as e:
        registra_log("titolo finestrella PiP: rinomina fallita "
                     "(%r)." % (e,))
    return rinominate


def pip_copre_punto(candidati, punto):
    """Handle delle finestrelle PiP il cui rettangolo copre il
    punto di click (bug segnalato 26/12/2026: la PiP rimasta aperta
    dalla chiamata prima era proprio davanti al pulsante
    Avatar PiP e il click ci finiva sopra)."""
    if not punto:
        return []
    risultato = []
    for voce in candidati:
        c = _normalizza_candidato(voce)
        if c["hwnd"] not in scegli_finestre_pip_da_chiudere([c]):
            continue
        rect = c.get("rect")
        if rect and rect[0] <= punto[0] <= rect[2] and \
                rect[1] <= punto[1] <= rect[3]:
            risultato.append(c["hwnd"])
    return risultato


def scegli_brave_da_mostrare(candidati):
    """Quali finestre Brave riportare sullo schermo col pulsante
    "Mostra Brave". candidati: dizionari dettagliati (o vecchie
    tuple (hwnd, nascosta)). Priorita', sempre e solo finestre
    PRINCIPALI, mai la finestrella avatar PiP:
    1. handle esatti salvati al nascondimento (la finestra che
       abbiamo nascosto noi: si ripristina quella, non "la prima
       finestra Brave trovata");
    2. principali nascoste fuori schermo (anche da una sessione
       precedente del programma, senza posizione salvata);
    3. la principale visibile piu' grande, da portare davanti.
    Lista vuota se Brave non e' aperto o si vede solo la
    finestrella avatar: mostrarla come fosse Brave e' il bug
    segnalato dall'utente il 26/12/2026 (la PiP e' sempre in primo
    piano, quindi in ordine di schermo viene prima della
    finestra principale)."""
    principali = _principali(candidati)
    salvate = [c["hwnd"] for c in principali if c.get("salvata")]
    if salvate:
        return salvate
    nascoste = [c["hwnd"] for c in principali if c.get("nascosta")]
    if nascoste:
        return nascoste
    if principali:
        return [max(principali, key=_area_candidato)["hwnd"]]
    return []


def scegli_finestre_brave_nascoste(candidati):
    """Handle delle finestre principali Brave nascoste fuori
    schermo adesso (salvate da un nascondimento o rettangolo
    fuori schermo): per ripristino a fine chiamata e recupero
    all'avvio. La finestrella PiP non conta mai come Brave
    nascosto, nemmeno se una versione precedente l'avesse
    nascosta/salvata per errore."""
    return [c["hwnd"] for c in _principali(candidati)
            if c.get("salvata") or c.get("nascosta")]


def scegli_finestra_principale_marker(candidati):
    """Handle della finestra principale la cui scheda segnala
    Avatar PiP attivo (marcatore nel titolo), o None. Il
    marcatore puo' stare anche sul titolo della finestrella
    stessa: quella conferma che la PiP e' aperta, ma la
    finestra da nascondere/riportare e' la principale."""
    con_marcatore = [c for c in _principali(candidati)
                     if e_titolo_avatar_pip(c.get("titolo"))]
    if not con_marcatore:
        return None
    salvate = [c for c in con_marcatore if c.get("salvata")]
    gruppo = salvate or con_marcatore
    return max(gruppo, key=_area_candidato)["hwnd"]


def avatar_pip_confermato_da_candidati(candidati):
    """True se qualche finestra Brave (principale o finestrella)
    porta il marcatore Avatar PiP nel titolo: la finestrella e'
    aperta. Da non confondere con QUALE finestra nascondere:
    per quello c'e' scegli_finestra_principale_marker."""
    return any(e_titolo_avatar_pip(
        _normalizza_candidato(voce).get("titolo"))
        for voce in candidati)


# Pezzettino di Brave che resta visibile da nascosto: 120 pixel di
# larghezza x 2 di altezza nell'angolo in basso a destra, sopra la
# barra delle applicazioni. E' il minimo perche' il browser
# consideri la pagina ancora visibile e continui a disegnare
# l'avatar (minimizzato o del tutto fuori schermo si congelava);
# sul desktop si vedono il desktop e solo la finestrella avatar.
STRISCIA_VISIBILE_PIXEL = 2
LARGHEZZA_VISIBILE_PIXEL = 120


def posizione_fuori_schermo(rect, area_lavoro,
                            striscia=STRISCIA_VISIBILE_PIXEL,
                            larghezza_visibile=LARGHEZZA_VISIBILE_PIXEL):
    """(x, y, larghezza, altezza) per nascondere la finestra Brave
    senza minimizzarla: stesse dimensioni, spostata in basso a
    destra finche' sopra la barra delle applicazioni resta solo
    un pezzettino di larghezza_visibile x striscia pixel
    nell'angolo in basso a destra. La pagina resta visibile per
    il browser (niente minimizzazione = niente congelamento
    dell'avatar), ma sul desktop si vede solo la finestrella.
    rect/area_lavoro: (sinistra, alto, destra, basso)."""
    sinistra, alto, destra, basso = rect
    _al, _aa, area_destra, area_basso = area_lavoro
    return (area_destra - larghezza_visibile, area_basso - striscia,
            destra - sinistra, basso - alto)


def finestra_nascosta_fuori_schermo(rect, area_lavoro,
                                    tolleranza=16):
    """True se la finestra e' nella posizione nascosta (quasi tutta
    sotto il bordo inferiore dell'area di lavoro): va riportata
    sullo schermo prima di usarla. Copre anche il riavvio del
    programma, quando la posizione salvata in memoria e' persa."""
    if not rect or not area_lavoro:
        return False
    _s, alto, _d, _b = rect
    return alto >= area_lavoro[3] - tolleranza


def posizione_ridotta_fuori_schermo(rect, area_lavoro,
                                    striscia=STRISCIA_VISIBILE_PIXEL,
                                    larghezza_visibile=(
                                        LARGHEZZA_VISIBILE_PIXEL)):
    """Ripiego se lo spostamento a dimensioni intere viene respinto
    o annullato dal browser (Brave torna visibile): finestra
    ridotta (max 480x320) spostata in basso a destra finche' resta
    visibile solo lo stesso pezzettino larghezza_visibile x striscia.
    La posizione/dimensione originale resta salvata per il
    ripristino alla prossima attivazione."""
    sinistra, alto, destra, basso = rect
    _al, _aa, area_destra, area_basso = area_lavoro
    larghezza = max(larghezza_visibile + 40,
                    min(destra - sinistra, 480))
    altezza = max(160, min(basso - alto, 320))
    return (area_destra - larghezza_visibile, area_basso - striscia,
            larghezza, altezza)


def posizione_ripristino(rect, area_lavoro):
    """Posizione visibile di ripiego quando non c'e' una posizione
    salvata: angolo in alto a sinistra dell'area di lavoro, con le
    dimensioni ridotte a stare nello schermo se serve."""
    sinistra, alto, destra, basso = rect
    al, aa, ad, ab = area_lavoro
    larghezza = min(destra - sinistra, ad - al)
    altezza = min(basso - alto, ab - aa)
    return (al + 40, aa + 40, larghezza, altezza)


def aspetta_pulsante(cerca_pulsante, timeout_secondi, intervallo_secondi,
                     puo_cercare=None, segnala=None,
                     adesso_fn=time.monotonic, dormi=time.sleep):
    """Aspetta attivamente che il pulsante compaia davvero.

    cerca_pulsante() ritorna il punto da cliccare o None se il pulsante
    non e' (ancora) sullo schermo. Viene richiamata ogni
    intervallo_secondi finche' trova il pulsante o scade il timeout.
    puo_cercare(), se data, dice se in questo momento ha senso cercare
    (es. finestra Muse/Brave in primo piano): se False si aspetta
    senza cercare, ma il timeout continua a scorrere.
    segnala(secondi_trascorsi), se data, viene chiamata a ogni giro
    per aggiornare la finestrella.
    Ritorna il punto trovato, oppure None a timeout scaduto: in quel
    caso NON si deve cliccare a caso."""
    inizio = adesso_fn()
    timeout = max(0.0, float(timeout_secondi))
    intervallo = max(0.05, float(intervallo_secondi))
    while True:
        trascorsi = adesso_fn() - inizio
        if segnala is not None:
            segnala(trascorsi)
        if puo_cercare is None or puo_cercare():
            punto = cerca_pulsante()
            if punto is not None:
                return punto
        trascorsi = adesso_fn() - inizio
        if trascorsi >= timeout:
            return None
        dormi(min(intervallo, timeout - trascorsi))


def decidi_click_pulsante(cerca_pulsante, finestra_pronta, ha_coordinate,
                          timeout_secondi, intervallo_secondi,
                          fallback_coordinate_secondi=10,
                          stabilita_secondi=1.0,
                          puo_cercare=None, segnala=None,
                          adesso_fn=time.monotonic, dormi=time.sleep):
    """Decide dove cliccare, senza cliccare a vuoto e senza aspettare
    il timeout intero quando non serve.

    - Se l'immagine tarata del pulsante compare: ("immagine", punto).
    - Se l'immagine non si trova entro fallback_coordinate_secondi
      ma la finestra Muse e' pronta (in primo piano, caricata) in
      continuazione da almeno stabilita_secondi e ci sono coordinate
      tarate affidabili: ("coordinate", None). E' il caso del bug
      hover: pagina gia' aperta e pulsante gia' li', ma l'immagine
      tarata non combacia; le coordinate invece sono giuste.
    - A timeout senza immagine e senza finestra pronta stabile:
      (None, None), nessun click a caso.
    finestra_pronta() e cerca_pulsante() sono iniettabili per i test;
    puo_cercare() (es. Muse/Brave in primo piano) sospende la ricerca
    immagine senza fermare il timeout."""
    inizio = adesso_fn()
    timeout = max(0.0, float(timeout_secondi))
    intervallo = max(0.05, float(intervallo_secondi))
    fallback = float(fallback_coordinate_secondi or 0)
    stabilita = max(0.0, float(stabilita_secondi or 0))
    pronta_da = None
    while True:
        trascorsi = adesso_fn() - inizio
        if segnala is not None:
            segnala(trascorsi)
        if puo_cercare is None or puo_cercare():
            punto = cerca_pulsante()
            if punto is not None:
                return "immagine", punto
        if finestra_pronta():
            if pronta_da is None:
                pronta_da = adesso_fn()
        else:
            pronta_da = None
        trascorsi = adesso_fn() - inizio
        if (ha_coordinate and fallback > 0 and trascorsi >= fallback
                and pronta_da is not None
                and (adesso_fn() - pronta_da) >= stabilita):
            return "coordinate", None
        if trascorsi >= timeout:
            # Ultima possibilita' a timeout: finestra pronta stabile
            # e coordinate tarate (fallback disattivato o piu' lungo
            # del timeout) -> coordinate; altrimenti niente click.
            if (ha_coordinate and pronta_da is not None
                    and (adesso_fn() - pronta_da) >= stabilita):
                return "coordinate", None
            return None, None
        dormi(min(intervallo, timeout - trascorsi))


def aspetta_finestra_muse(leggi_titolo, attesa_minima_secondi,
                          timeout_secondi, intervallo_secondi,
                          segnala=None, adesso_fn=time.monotonic,
                          dormi=time.sleep):
    """Ripiego senza immagine tarata: True quando la finestra in primo
    piano e' Muse E sono passati almeno attesa_minima_secondi (la
    pagina ha avuto il tempo di caricarsi); False a timeout scaduto,
    e in quel caso non si clicca alle coordinate."""
    inizio = adesso_fn()
    timeout = max(0.0, float(timeout_secondi))
    intervallo = max(0.05, float(intervallo_secondi))
    minima = max(0.0, float(attesa_minima_secondi))
    while True:
        trascorsi = adesso_fn() - inizio
        if segnala is not None:
            segnala(trascorsi)
        if trascorsi >= minima and e_titolo_muse(leggi_titolo()):
            return True
        if trascorsi >= timeout:
            return False
        dormi(min(intervallo, timeout - trascorsi))


class StatoChiamata:
    """Macchina a stati della pausa automatica.

    Stati: "ascolto" (ascolta "il nome scelto"), "attesa" (attivato, aspetta che
    la chiamata parta davvero), "chiamata" (chiamata in corso, ascolto
    in pausa). aggiorna() riceve microfono_in_uso: True/False, oppure
    None se il rilevamento non e' disponibile (fallback a tempo).
    Ritorna (stato, evento) dove evento e' None oppure una stringa che
    descrive il cambio, per aggiornare la finestrella."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.stato = "ascolto"
        self.inizio_attesa = 0.0
        self.inizio_chiamata = 0.0
        self.libero_da = None        # da quando il microfono e' libero
        self.ignora_fino_a_fine = False  # dopo pausa massima

    def reset(self):
        """Stato pulito come a programma appena aperto (v3.4,
        tasto Reset): ascolto attivo, niente pausa bloccata."""
        self.stato = "ascolto"
        self.inizio_attesa = 0.0
        self.inizio_chiamata = 0.0
        self.libero_da = None
        self.ignora_fino_a_fine = False

    def attivato(self, adesso):
        """Chiamata appena avviata dal programma: pausa subito, in attesa
        di conferma dal microfono di Brave."""
        if self.stato == "ascolto":
            self.stato = "attesa"
            self.inizio_attesa = adesso
            self.libero_da = None
            return "attesa"
        return None

    def riavvia_attesa(self, adesso):
        """Click appena riuscito, magari dopo una lunga attesa del
        pulsante (Brave a freddo): l'attesa di rilevamento chiamata
        riparte da ora, cosi' non scade mentre la chiamata si avvia."""
        if self.stato == "attesa":
            self.inizio_attesa = adesso

    def annulla_attesa(self):
        """Attivazione fallita (es. pulsante mai comparso): torna
        subito in ascolto invece di aspettare il fallback a tempo."""
        if self.stato == "attesa":
            self.stato = "ascolto"
            self.libero_da = None
            return True
        return False

    def aggiorna(self, microfono_in_uso, adesso):
        attesa_max = float(self.cfg.get(
            "attesa_rilevamento_chiamata_secondi", 45))
        fallback = float(self.cfg.get("pausa_fallback_secondi", 600))
        debounce = float(self.cfg.get("fine_chiamata_debounce_secondi", 3))
        pausa_max = float(self.cfg.get("pausa_massima_minuti", 180)) * 60

        if self.stato == "ascolto":
            if microfono_in_uso:
                if self.ignora_fino_a_fine:
                    return self.stato, None
                # Chiamata partita a mano: pausa automatica.
                self.stato = "chiamata"
                self.inizio_chiamata = adesso
                self.libero_da = None
                return self.stato, "chiamata_rilevata"
            self.ignora_fino_a_fine = False
            return self.stato, None

        if self.stato == "attesa":
            if microfono_in_uso:
                self.stato = "chiamata"
                self.inizio_chiamata = adesso
                self.libero_da = None
                return self.stato, "chiamata_rilevata"
            trascorso = adesso - self.inizio_attesa
            if microfono_in_uso is None:
                # Rilevamento non disponibile: pausa a tempo.
                if trascorso >= fallback:
                    self.stato = "ascolto"
                    return self.stato, "fallback_scaduto"
            elif trascorso >= attesa_max:
                # Brave non ha mai preso il microfono: chiamata non
                # partita (click mancato, pagina lenta, ecc.).
                self.stato = "ascolto"
                return self.stato, "chiamata_non_rilevata"
            return self.stato, None

        # stato == "chiamata"
        if microfono_in_uso:
            self.libero_da = None
            if pausa_max and (adesso - self.inizio_chiamata) >= pausa_max:
                self.stato = "ascolto"
                self.ignora_fino_a_fine = True
                return self.stato, "pausa_massima"
            return self.stato, None
        # Microfono libero (o rilevamento perso): fine chiamata solo
        # dopo il debounce, cosi' un attimo di sfarfallio non riattiva.
        if self.libero_da is None:
            self.libero_da = adesso
        elif (adesso - self.libero_da) >= debounce:
            self.stato = "ascolto"
            self.libero_da = None
            return self.stato, "chiamata_finita"
        return self.stato, None


# ---------------------------------------------------------------- Windows ---
def trova_browser(cfg, browser=None, esiste=None, env=None):
    """Percorso eseguibile del browser scelto, o None.
    In automatico: primo installato nell'ordine Brave, Chrome,
    Opera, Edge, Vivaldi. percorso_browser in config vince;
    percorso_brave resta valido per Brave/automatico."""
    esiste = os.path.isfile if esiste is None else esiste
    scelto = normalizza_browser(
        cfg.get("browser") if browser is None else browser)
    if cfg.get("percorso_browser") and esiste(cfg["percorso_browser"]):
        return cfg["percorso_browser"]
    ids = BROWSER_ORDINE if scelto == "auto" else (scelto,)
    for bid in ids:
        if bid == "brave" and cfg.get("percorso_brave") \
                and esiste(cfg["percorso_brave"]):
            return cfg["percorso_brave"]
        for candidato in percorsi_candidati_browser(bid, env):
            if esiste(candidato):
                return candidato
    return None


def browser_installati(cfg, esiste=None, env=None):
    """[(id, percorso)] dei Chromium installati trovati."""
    esiste = os.path.isfile if esiste is None else esiste
    trovati = []
    for bid in BROWSER_ORDINE:
        percorso = trova_browser(
            dict(cfg, percorso_browser=""), bid, esiste, env)
        if percorso:
            trovati.append((bid, percorso))
    return trovati


def trova_brave(cfg):
    """Nome storico: percorso del browser scelto."""
    return trova_browser(cfg)


def finestre_visibili():
    """[(hwnd, titolo)] delle finestre visibili o minimizzate (solo
    Windows). Anche quelle minimizzate o con titolo vuoto: Brave
    minimizzato o appena riaperto puo' non avere ancora un titolo,
    e scartarlo qui faceva credere che Brave fosse chiuso. Il
    filtro sulle finestre senza titolo lo fa finestre_con_processo
    (tiene solo quelle di Brave)."""
    if sys.platform != "win32":
        return []
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    risultati = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def callback(hwnd, _):
        if user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
            lunghezza = user32.GetWindowTextLengthW(hwnd)
            titolo = ""
            if lunghezza > 0:
                buf = ctypes.create_unicode_buffer(lunghezza + 1)
                user32.GetWindowTextW(hwnd, buf, lunghezza + 1)
                titolo = buf.value
            risultati.append((hwnd, titolo))
        return True

    user32.EnumWindows(callback, 0)
    return risultati


def finestra_in_primo_piano():
    """hwnd della finestra in primo piano (0 se nessuna/non Windows).
    restype esplicito: senza, ctypes tronca l'handle a int 32 bit e
    il confronto con gli hwnd di EnumWindows puo' fallire."""
    if sys.platform != "win32":
        return 0
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wintypes.HWND
    return user32.GetForegroundWindow() or 0


def titolo_di_hwnd(hwnd):
    if sys.platform != "win32" or not hwnd:
        return ""
    import ctypes
    user32 = ctypes.windll.user32
    lunghezza = user32.GetWindowTextLengthW(hwnd)
    if lunghezza <= 0:
        return ""
    buf = ctypes.create_unicode_buffer(lunghezza + 1)
    user32.GetWindowTextW(hwnd, buf, lunghezza + 1)
    return buf.value


def processo_di_hwnd(hwnd):
    """Percorso dell'eseguibile proprietario della finestra, o ""."""
    if sys.platform != "win32" or not hwnd:
        return ""
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        # Tipi espliciti: senza, ctypes tratta handle e pid come int
        # 32 bit e su Windows a 64 bit la lettura puo' fallire,
        # lasciando il processo vuoto e il riconoscimento a titolo.
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL,
                                         wintypes.DWORD]
        user32.GetWindowThreadProcessId.argtypes = [
            wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return ""
        # PROCESS_QUERY_LIMITED_INFORMATION
        handle = kernel32.OpenProcess(0x1000, False, pid.value)
        if not handle:
            return ""
        try:
            buf = ctypes.create_unicode_buffer(1024)
            dimensione = wintypes.DWORD(len(buf))
            if kernel32.QueryFullProcessImageNameW(
                    handle, 0, buf, ctypes.byref(dimensione)):
                return buf.value
            return ""
        finally:
            kernel32.CloseHandle(handle)
    except Exception:
        return ""


def finestre_con_processo():
    """[(hwnd, titolo, processo)] delle finestre visibili/minimizzate.
    Le finestre senza titolo si tengono solo se sono di Brave (le
    altre sono finestre di sistema che sporcano solo il log)."""
    finestre = []
    for hwnd, titolo in finestre_visibili():
        processo = processo_di_hwnd(hwnd)
        if titolo.strip() or e_finestra_brave(titolo, processo):
            finestre.append((hwnd, titolo, processo))
    return finestre


def classe_di_hwnd(hwnd):
    """Classe Windows della finestra (es. Chrome_WidgetWin_1), o "".
    Principale e finestrella PiP possono avere la stessa classe:
    e' un segnale in piu' per il log, non decide da solo."""
    if sys.platform != "win32" or not hwnd:
        return ""
    try:
        import ctypes
        user32 = ctypes.windll.user32
        buf = ctypes.create_unicode_buffer(256)
        if user32.GetClassNameW(hwnd, buf, len(buf)):
            return buf.value
    except Exception:
        pass
    return ""


def proprietario_di_hwnd(hwnd):
    """Handle della finestra proprietaria (GW_OWNER), o 0. La
    finestrella PiP e' collegata alla finestra principale di
    Brave; la principale non ha proprietario. Segnale forte per
    non confondere avatar e browser (bug segnalato 26/12/2026)."""
    if sys.platform != "win32" or not hwnd:
        return 0
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.GetWindow.restype = wintypes.HWND
        user32.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
        return user32.GetWindow(hwnd, 4) or 0  # GW_OWNER
    except Exception:
        return 0


def exstyle_di_hwnd(hwnd):
    """Stili estesi della finestra (WS_EX_TOPMOST/TOOLWINDOW per
    la finestrella PiP), o 0."""
    if sys.platform != "win32" or not hwnd:
        return 0
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
        user32.GetWindowLongPtrW.argtypes = [wintypes.HWND,
                                             ctypes.c_int]
        return int(user32.GetWindowLongPtrW(hwnd, -20))  # GWL_EXSTYLE
    except Exception:
        return 0


def finestra_esiste(hwnd):
    """True se l'handle e' ancora una finestra viva: un handle
    salvato al nascondimento non va ripristinato alla cieca se
    Brave e' stato chiuso e l'handle riusato da altro."""
    if sys.platform != "win32" or not hwnd:
        return False
    try:
        import ctypes
        return bool(ctypes.windll.user32.IsWindow(hwnd))
    except Exception:
        return False


def porta_avanti(hwnd, evita_minimizza=False):
    """Porta la finestra in primo piano. evita_minimizza=True
    salta l'ultimo ripiego minimizza/ripristina: va usato quando
    la finestrella avatar PiP e' aperta, perche' minimizzare
    Brave puo' minimizzare anche la finestrella (finestra
    collegata) e l'avatar sparisce da ricercare con Alt+Tab
    (bug segnalato 26/12/2026). Se il primo piano non si ottiene,
    Brave resta visibile dietro l'avatar: meglio cosi'."""
    if sys.platform != "win32":
        return False
    import ctypes
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    # Ripristina SOLO se minimizzata. SW_RESTORE incondizionato
    # smassimizzava Brave a ogni attivazione: la finestra cambiava
    # dimensioni, il pulsante si spostava e ne' l'immagine tarata ne'
    # le coordinate combaciavano piu'.
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    # Se Brave era nascosto fuori schermo dopo Avatar PiP (o lo e'
    # rimasto da una sessione precedente del programma), rimettilo
    # dov'era PRIMA di portarlo davanti: da fuori schermo il
    # pulsante chiamata non si vede e i click andrebbero a vuoto.
    riporta_sullo_schermo(hwnd)
    if user32.SetForegroundWindow(hwnd) \
            and finestra_in_primo_piano() == hwnd:
        return True
    # Windows a volte rifiuta SetForegroundWindow da un processo in
    # background: agganciarsi al thread della finestra attiva aiuta.
    try:
        attivo = finestra_in_primo_piano()
        thread_attivo = user32.GetWindowThreadProcessId(attivo, None)
        thread_nostro = kernel32.GetCurrentThreadId()
        if thread_attivo and thread_attivo != thread_nostro:
            user32.AttachThreadInput(thread_nostro, thread_attivo, True)
            try:
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)
            finally:
                user32.AttachThreadInput(
                    thread_nostro, thread_attivo, False)
            if finestra_in_primo_piano() == hwnd:
                return True
    except Exception:
        pass
    if evita_minimizza:
        # Niente minimizza/ripristina con l'avatar PiP aperto:
        # potrebbe minimizzare anche la finestrella avatar.
        return finestra_in_primo_piano() == hwnd
    # Ultimo tentativo: minimizza e ripristina (forza il primo piano).
    # Se era massimizzata, SW_RESTORE da minimizzata la rimette
    # massimizzata, quindi le dimensioni non cambiano.
    try:
        era_massimizzata = bool(user32.IsZoomed(hwnd))
        user32.ShowWindow(hwnd, 6)  # SW_MINIMIZE
        time.sleep(0.15)
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        if era_massimizzata and not user32.IsZoomed(hwnd):
            user32.ShowWindow(hwnd, 3)  # SW_MAXIMIZE
        user32.SetForegroundWindow(hwnd)
    except Exception:
        pass
    return finestra_in_primo_piano() == hwnd


def dimensioni_finestra_attiva():
    """(larghezza, altezza) della finestra in primo piano, o (None, None)."""
    if sys.platform != "win32":
        return None, None
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        hwnd = finestra_in_primo_piano()
        rect = wintypes.RECT()
        if hwnd and user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return (rect.right - rect.left, rect.bottom - rect.top)
    except Exception:
        pass
    return None, None


def rettangolo_finestra(hwnd):
    """(sinistra, alto, destra, basso) della finestra, o None."""
    if sys.platform != "win32" or not hwnd:
        return None
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        rect = wintypes.RECT()
        if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return (rect.left, rect.top, rect.right, rect.bottom)
    except Exception:
        pass
    return None


# Posizioni Brave salvate prima di nasconderlo fuori schermo:
# hwnd -> (rettangolo, era_massimizzata). In memoria basta: se il
# programma riparte, riporta_sullo_schermo riconosce comunque la
# posizione nascosta e usa la posizione di ripiego.
_POSIZIONI_SALVATE = {}


def area_lavoro_monitor(hwnd):
    """(sinistra, alto, destra, basso) dell'area di lavoro (schermo
    senza barra delle applicazioni) del monitor che contiene la
    finestra, o None. Con due monitor conta quello di Brave."""
    if sys.platform != "win32" or not hwnd:
        return None
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32

        class MONITORINFO(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.DWORD),
                        ("rcMonitor", wintypes.RECT),
                        ("rcWork", wintypes.RECT),
                        ("dwFlags", wintypes.DWORD)]

        MONITOR_DEFAULTTONEAREST = 2
        # Tipi espliciti: senza restype, ctypes tronca l'handle
        # monitor a int 32 bit e GetMonitorInfoW puo' fallire
        # (area None = Brave mai nascosto, in silenzio).
        user32.MonitorFromWindow.restype = wintypes.HANDLE
        user32.MonitorFromWindow.argtypes = [wintypes.HWND,
                                             wintypes.DWORD]
        user32.GetMonitorInfoW.argtypes = [wintypes.HANDLE,
                                           ctypes.c_void_p]
        monitor = user32.MonitorFromWindow(
            hwnd, MONITOR_DEFAULTTONEAREST)
        if not monitor:
            return None
        info = MONITORINFO()
        info.cbSize = ctypes.sizeof(MONITORINFO)
        if not user32.GetMonitorInfoW(monitor, ctypes.byref(info)):
            return None
        r = info.rcWork
        return (r.left, r.top, r.right, r.bottom)
    except Exception:
        return None


def nascondi_finestra_fuori_schermo(hwnd):
    """Nasconde Brave SENZA minimizzarlo: lo sposta quasi tutto
    sotto il bordo inferiore dello schermo, lasciando visibile
    solo un pezzettino 120x2 pixel in basso a destra.
    Minimizzato, Brave renderebbe la pagina nascosta e l'avatar
    in finestrella si congelerebbe (bug segnalato); cosi'
    la pagina resta visibile per il browser, l'avatar continua a
    muoversi e sul desktop resta solo la finestrella. Salva
    posizione (e se era massimizzata) per rimetterla dov'era alla
    prossima attivazione.

    VERIFICA VERA (bug segnalato 26/12/2026 pomeriggio: "non mi
    minimizza il browser", Brave restava visibile): prima il
    programma si fidava del ritorno di SetWindowPos e non
    controllava dove la finestra era finita davvero. Ora dopo
    ogni tentativo rilegge il rettangolo: nascosta solo se la
    finestra e' davvero quasi tutta sotto l'area di lavoro. Se
    il browser ha respinto/annullato lo spostamento, riprova:
    1) SetWindowPos di nuovo, 2) SetWindowPlacement, 3) finestra
    ridotta (max 480x320) spostata lasciando lo stesso
    pezzettino visibile. Ogni passo nel log con rettangoli
    prima/dopo ed eventuale errore Windows."""
    if sys.platform != "win32" or not hwnd:
        registra_log("nascondi Brave: hwnd non valido (%r)." % (hwnd,))
        return False
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        user32.SetWindowPos.argtypes = [
            wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, ctypes.c_int, wintypes.UINT]
        user32.SetWindowPos.restype = wintypes.BOOL
        area = area_lavoro_monitor(hwnd)
        rect = rettangolo_finestra(hwnd)
        titolo = titolo_di_hwnd(hwnd)
        if not area or not rect:
            registra_log("nascondi Brave: area=%s rect=%s titolo=%r: "
                         "impossibile calcolare lo spostamento."
                         % (area, rect, titolo))
            return False
        era_massimizzata = bool(user32.IsZoomed(hwnd))
        era_minimizzata = bool(user32.IsIconic(hwnd))
        registra_log("nascondi Brave: hwnd=%s titolo=%r rect=%s "
                     "area_lavoro=%s massimizzata=%s minimizzata=%s."
                     % (hwnd, titolo, rect, area, era_massimizzata,
                        era_minimizzata))
        # Salva la posizione originale solo la prima volta: se un
        # tentativo precedente l'ha gia' spostata, non sovrascrivere
        # il punto di ripristino con la posizione nascosta.
        if hwnd not in _POSIZIONI_SALVATE:
            _POSIZIONI_SALVATE[hwnd] = (rect, era_massimizzata)
        if era_massimizzata or era_minimizzata:
            # Da massimizzata/minimizzata non si puo' spostare:
            # ripristina prima (torna alla dimensione normale),
            # poi sposta quella.
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            time.sleep(0.3)
            rect = rettangolo_finestra(hwnd) or rect
            registra_log("nascondi Brave: dopo SW_RESTORE rect=%s "
                         "massimizzata=%s."
                         % (rect, bool(user32.IsZoomed(hwnd))))

        SWP_NOZORDER = 0x0004
        SWP_NOACTIVATE = 0x0010
        SWP_FRAMECHANGED = 0x0020

        def verifica(nome_tentativo):
            time.sleep(0.35)
            dopo = rettangolo_finestra(hwnd)
            nascosta = finestra_nascosta_fuori_schermo(dopo, area)
            registra_log("nascondi Brave: tentativo %s -> rect=%s "
                         "nascosta=%s."
                         % (nome_tentativo, dopo, nascosta))
            return nascosta

        def prova_setwindowpos(nome, x, y, larghezza, altezza):
            ok = user32.SetWindowPos(
                hwnd, None, int(x), int(y), int(larghezza),
                int(altezza),
                SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED)
            errore = kernel32.GetLastError() if not ok else 0
            registra_log("nascondi Brave: %s SetWindowPos(%d, %d, "
                         "%d, %d) ok=%s errore_windows=%s."
                         % (nome, x, y, larghezza, altezza,
                            bool(ok), errore))
            return verifica(nome)

        # 1) Spostamento normale a dimensioni intere, due volte
        # (la seconda se il browser lo ha annullato subito).
        x, y, larghezza, altezza = posizione_fuori_schermo(rect, area)
        if prova_setwindowpos("fuori-schermo", x, y, larghezza, altezza):
            return True
        if prova_setwindowpos("fuori-schermo-2", x, y, larghezza,
                              altezza):
            return True

        # 2) SetWindowPlacement: altra strada Windows per fissare
        # posizione/dimensione normale della finestra.
        try:
            class WINDOWPLACEMENT(ctypes.Structure):
                _fields_ = [("length", wintypes.UINT),
                            ("flags", wintypes.UINT),
                            ("showCmd", wintypes.UINT),
                            ("ptMinPosition", wintypes.POINT),
                            ("ptMaxPosition", wintypes.POINT),
                            ("rcNormalPosition", wintypes.RECT)]
            SW_SHOWNOACTIVATE = 4
            wp = WINDOWPLACEMENT()
            wp.length = ctypes.sizeof(WINDOWPLACEMENT)
            wp.flags = 0
            wp.showCmd = SW_SHOWNOACTIVATE
            wp.rcNormalPosition = wintypes.RECT(
                int(x), int(y), int(x + larghezza),
                int(y + altezza))
            ok = user32.SetWindowPlacement(
                hwnd, ctypes.byref(wp))
            registra_log("nascondi Brave: SetWindowPlacement "
                         "ok=%s errore_windows=%s."
                         % (bool(ok),
                            kernel32.GetLastError() if not ok else 0))
            if verifica("placement"):
                return True
        except Exception as e:
            registra_log("nascondi Brave: SetWindowPlacement "
                         "eccezione %r." % (e,))

        # 3) Finestra ridotta in basso a destra, stesso pezzettino
        # visibile: alcuni browser annullano lo spostamento di una
        # finestra grande quanto lo schermo, quello di una piccola
        # no. La dimensione originale resta salvata per ripristino.
        rect_ora = rettangolo_finestra(hwnd) or rect
        x, y, larghezza, altezza = posizione_ridotta_fuori_schermo(
            rect_ora, area)
        if prova_setwindowpos("ridotta-fuori-schermo", x, y,
                              larghezza, altezza):
            return True

        registra_log("nascondi Brave: FALLITA dopo tutti i "
                     "tentativi, rect finale=%s titolo=%r."
                     % (rettangolo_finestra(hwnd),
                        titolo_di_hwnd(hwnd)))
        return False
    except Exception as e:
        registra_log("nascondi Brave: eccezione %r." % (e,))
        return False


def riporta_sullo_schermo(hwnd):
    """Se la finestra e' nascosta fuori schermo (dopo Avatar PiP),
    la rimette dov'era: posizione salvata ed eventuale
    massimizzazione; senza salvataggio (programma riavviato) la
    riporta visibile nell'angolo in alto a sinistra. Ritorna True
    se l'ha spostata.

    VERIFICA VERA (bug segnalato 26/12/2026: Brave nascosto non si
    riapriva piu' cliccando l'icona nella barra): dopo lo
    spostamento rilegge il rettangolo; se la finestra e' ancora
    fuori schermo riprova con la posizione di ripiego e poi
    massimizzando. Se era minimizzata (primo click sull'icona
    della barra su finestra attiva) la ripristina prima, o
    SetWindowPos agirebbe sulla posizione di ripristino senza
    farla ricomparire."""
    if sys.platform != "win32" or not hwnd:
        return False
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.SetWindowPos.argtypes = [
            wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, ctypes.c_int, wintypes.UINT]
        user32.SetWindowPos.restype = wintypes.BOOL
        salvata = _POSIZIONI_SALVATE.pop(hwnd, None)
        area = area_lavoro_monitor(hwnd)
        rect = rettangolo_finestra(hwnd)
        if salvata is None and not finestra_nascosta_fuori_schermo(
                rect, area):
            return False
        registra_log("riporta Brave: hwnd=%s titolo=%r rect=%s "
                     "area_lavoro=%s posizione_salvata=%s "
                     "minimizzata=%s."
                     % (hwnd, titolo_di_hwnd(hwnd), rect, area,
                        salvata, bool(user32.IsIconic(hwnd))))
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            time.sleep(0.3)
            rect = rettangolo_finestra(hwnd) or rect
        SWP_NOZORDER = 0x0004
        SWP_FRAMECHANGED = 0x0020

        def prova(nome, x, y, larghezza, altezza):
            user32.SetWindowPos(
                hwnd, None, int(x), int(y), int(larghezza),
                int(altezza), SWP_NOZORDER | SWP_FRAMECHANGED)
            time.sleep(0.35)
            dopo = rettangolo_finestra(hwnd)
            visibile = not finestra_nascosta_fuori_schermo(dopo, area)
            registra_log("riporta Brave: tentativo %s -> rect=%s "
                         "visibile=%s." % (nome, dopo, visibile))
            return visibile

        if salvata is not None:
            (s, a, d, b), era_massimizzata = salvata
            if prova("posizione salvata", s, a, d - s, b - a):
                if era_massimizzata:
                    user32.ShowWindow(hwnd, 3)  # SW_MAXIMIZE
                registra_log("brave riportato sullo schermo "
                             "(posizione salvata, massimizzata=%s)."
                             % era_massimizzata)
                return True
        if area and rect:
            x, y, larghezza, altezza = posizione_ripristino(
                rect, area)
            if prova("posizione di ripiego", x, y, larghezza,
                     altezza):
                registra_log("brave riportato sullo schermo "
                             "(posizione di ripiego).")
                return True
        # Ultima spiaggia: massimizza. Da fuori schermo Windows
        # massimizza sul monitor della finestra: ricompare di
        # sicuro, anche se a tutto schermo.
        user32.ShowWindow(hwnd, 3)  # SW_MAXIMIZE
        time.sleep(0.35)
        dopo = rettangolo_finestra(hwnd)
        visibile = not finestra_nascosta_fuori_schermo(dopo, area)
        registra_log("riporta Brave: tentativo massimizza -> "
                     "rect=%s visibile=%s." % (dopo, visibile))
        return visibile
    except Exception as e:
        registra_log("riporta Brave: eccezione %r." % (e,))
        return False


def dettaglio_finestra_brave(hwnd, titolo, processo):
    """Segnali di una finestra Brave per classificarla principale
    o finestrella PiP: titolo, rettangolo/dimensioni, classe,
    proprietario, stili estesi, handle salvato al nascondimento,
    posizione fuori schermo, minimizzata."""
    rect = rettangolo_finestra(hwnd)
    minimizzata = False
    if sys.platform == "win32":
        try:
            import ctypes
            minimizzata = bool(ctypes.windll.user32.IsIconic(hwnd))
        except Exception:
            minimizzata = False
    dettaglio = {
        "hwnd": hwnd,
        "titolo": titolo,
        "processo": processo,
        "rect": rect,
        "larghezza": (rect[2] - rect[0]) if rect else 0,
        "altezza": (rect[3] - rect[1]) if rect else 0,
        "classe": classe_di_hwnd(hwnd),
        "proprietario": proprietario_di_hwnd(hwnd),
        "exstyle": exstyle_di_hwnd(hwnd),
        "salvata": hwnd in _POSIZIONI_SALVATE,
        "nascosta": finestra_nascosta_fuori_schermo(
            rect, area_lavoro_monitor(hwnd)),
        "minimizzata": minimizzata,
    }
    dettaglio["classificazione"] = classifica_finestra_brave(dettaglio)
    dettaglio["pip_definita"] = e_pip_definita(dettaglio)
    return dettaglio


def dettagli_finestre_brave():
    """Dettagli di tutte le finestre Brave vive adesso, principale
    e finestrella PiP comprese: la base unica per nascondimento,
    "Mostra Brave", ripristino a fine chiamata e recupero
    all'avvio, cosi' la distinzione principale/PiP e' la stessa
    ovunque. Gli handle salvati non piu' vivi vengono scartati
    (Brave chiuso: un handle riusato da altro non va toccato)."""
    for hwnd in list(_POSIZIONI_SALVATE):
        if not finestra_esiste(hwnd):
            registra_log("finestre Brave: handle salvato hwnd=%s "
                         "non esiste piu' (Brave chiuso?): "
                         "posizione salvata scartata." % hwnd)
            _POSIZIONI_SALVATE.pop(hwnd, None)
    dettagli = []
    for hwnd, titolo, processo in finestre_con_processo():
        if e_finestra_brave(titolo, processo):
            dettagli.append(
                dettaglio_finestra_brave(hwnd, titolo, processo))
    return dettagli


def registra_log_finestre_brave(contesto, dettagli=None):
    """Elenco diagnostico delle finestre Brave viste (handle,
    titolo, dimensioni, posizione, classe, proprietario, stili,
    salvata/nascosta, classificazione principale/PiP): a ogni
    nascondimento e a ogni "Mostra Brave", cosi' se la
    finestrella avatar viene ancora confusa col browser si
    capisce subito da muse_log.txt quale segnale mancava."""
    if dettagli is None:
        dettagli = dettagli_finestre_brave()
    if not dettagli:
        registra_log("%s: nessuna finestra Brave vista." % contesto)
        return dettagli
    registra_log("%s: finestre Brave viste: %d."
                 % (contesto, len(dettagli)))
    for d in dettagli:
        registra_log(
            "  brave hwnd=%s titolo=%r dimensioni=%sx%s rect=%s "
            "classe=%r proprietario=%s exstyle=0x%x salvata=%s "
            "nascosta_fuori_schermo=%s minimizzata=%s "
            "classificazione=%s pip_definita=%s"
            % (d["hwnd"], d["titolo"], d["larghezza"], d["altezza"],
               d["rect"], d["classe"], d["proprietario"],
               d["exstyle"] or 0, d["salvata"], d["nascosta"],
               d["minimizzata"], d["classificazione"],
               d["pip_definita"]))
    return dettagli


def finestre_brave_nascoste():
    """Handle delle finestre PRINCIPALI Brave nascoste fuori
    schermo adesso (handle salvato al nascondimento oppure
    rettangolo fuori schermo, anche da una sessione precedente
    del programma): per ripristino a fine chiamata e recupero
    all'avvio. La finestrella avatar PiP non conta mai come
    Brave nascosto, nemmeno se salvata per errore da una
    versione precedente."""
    return scegli_finestre_brave_nascoste(dettagli_finestre_brave())


def mostra_brave():
    """Pulsante "Mostra Brave": riporta sullo schermo la finestra
    PRINCIPALE di Brave nascosta fuori schermo (handle esatto
    salvato al nascondimento) e la porta in primo piano. Mai la
    finestrella avatar PiP: e' sempre in primo piano, quindi in
    ordine di schermo viene prima della principale, e prenderla
    come "Brave" e' il bug segnalato il 26/12/2026
    ("quando clicco mostra Brave mi mostra l'avatar"). Se
    nessuna principale e' nascosta, porta davanti la principale
    visibile piu' grande. Se si vede solo la finestrella, lo
    dice invece di mostrarla come fosse il browser.
    Ritorna (ok, messaggio)."""
    if sys.platform != "win32":
        return False, "Mostra browser funziona solo su Windows."
    dettagli = registra_log_finestre_brave("mostra Brave")
    da_mostrare = scegli_brave_da_mostrare(dettagli)
    if not da_mostrare:
        if dettagli:
            registra_log("mostra Brave: vista solo la finestrella "
                         "avatar PiP, nessuna finestra principale "
                         "Brave: non mostro l'avatar come Brave.")
            return False, ("Vedo solo la finestrella avatar, non "
                           "la finestra principale del browser: "
                           "controlla che il browser sia aperto, e se "
                           "resta cosi' mandami muse_log.txt.")
        registra_log("mostra Brave: nessuna finestra Brave trovata.")
        return False, "%s non risulta aperto." % nome_browser()
    registra_log("mostra Brave: finestra principale scelta=%s "
                 "(handle salvato/nascosta/principale piu' grande; "
                 "finestrella PiP esclusa)." % (da_mostrare,))
    ripristinate = 0
    for hwnd in da_mostrare:
        if riporta_sullo_schermo(hwnd):
            ripristinate += 1
    # Porta davanti la principale scelta (di solito una sola).
    # Senza minimizzare: con l'avatar PiP aperto, minimizzare
    # Brave puo' minimizzare anche la finestrella avatar.
    porta_avanti(da_mostrare[-1], evita_minimizza=True)
    registra_log("mostra Brave: finestre principali=%s "
                 "ripristinate=%d titolo=%r primo_piano=%s."
                 % (da_mostrare, ripristinate,
                    titolo_di_hwnd(da_mostrare[-1]),
                    finestra_in_primo_piano()))
    if ripristinate:
        return True, "browser riportato sullo schermo."
    scelte = [d for d in dettagli if d["hwnd"] in da_mostrare]
    if any(d["salvata"] or d["nascosta"] for d in scelte):
        # Era nascosta ma non e' tornata visibile: non dire che
        # e' a posto, e l'App tiene la registrazione per la
        # fine chiamata.
        return False, ("Il browser non e' tornato sullo schermo: "
                       "riprova, e se resta fuori mandami "
                       "muse_log.txt.")
    return True, "Browser portato in primo piano."


def avatar_pip_confermato():
    """True se il marcatore Avatar PiP e' nel titolo di qualche
    finestra Brave (principale o finestrella): la finestrella e'
    aperta. Il marcatore si accetta da qualunque processo Brave
    o titolo: prima, se la lettura del processo dava un
    risultato strano, la conferma veniva scartata e Brave
    restava visibile."""
    dettagli = dettagli_finestre_brave()
    if avatar_pip_confermato_da_candidati(dettagli):
        return True
    # Marcatore su finestra non riconosciuta come Brave (processo
    # illeggibile): accettalo comunque come conferma, ma la
    # finestra da nascondere resta scelta tra le principali.
    for hwnd, titolo, processo in finestre_con_processo():
        if e_titolo_avatar_pip(titolo):
            registra_log("avatar pip: marcatore su finestra non "
                         "Brave hwnd=%s processo=%r titolo=%r: "
                         "conferma accettata, nascondo solo la "
                         "principale Brave." % (hwnd, processo,
                                                 titolo))
            return True
    return False



def finestra_avatar_pip_attivo():
    """Handle della finestra PRINCIPALE Brave la cui scheda
    segnala Avatar PiP attivo, o None. Mai la finestrella
    stessa, anche se porta lo stesso titolo col marcatore:
    nascondere/riportare lei invece di Brave e' il bug
    segnalato dall'utente il 26/12/2026."""
    return scegli_finestra_principale_marker(
        dettagli_finestre_brave())


def titoli_finestre_brave():
    """Titoli esatti delle finestre Brave in questo momento, per il
    log quando la conferma Avatar PiP non arriva: si vede subito
    se il marcatore c'e' o se il sito ha riscritto il titolo."""
    return [d["titolo"] or "(senza titolo)"
            for d in dettagli_finestre_brave()]


def _chiudi_finestra_windows(hwnd):
    """WM_CLOSE a una finestrella PiP: per la PiP classica e per
    la Document PiP Chrome/Brave la chiude senza chiudere la
    scheda. True se il messaggio e' stato consegnato."""
    if sys.platform != "win32" or not hwnd:
        return False
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT,
                                        wintypes.WPARAM, wintypes.LPARAM]
        user32.PostMessageW.restype = wintypes.BOOL
        return bool(user32.PostMessageW(hwnd, 0x0010, 0, 0))  # WM_CLOSE
    except Exception:
        return False


def _sposta_finestra_lontano(hwnd):
    """Ripiego se una PiP vecchia non si chiude: spostala in alto
    a sinistra, lontano dal pulsante Avatar PiP in basso a
    destra, cosi' il click non ci finisce sopra."""
    if sys.platform != "win32" or not hwnd:
        return False
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.SetWindowPos.argtypes = [
            wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, ctypes.c_int, wintypes.UINT]
        user32.SetWindowPos.restype = wintypes.BOOL
        rect = rettangolo_finestra(hwnd)
        larghezza = rect[2] - rect[0] if rect else 320
        altezza = rect[3] - rect[1] if rect else 240
        return bool(user32.SetWindowPos(
            hwnd, None, 12, 12, int(larghezza), int(altezza),
            0x0004 | 0x0010))  # NOZORDER | NOACTIVATE
    except Exception:
        return False


def chiudi_finestre_pip(motivo, solo_hwnd=None):
    """Chiude le finestrelle PiP Brave aperte (avatar + "l'assistente
    al lavoro"), mai la finestra principale. Verifica che
    spariscano; se una resta, la sposta lontano dal pulsante
    Avatar PiP (in basso a destra) come ripiego. Ritorna il
    numero di finestrelle chiuse. Ogni passo nel log."""
    if sys.platform != "win32":
        return 0
    dettagli = registra_log_finestre_brave(
        "chiudi PiP (%s)" % motivo)
    bersagli = scegli_finestre_pip_da_chiudere(dettagli)
    if solo_hwnd is not None:
        bersagli = [h for h in bersagli if h in solo_hwnd]
    if not bersagli:
        registra_log("chiudi PiP (%s): nessuna finestrella PiP "
                     "aperta." % motivo)
        return 0
    for hwnd in bersagli:
        ok = _chiudi_finestra_windows(hwnd)
        registra_log("chiudi PiP (%s): WM_CLOSE hwnd=%s ok=%s "
                     "titolo=%r." % (motivo, hwnd, ok,
                                     titolo_di_hwnd(hwnd)))
    # Verifica: le finestrelle devono sparire davvero.
    rimaste = list(bersagli)
    for _ in range(10):
        time.sleep(0.3)
        vive = {d["hwnd"] for d in dettagli_finestre_brave()}
        rimaste = [h for h in bersagli if h in vive]
        if not rimaste:
            break
    chiuse = len(bersagli) - len(rimaste)
    for hwnd in rimaste:
        spostata = _sposta_finestra_lontano(hwnd)
        registra_log("chiudi PiP (%s): hwnd=%s non si e' chiusa, "
                     "spostata in alto a sinistra lontano dal "
                     "pulsante Avatar PiP: %s."
                     % (motivo, hwnd, spostata))
    registra_log("chiudi PiP (%s): chiuse=%d rimaste=%s "
                 "marcatore titolo ancora presente=%s."
                 % (motivo, chiuse, rimaste,
                    avatar_pip_confermato()))
    return chiuse


def registra_log(messaggio):
    """Riga di log locale (solo esiti e titoli finestra, niente audio):
    se qualcosa fallisce di nuovo, qui si vede cosa aveva trovato."""
    try:
        # Migrazione v3.1: il vecchio muse_log.txt diventa
        # muse_log.txt senza perdere lo storico.
        if not LOG_PATH.exists() and LOG_PATH_VECCHIO.exists():
            try:
                LOG_PATH_VECCHIO.rename(LOG_PATH)
            except Exception:
                pass
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"),
                                 messaggio))
    except Exception:
        pass


def registra_log_finestre(finestre):
    """Elenco diagnostico delle finestre trovate, con processo e
    titolo ESATTO: e' la prima cosa da guardare se Muse gia' aperto
    non viene riconosciuto (titolo senza 'muse'? processo illeggibile?
    Brave minimizzato?). Solo nel log locale, niente audio."""
    if not finestre:
        registra_log("finestre trovate: nessuna")
        return
    registra_log("finestre trovate: %d" % len(finestre))
    for hwnd, titolo, processo in finestre[:30]:
        registra_log("  finestra hwnd=%s processo=%r titolo=%r brave=%s "
                     "muse=%s" % (hwnd, processo or "(illeggibile)",
                                  titolo, e_finestra_brave(titolo, processo),
                                  e_titolo_muse(titolo)))


def premi_ctrl_pagedown():
    """Ctrl+PagGiu': in Brave passa alla scheda successiva."""
    if sys.platform != "win32":
        return False
    import ctypes
    user32 = ctypes.windll.user32
    VK_CONTROL, VK_NEXT = 0x11, 0x22
    KEYEVENTF_KEYUP = 0x0002
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    user32.keybd_event(VK_NEXT, 0, 0, 0)
    user32.keybd_event(VK_NEXT, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
    return True


def premi_ctrl_w():
    """Ctrl+W: in Brave chiude la scheda attiva. Usato solo per i
    doppioni Muse col marcatore estensione, mai sulla scheda con
    la chiamata e mai su schede non-Muse."""
    if sys.platform != "win32":
        return False
    import ctypes
    user32 = ctypes.windll.user32
    VK_CONTROL, VK_W = 0x11, 0x57
    KEYEVENTF_KEYUP = 0x0002
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    user32.keybd_event(VK_W, 0, 0, 0)
    user32.keybd_event(VK_W, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
    return True


def chiudi_schede_muse_doppie(cfg, hwnd_keeper):
    """Chiude tutte le altre schede Muse, tenendo solo quella
    attiva nella finestra hwnd_keeper (richiesta dell'utente
    26/12/2026). Solo prima della chiamata: con chiamata in
    corso (microfono Brave in uso) non si chiude niente, cosi'
    la scheda con la chiamata non rischia mai. Solo schede col
    marcatore unico dell'estensione v1.6: non-Muse mai toccate.
    Anche le schede Muse in altre finestre Brave vengono
    chiuse. Ogni errore viene loggato e non blocca la chiamata.
    Ritorna quante schede ha chiuso."""
    if not cfg.get("chiudi_schede_muse_doppie", True):
        return 0
    if microfono_brave_in_uso():
        registra_log("schede doppie: chiamata in corso "
                     "(microfono Brave in uso): non chiudo niente.")
        return 0
    if not hwnd_keeper:
        registra_log("schede doppie: nessuna finestra da tenere.")
        return 0
    # v3.3: riprove per portare davanti la finestra da tenere
    # (prima un solo tentativo: se falliva, le doppie restavano
    # aperte, "a volte si' a volte no").
    for _tentativo in range(5):
        if finestra_in_primo_piano() == hwnd_keeper:
            break
        porta_avanti(hwnd_keeper, evita_minimizza=True)
        time.sleep(0.1)
    if finestra_in_primo_piano() != hwnd_keeper:
        registra_log("schede doppie: finestra da tenere non in "
                     "primo piano dopo 5 tentativi (hwnd=%s "
                     "davanti=%s titolo=%r): salto."
                     % (hwnd_keeper, finestra_in_primo_piano(),
                        titolo_di_hwnd(hwnd_keeper)))
        return 0
    registra_log("schede doppie: inizio, finestra keeper "
                 "hwnd=%s titolo=%r titoli finestre browser=%r"
                 % (hwnd_keeper, titolo_di_hwnd(hwnd_keeper),
                    titoli_finestre_brave()))
    # Aspetta il marcatore scheda dell'estensione: dopo la
    # chiusura PiP di fine chiamata / riattivazione il titolo
    # puo' metterci un attimo a tornare col codice unico.
    keeper_id = None
    for _tentativo in range(15):  # fino a ~1,5s, controllo rapido
        keeper_id = id_scheda_muse(titolo_di_hwnd(hwnd_keeper))
        if keeper_id is not None:
            break
        time.sleep(0.1)
    keeper_senza_marcatore = False
    if keeper_id is None:
        titolo_keeper = titolo_di_hwnd(hwnd_keeper)
        if not (e_titolo_muse(titolo_keeper)
                or e_titolo_avatar_pip(titolo_keeper)):
            registra_log("schede doppie: scheda attiva senza "
                         "marcatore e non Muse (titolo=%r): "
                         "non chiudo niente." % (titolo_keeper,))
            return 0
        # Scheda attiva Muse senza codice: tienila comunque e
        # chiudi le altre schede Muse col codice (v2.6).
        keeper_senza_marcatore = True
        keeper_id = "__keeper_senza_marcatore__"
        registra_log("schede doppie: scheda attiva Muse senza "
                     "codice (titolo=%r): la tengo e chiudo le "
                     "altre schede Muse col codice."
                     % (titolo_keeper,))
    attesa = float(cfg.get("attesa_cambio_scheda_secondi", 0.25))
    max_schede = cfg.get("max_schede_da_cercare", 20)
    totale = 0

    def azioni(hwnd):
        def leggi():
            return titolo_di_hwnd(hwnd) \
                if finestra_in_primo_piano() == hwnd else ""
        def cambia():
            if finestra_in_primo_piano() == hwnd:
                premi_ctrl_pagedown()
        def chiudi():
            # Ultima verifica prima di Ctrl+W: finestra giusta in
            # primo piano e scheda col marcatore Muse. Ritorna
            # True solo se Ctrl+W e' stato mandato davvero:
            # chi chiama verifica poi che la scheda sparisca.
            if finestra_in_primo_piano() != hwnd:
                registra_log("schede doppie: Ctrl+W saltato, "
                             "finestra hwnd=%s non in primo "
                             "piano (davanti=%s)."
                             % (hwnd, finestra_in_primo_piano()))
                return False
            titolo = titolo_di_hwnd(hwnd)
            if id_scheda_muse(titolo) is None:
                registra_log("schede doppie: Ctrl+W saltato, "
                             "scheda senza marcatore: %r" % (titolo,))
                return False
            registra_log("schede doppie: chiudo scheda Muse "
                         "doppione %r (hwnd=%s)." % (titolo, hwnd))
            return bool(premi_ctrl_w())
        return leggi, cambia, chiudi

    try:
        leggi, cambia, chiudi = azioni(hwnd_keeper)
        chiuse, completo = chiudi_doppioni_muse(
            leggi, cambia, chiudi, max_schede=max_schede,
            attesa_secondi=attesa, keeper_id=keeper_id,
            keeper_senza_marcatore=keeper_senza_marcatore,
            log=registra_log)
        totale += chiuse
        if not completo:
            # Un secondo tentativo completo prima di proseguire
            # con la chiamata (v3.3): titolo lento o primo piano
            # perso al primo giro non devono lasciare doppioni.
            registra_log("schede doppie: giro incompleto nella "
                         "finestra principale, riprovo una volta.")
            for _tentativo in range(5):
                if finestra_in_primo_piano() == hwnd_keeper:
                    break
                porta_avanti(hwnd_keeper, evita_minimizza=True)
                time.sleep(0.1)
            if finestra_in_primo_piano() == hwnd_keeper:
                chiuse, completo = chiudi_doppioni_muse(
                    leggi, cambia, chiudi, max_schede=max_schede,
                    attesa_secondi=attesa, keeper_id=keeper_id,
                    keeper_senza_marcatore=keeper_senza_marcatore,
                    log=registra_log)
                totale += chiuse
        registra_log("schede doppie: finestra principale hwnd=%s "
                     "keeper=%s chiuse=%d giro_completo=%s "
                     "titolo=%r."
                     % (hwnd_keeper, keeper_id, chiuse, completo,
                        titolo_di_hwnd(hwnd_keeper)))
        # Altre finestre Brave principali: chiudi le loro schede
        # Muse (la scheda da tenere e' in hwnd_keeper).
        # Anche finestre minimizzate: una scheda Muse doppia
        # li' dentro restava aperta (v3.3). Escluse solo quelle
        # nascoste fuori schermo (chiamata/PiP).
        altre = [d["hwnd"] for d in dettagli_finestre_brave()
                 if d["hwnd"] != hwnd_keeper
                 and classifica_finestra_brave(d) == "principale"
                 and not d["nascosta"]]
        for hwnd in altre:
            if microfono_brave_in_uso():
                registra_log("schede doppie: chiamata partita, "
                             "fermo la chiusura nelle altre "
                             "finestre.")
                break
            for _tentativo in range(5):
                if finestra_in_primo_piano() == hwnd:
                    break
                porta_avanti(hwnd)
                time.sleep(0.1)
            if finestra_in_primo_piano() != hwnd:
                registra_log("schede doppie: altra finestra "
                             "hwnd=%s non portata davanti dopo "
                             "5 tentativi titolo=%r: salto."
                             % (hwnd, titolo_di_hwnd(hwnd)))
                continue
            leggi, cambia, chiudi = azioni(hwnd)
            chiuse, completo = chiudi_doppioni_muse(
                leggi, cambia, chiudi, max_schede=max_schede,
                attesa_secondi=attesa, keeper_id=None,
                log=registra_log)
            totale += chiuse
            registra_log("schede doppie: altra finestra hwnd=%s "
                         "chiuse=%d giro_completo=%s titolo=%r."
                         % (hwnd, chiuse, completo,
                            titolo_di_hwnd(hwnd)))
        # Torna alla scheda da tenere e VERIFICA che sia davanti
        # prima di proseguire col pulsante chiamata.
        for _tentativo in range(5):
            if finestra_in_primo_piano() == hwnd_keeper:
                break
            porta_avanti(hwnd_keeper)
            time.sleep(0.1)
        registra_log("schede doppie: ritorno al keeper hwnd=%s "
                     "in_primo_piano=%s titolo=%r"
                     % (hwnd_keeper,
                        finestra_in_primo_piano() == hwnd_keeper,
                        titolo_di_hwnd(hwnd_keeper)))
    except Exception as e:
        registra_log("schede doppie: errore %r, continuo con la "
                     "chiamata." % (e,))
        try:
            porta_avanti(hwnd_keeper)
        except Exception:
            pass
    if totale:
        registra_log("schede doppie: chiuse %d schede Muse, "
                     "resta solo quella attiva." % totale)
    return totale


def chiudi_scheda_muse_chiamata(hwnd, id_atteso=None, motivo="",
                                consenti_microfono_sconosciuto=False):
    """Chiude con Ctrl+W SOLO la scheda Muse della chiamata
    (v2.5), dopo che le finestrelle PiP sono state chiuse e
    browser riportato sullo schermo. Ultima verifica completa
    subito prima del tasto (vedi decidi_chiusura_scheda_muse):
    handle esatto, finestra principale visibile in primo
    piano, microfono libero, codice/titolo Muse giusto. Se
    l'utente nel frattempo e' passato a un'altra scheda o a un
    altro programma, non si chiude niente. Se era l'unica
    scheda, Brave resta su una nuova scheda o si chiude da
    solo secondo il suo comportamento: qui non si forza mai
    la chiusura dell'intero Brave. Ritorna True se Ctrl+W e'
    stato mandato alla scheda giusta."""
    if sys.platform != "win32" or not hwnd:
        return False
    # Breve attesa: alla chiusura PiP l'estensione ripristina
    # il titolo originale col codice unico della scheda.
    for _tentativo in range(6):
        dettagli = dettagli_finestre_brave()
        dettaglio = next((d for d in dettagli
                          if d["hwnd"] == hwnd), None)
        consentita, ragione = decidi_chiusura_scheda_muse(
            dettaglio, hwnd, id_atteso, finestra_in_primo_piano(),
            microfono_brave_in_uso(),
            consenti_microfono_sconosciuto)
        if consentita:
            break
        # Solo il titolo puo' sistemarsi da solo in un attimo
        # (marcatore -> codice scheda): gli altri motivi sono
        # definitivi, niente attese e niente Ctrl+W.
        if ragione != "scheda attiva non e' la Muse della chiamata":
            registra_log("chiudi scheda Muse (%s): saltata, %s "
                         "(hwnd=%s titolo=%r primo_piano=%s)."
                         % (motivo, ragione, hwnd,
                            dettaglio["titolo"] if dettaglio else None,
                            finestra_in_primo_piano()))
            return False
        time.sleep(0.4)
    else:
        registra_log("chiudi scheda Muse (%s): saltata, %s "
                     "(hwnd=%s titolo=%r)."
                     % (motivo, ragione, hwnd,
                        dettaglio["titolo"] if dettaglio else None))
        return False
    titolo_prima = dettaglio["titolo"]
    # Ricontrollo immediato: niente deve essere cambiato tra
    # la decisione e il tasto.
    if finestra_in_primo_piano() != hwnd \
            or titolo_di_hwnd(hwnd) != titolo_prima \
            or microfono_brave_in_uso():
        registra_log("chiudi scheda Muse (%s): saltata, cambiato "
                     "qualcosa prima di Ctrl+W (titolo=%r "
                     "primo_piano=%s)."
                     % (motivo, titolo_di_hwnd(hwnd),
                        finestra_in_primo_piano()))
        return False
    registra_log("chiudi scheda Muse (%s): Ctrl+W sulla scheda "
                 "della chiamata hwnd=%s titolo=%r."
                 % (motivo, hwnd, titolo_prima))
    premi_ctrl_w()
    # Verifica: titolo cambiato (altra scheda/nuova scheda) o
    # finestra chiusa (era l'unica scheda: Brave puo' chiudersi
    # da solo, non lo forziamo noi).
    for _ in range(20):
        time.sleep(0.1)
        if not finestra_esiste(hwnd):
            registra_log("chiudi scheda Muse (%s): scheda chiusa, "
                         "finestra Brave chiusa con lei (era "
                         "l'unica scheda)." % motivo)
            return True
        titolo_dopo = titolo_di_hwnd(hwnd)
        if titolo_dopo != titolo_prima:
            registra_log("chiudi scheda Muse (%s): scheda chiusa, "
                         "ora attiva %r." % (motivo, titolo_dopo))
            return True
    registra_log("chiudi scheda Muse (%s): Ctrl+W mandato ma "
                 "titolo invariato %r: verifica NON riuscita, "
                 "la scheda risulta ancora aperta."
                 % (motivo, titolo_di_hwnd(hwnd)))
    return False


def titolo_finestra_attiva():
    if sys.platform != "win32":
        return ""
    import ctypes
    user32 = ctypes.windll.user32
    hwnd = finestra_in_primo_piano()
    lunghezza = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(lunghezza + 1)
    user32.GetWindowTextW(hwnd, buf, lunghezza + 1)
    return buf.value


def browser_in_esecuzione(browser=None):
    """True/False se il browser scelto (o un Chromium qualsiasi
    in automatico) e' tra i processi; None se non verificabile.
    Serve a non restare in pausa se il browser si chiude/crasha
    durante la chiamata lasciando il registro 'in uso'."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [("dwSize", wintypes.DWORD),
                        ("cntUsage", wintypes.DWORD),
                        ("th32ProcessID", wintypes.DWORD),
                        ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
                        ("th32ModuleID", wintypes.DWORD),
                        ("cntThreads", wintypes.DWORD),
                        ("th32ParentProcessID", wintypes.DWORD),
                        ("pcPriClassBase", ctypes.c_long),
                        ("dwFlags", wintypes.DWORD),
                        ("szExeFile", ctypes.c_wchar * 260)]

        kernel32 = ctypes.windll.kernel32
        snapshot = kernel32.CreateToolhelp32Snapshot(0x2, 0)  # SNAPPROCESS
        if snapshot == -1:
            return None
        try:
            entry = PROCESSENTRY32W()
            entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
            ok = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
            while ok:
                scelto = normalizza_browser(
                    _BROWSER_SELEZIONATO if browser is None else browser)
                ids = BROWSER_ORDINE if scelto == "auto" else (scelto,)
                exe = {e for bid in ids for e in BROWSERS[bid]["exe"]}
                if entry.szExeFile.lower() in exe:
                    return True
                ok = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
            return False
        finally:
            kernel32.CloseHandle(snapshot)
    except Exception:
        return None


def brave_in_esecuzione():
    """Nome storico: browser scelto in esecuzione."""
    return browser_in_esecuzione()


def microfono_browser_in_uso():
    """True se Brave sta usando il microfono adesso, False se no,
    None se il rilevamento non e' disponibile su questo PC.

    Legge HKCU\\...\\CapabilityAccessManager\\ConsentStore\\microphone:
    per ogni app Windows registra LastUsedTimeStart/Stop; stop == 0 con
    start > 0 significa 'in uso in questo momento'. Contano solo le
    voci di Brave: questo programma usa il microfono di continuo per
    ascoltare "il nome scelto" e va ignorato."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
    except ImportError:
        return None
    base = (r"Software\Microsoft\Windows\CurrentVersion"
            r"\CapabilityAccessManager\ConsentStore\microphone")
    voci = []
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, base) as chiave:
            # App "packaged" stanno direttamente qui; le altre (Brave)
            # sotto NonPackaged, con il percorso e '#' al posto di '\\'.
            contenitori = [chiave]
            try:
                contenitori.append(winreg.OpenKey(chiave, "NonPackaged"))
            except OSError:
                pass
            for contenitore in contenitori:
                i = 0
                while True:
                    try:
                        nome = winreg.EnumKey(contenitore, i)
                    except OSError:
                        break
                    i += 1
                    try:
                        with winreg.OpenKey(contenitore, nome) as sotto:
                            try:
                                start, _ = winreg.QueryValueEx(
                                    sotto, "LastUsedTimeStart")
                            except OSError:
                                start = 0
                            try:
                                stop, _ = winreg.QueryValueEx(
                                    sotto, "LastUsedTimeStop")
                            except OSError:
                                stop = 0
                            voci.append((nome, start, stop))
                    except OSError:
                        continue
    except OSError:
        return None
    if microfono_browser_in_uso_da_voci(voci) and browser_in_esecuzione() is False:
        return False  # registro rimasto "in uso" ma Brave e' chiuso
    return microfono_browser_in_uso_da_voci(voci)


def microfono_brave_in_uso():
    """Nome storico: microfono del browser scelto."""
    return microfono_browser_in_uso()


class CercatorePulsante:
    """Cerca il pulsante chiamata dalle immagini tarate (normale +
    hover), prima intorno alle coordinate tarate e poi a schermo
    intero, in scala di grigi e con tolleranza se opencv c'e'.

    Serve in tre momenti dell'attivazione: controllo immediato
    (pulsante gia' visibile = Muse gia' davanti, clicca subito),
    a ogni scheda durante il giro in Brave (titolo Muse OPPURE
    pulsante visibile), e attesa attiva dopo l'apertura a freddo.
    Prima di cercare sposta il mouse lontano dal pulsante, cosi'
    niente hover/tooltip sopra (bug hover dell'utente)."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.x, self.y = cfg.get("click_x"), cfg.get("click_y")
        self.template = [p for p in (TEMPLATE_PATH, TEMPLATE_HOVER_PATH)
                         if p.exists()]
        self.pyautogui = None
        self.regione = None
        self._mouse_parcheggiato = False
        try:
            import pyautogui
        except ImportError:
            return
        pyautogui.FAILSAFE = True
        self.pyautogui = pyautogui
        try:
            larghezza, altezza = pyautogui.size()
        except Exception:
            larghezza = altezza = 0
        self.larghezza_schermo = larghezza
        self.altezza_schermo = altezza
        self.regione = regione_ricerca(
            self.x, self.y,
            cfg.get("raggio_ricerca_pulsante_pixel", 240),
            larghezza, altezza)

    @property
    def disponibile(self):
        return self.pyautogui is not None and bool(self.template)

    def parcheggia_mouse(self):
        """Mouse lontano dal pulsante: aspetto normale, niente hover.
        Una volta sola per attivazione."""
        if self._mouse_parcheggiato or self.pyautogui is None:
            return
        self._mouse_parcheggiato = True
        try:
            if self.x is not None and self.y is not None:
                lontano = punto_lontano(
                    int(self.x), int(self.y),
                    self.larghezza_schermo, self.altezza_schermo)
            else:
                lontano = (30, self.altezza_schermo - 30)
            self.pyautogui.moveTo(lontano[0], lontano[1], duration=0.1)
            time.sleep(0.3)  # hover/tooltip devono sparire
        except Exception:
            pass

    def _cerca_in(self, percorso, reg):
        # Con opencv: confronto tollerante (confidence). Senza opencv
        # pyautogui solleva un'eccezione: ripiega sul confronto esatto
        # in scala di grigi (l'hover cambia soprattutto i colori).
        confidenza = self.cfg.get("confidenza_immagine_pulsante", 0.8)
        tentativi = []
        if confidenza:
            tentativi.append({"confidence": float(confidenza),
                              "grayscale": True, "region": reg})
        tentativi.append({"grayscale": True, "region": reg})
        tentativi.append({"region": reg})
        for kwargs in tentativi:
            if kwargs.get("region") is None:
                kwargs.pop("region", None)
            try:
                punto = self.pyautogui.locateCenterOnScreen(
                    str(percorso), **kwargs)
            except Exception:
                continue
            if punto is not None:
                return punto
        return None

    def cerca(self):
        """Punto del pulsante se visibile adesso, altrimenti None."""
        if not self.disponibile:
            return None
        self.parcheggia_mouse()
        for percorso in self.template:
            punto = self._cerca_in(percorso, self.regione)
            if punto is not None:
                return punto
        if self.regione is not None:
            for percorso in self.template:
                punto = self._cerca_in(percorso, None)
                if punto is not None:
                    return punto
        return None

    def cerca_con_attesa(self, tentativi=4, intervallo_secondi=0.1):
        """Come cerca(), ma riprova in continuo e rapido per
        ~0,3 secondi (v3.4): dopo un cambio scheda la pagina
        Muse puo' metterci un attimo a ridisegnare il
        pulsante, e un solo controllo lo mancherebbe."""
        for tentativo in range(max(1, int(tentativi))):
            punto = self.cerca()
            if punto is not None:
                return punto
            if tentativo < tentativi - 1:
                time.sleep(intervallo_secondi)
        return None

    def clicca(self, punto):
        self.pyautogui.click(punto.x, punto.y)


def apri_muse(cfg, pulsante_visibile=None,
              vieta_nuova_scheda=False):
    """Arriva a Muse senza aprire pannelli nuovi se e' gia' aperto.

    1. Finestra con Muse gia' scheda attiva: porta davanti quella
       (con riprove; se non ci riesce NON apre una scheda nuova).
    2. Brave aperto ma Muse non attivo: gira le schede di ogni
       finestra Brave (Ctrl+PagGiu') cercando a ogni scheda il
       titolo Muse OPPURE il pulsante chiamata visibile
       (pulsante_visibile, se data): il titolo reale puo' non
       contenere "muse". Se la ricerca e' inconcludente (finestra
       mai in primo piano, giro non completato) NON apre una
       scheda nuova.
    3. Apre muse.ai solo se Brave e' chiuso o la ricerca completa
       delle schede non ha trovato ne' titolo ne' pulsante.
    Ogni passo finisce in muse_log.txt con finestre trovate
    (processo + titolo esatto), per diagnosticare i fallimenti.
    Ritorna (esito, messaggio) con esito "esistente",
    "scheda_trovata", "non_trovata" oppure "nuova"."""
    applica_browser(cfg, cfg.get("browser"))
    finestre = finestre_con_processo()
    # La finestrella avatar PiP e' Brave e il suo titolo puo'
    # contenere "Muse"/marcatore: non e' la finestra/scheda Muse
    # da riusare o portare davanti (bug segnalato 26/12/2026, avatar
    # calcolato come Brave). Esclusa dal piano di apertura.
    pip_hwnd = {d["hwnd"] for d in dettagli_finestre_brave()
                if d["pip_definita"]}
    if pip_hwnd:
        registra_log("apertura: finestrella avatar PiP esclusa "
                     "dal piano: hwnd=%s." % (sorted(pip_hwnd),))
        finestre = [f for f in finestre if f[0] not in pip_hwnd]
    debug = titoli_debug(finestre)
    registra_log_finestre(finestre)
    # La finestra Muse gia' attiva si riusa sempre; solo il giro
    # delle schede si puo' disattivare da config.
    if True:
        azione, bersaglio = piano_apertura(finestre)
        registra_log("apertura: piano=%s bersaglio=%s"
                     % (azione, bersaglio))
        if azione == "esistente":
            for _tentativo in range(3):
                if porta_avanti(bersaglio):
                    time.sleep(0.6)
                    registra_log("apertura: esistente, finestra Muse "
                                 "portata davanti. Titoli: " + debug)
                    return ("esistente",
                            "Muse era gia' aperto: ho portato davanti "
                            "quella finestra, niente pannello nuovo.")
                time.sleep(0.4)
            registra_log("apertura: finestra Muse esiste ma non sono "
                         "riuscito a portarla in primo piano; NON "
                         "apro una scheda nuova. Titoli: " + debug)
            return ("non_trovata",
                    "Muse e' gia' aperto ma non sono riuscito a "
                    "portarlo in primo piano: non apro una scheda "
                    "nuova. Porta tu il browser davanti e riprova. "
                    "Finestre viste: " + debug)
        if azione == "cerca_schede" and cfg.get(
                "cerca_scheda_muse", True):
            # Due giri: al secondo le finestre sono gia' state
            # portate davanti una volta e i titoli hanno avuto
            # tempo di aggiornarsi.
            esito_ricerca = "inconcludente"
            for _giro in range(2):
                giri_completi = 0
                for hwnd in bersaglio:
                    if not porta_avanti(hwnd):
                        registra_log("apertura: finestra Brave hwnd=%s "
                                     "non portata in primo piano "
                                     "(titolo=%r)."
                                     % (hwnd, titolo_di_hwnd(hwnd)))
                        continue
                    time.sleep(0.4)
                    # Gira le schede solo se quella finestra Brave e'
                    # davvero in primo piano: mai mandare Ctrl+PagGiu'
                    # a un altro programma.
                    if finestra_in_primo_piano() != hwnd:
                        registra_log("apertura: finestra Brave hwnd=%s "
                                     "non in primo piano dopo "
                                     "porta_avanti (davanti c'e' %r): "
                                     "schede non girate."
                                     % (hwnd, titolo_finestra_attiva()))
                        continue
                    trovata, completo = cerca_scheda_muse_dettaglio(
                        leggi_titolo=lambda h=hwnd: titolo_di_hwnd(h),
                        cambia_scheda=premi_ctrl_pagedown,
                        max_schede=cfg.get("max_schede_da_cercare", 20),
                        attesa_secondi=float(cfg.get(
                            "attesa_cambio_scheda_secondi", 0.25)),
                        pulsante_visibile=pulsante_visibile,
                        log=registra_log)
                    registra_log("apertura: giro schede hwnd=%s "
                                 "trovata=%s giro_completo=%s "
                                 "titolo_finale=%r"
                                 % (hwnd, trovata, completo,
                                    titolo_di_hwnd(hwnd)))
                    if trovata:
                        time.sleep(0.6)
                        registra_log("apertura: scheda Muse trovata "
                                     "girando le schede. Titoli: "
                                     + debug)
                        return ("scheda_trovata",
                                "Muse era gia' aperto in una scheda "
                                "browser: ho portato davanti quella, "
                                "niente pannello nuovo.")
                    if completo:
                        giri_completi += 1
                if giri_completi == len(bersaglio):
                    esito_ricerca = "non_trovata_completa"
                    break
            if not deve_aprire_nuova_scheda(esito_ricerca):
                registra_log("apertura: Brave aperto, ricerca scheda "
                             "Muse inconcludente; NON apro una scheda "
                             "nuova. Titoli: " + debug)
                return ("non_trovata",
                        "Il browser e' aperto ma non sono riuscito a "
                        "verificare le schede: non apro una scheda "
                        "nuova. Se Muse e' gia' aperto, metti tu "
                        "davanti la sua scheda e riprova. "
                        "Finestre viste: " + debug)
            registra_log("apertura: Brave aperto, giro completo delle "
                         "schede senza Muse: apro muse.ai. Titoli: "
                         + debug)
    if vieta_nuova_scheda:
        # Chiamata gia' in corso: mai aprire una scheda nuova, anche
        # se Muse non e' stato riconosciuto dal titolo/pulsante.
        registra_log("apertura: nuova scheda vietata (chiamata in "
                     "corso), Muse non riconosciuto. Titoli: " + debug)
        return ("non_trovata",
                "Chiamata gia' in corso: non apro una scheda nuova.")
    return apri_url_muse(cfg, finestre)


def apri_url_muse(cfg, finestre=None):
    """Apre muse.ai con l'URL nel browser scelto (v3.4:
    usata anche per recuperare quando, dopo una chiusura,
    non c'e' piu' nessuna scheda Muse: si riscrive l'URL e
    si aspetta il pulsante, invece di fermarsi).
    Ritorna (esito, messaggio) come apri_muse."""
    applica_browser(cfg, cfg.get("browser"))
    if finestre is None:
        finestre = finestre_con_processo()
    installati = browser_installati(cfg)
    registra_log("apertura: apro muse.ai con URL %s (browser "
                 "scelto=%s, in esecuzione=%s, installati=%s, "
                 "rilevati=%s)."
                 % (cfg.get("url"), browser_selezionato(),
                    browser_in_esecuzione(),
                    [b for b, _p in installati],
                    rileva_browser(finestre)))
    percorso = trova_browser(cfg)
    if percorso:
        subprocess.Popen([percorso, cfg["url"]])
    elif browser_selezionato() != "auto":
        return ("non_trovata",
                "%s non risulta installato: installalo oppure "
                "scegli un altro browser nella finestrella."
                % nome_browser())
    else:
        import webbrowser
        webbrowser.open(cfg["url"])
    # Niente attesa fissa qui: a decidere quando cliccare e'
    # clicca_pulsante(), che controlla in continuo e clicca
    # appena il pulsante compare davvero.
    return "nuova", "Muse non era aperto: l'ho aperto nel browser."


def verifica_muse_presente(cercatore=None):
    """Controllo vero prima di ogni click e dopo ogni
    chiusura (v3.4): finestra/scheda Muse esiste ancora?
    Ritorna (presente, dettaglio_per_log)."""
    finestre = finestre_con_processo()
    pulsante = bool(
        cercatore is not None and cercatore.disponibile
        and finestra_muse_o_browser_attiva()
        and cercatore.cerca() is not None)
    presente = muse_presente(finestre, pulsante)
    dettaglio = ("pulsante_visibile=%s titoli=%s"
                 % (pulsante, titoli_debug(finestre)))
    registra_log("controllo Muse presente=%s (%s)."
                 % (presente, dettaglio))
    return presente, dettaglio


def finestra_muse_o_browser_attiva():
    """Sicurezza: si cerca/clicca solo se in primo piano c'e' Muse o
    Brave (titolo vuoto ammesso: Brave a freddo puo' non averlo
    ancora). Se l'utente sta usando un altro programma, si aspetta senza
    cercare, finche' Muse/Brave torna davanti o scade il timeout."""
    hwnd = finestra_in_primo_piano()
    if hwnd:
        dettaglio = dettaglio_finestra_brave(
            hwnd, titolo_di_hwnd(hwnd), processo_di_hwnd(hwnd))
        if dettaglio["pip_definita"] or (
                e_titolo_avatar_pip(dettaglio["titolo"])
                and _finestra_piccola(dettaglio)):
            # Davanti c'e' la finestrella avatar, non la pagina
            # Brave: cercare/cliccare li' sarebbe cliccare
            # sull'avatar, non sul pulsante della pagina.
            return False
    titolo = titolo_finestra_attiva()
    if not titolo.strip() or e_titolo_muse(titolo):
        return True
    hwnd = finestra_in_primo_piano()
    processo = processo_di_hwnd(hwnd) if hwnd else ""
    return e_finestra_browser(titolo, processo)


def finestra_muse_o_brave_attiva():
    """Nome storico: Muse/browser scelto in primo piano."""
    return finestra_muse_o_browser_attiva()


def clicca_pulsante(cfg, segnala=None, esito_apertura=None,
                    cercatore=None):
    """Aspetta che il pulsante chiamata sia davvero disponibile e lo
    clicca. Ritorna (ok, messaggio).

    Flusso (corregge il bug hover segnalato dall'utente):
    1. Sposta il mouse lontano dal pulsante, cosi' il pulsante torna
       all'aspetto normale (niente hover, niente tooltip sopra).
    2. Cerca le immagini tarate (normale e hover) prima intorno alle
       coordinate tarate, poi a schermo intero, in scala di grigi e
       con tolleranza se opencv e' disponibile. Se le trova, clicca.
    3. Se l'immagine non si trova entro
       attesa_fallback_coordinate_secondi ma Muse e' in primo piano,
       caricato e stabile e le coordinate tarate sono affidabili
       (finestra delle stesse dimensioni della taratura), clicca alle
       coordinate: la pagina era gia' aperta e il pulsante gia' li',
       era solo l'immagine a non combaciare.
    4. A timeout senza immagine e senza finestra pronta stabile:
       nessun click a caso.
    Senza nessuna taratura: nessun click."""
    if cercatore is None:
        cercatore = CercatorePulsante(cfg)
    pyautogui = cercatore.pyautogui
    if pyautogui is None:
        return False, "pyautogui non installato: pagina aperta, click saltato."

    timeout = float(cfg.get("attesa_pulsante_timeout_secondi", 60))
    # v3.4: controllo continuo e rapido, click appena il
    # pulsante diventa visibile (come prima della v3.3).
    # Anche una config vecchia/lenta viene tenuta stretta.
    intervallo = min(0.15, max(0.05, float(
        cfg.get("controllo_pulsante_secondi", 0.1))))
    x, y = cfg.get("click_x"), cfg.get("click_y")
    ha_coordinate = bool(cfg.get("usa_coordinate_se_non_trova")
                         and x is not None and y is not None)
    template = cercatore.template

    if not template and not ha_coordinate:
        return False, ("Pulsante non trovato e nessuna taratura: pagina "
                       "aperta, premi tu il pulsante chiamata. Poi usa "
                       "'Tara pulsante'.")

    # Mouse lontano dal pulsante: niente hover durante la ricerca.
    cercatore.parcheggia_mouse()
    cerca = cercatore.cerca

    def finestra_pronta():
        # Muse in primo piano e caricato: titolo Muse, oppure Muse
        # era gia' aperto ed e' stato portato davanti (esito
        # esistente/scheda_trovata) e davanti c'e' Brave/Muse.
        titolo = titolo_finestra_attiva()
        if e_titolo_muse(titolo):
            return True
        if esito_apertura in ("esistente", "scheda_trovata",
                              "clicca_subito"):
            return finestra_muse_o_browser_attiva()
        return False

    # Coordinate affidabili solo se la finestra ha le dimensioni
    # della taratura (controllato quando Muse e' davanti).
    larghezza_fin, altezza_fin = dimensioni_finestra_attiva()
    coordinate_ok = ha_coordinate and coordinate_affidabili(
        cfg, larghezza_fin, altezza_fin)
    if ha_coordinate and not coordinate_ok:
        registra_log("click: finestra %sx%s diversa dalla taratura "
                     "%sx%s: ripiego coordinate saltato."
                     % (larghezza_fin, altezza_fin,
                        cfg.get("finestra_taratura_larghezza"),
                        cfg.get("finestra_taratura_altezza")))

    if not template:
        # Solo coordinate, nessuna immagine: aspetta Muse in primo
        # piano + attesa minima, poi clicca alle coordinate.
        minima = cfg.get("attesa_minima_coordinate_secondi")
        if minima is None:
            minima = cfg.get("attesa_dopo_apertura_secondi", 4)
        pronta = aspetta_finestra_muse(
            titolo_finestra_attiva, float(minima), timeout,
            intervallo, segnala=segnala)
        if not pronta or not coordinate_ok:
            return False, ("Pulsante non trovato: finestra Muse non "
                           "pronta entro %d secondi, nessun click "
                           "alle coordinate." % int(timeout))
        pyautogui.click(int(x), int(y))
        registra_log("click: coordinate (nessuna immagine tarata).")
        return True, ("Senza immagine tarata: cliccato sulle "
                      "coordinate tarate (%s, %s) a pagina pronta."
                      % (x, y))

    registra_log("click: aspetto pulsante chiamata davvero "
                 "visibile (timeout %.0fs, ripiego coordinate "
                 "dopo %ss con finestra stabile %ss, controllo "
                 "ogni %.2fs, template=%s coordinate_ok=%s "
                 "titolo=%r)."
                 % (timeout,
                    cfg.get("attesa_fallback_coordinate_secondi", 10),
                    cfg.get("stabilita_finestra_secondi", 1.0),
                    intervallo, bool(template), coordinate_ok,
                    titolo_finestra_attiva()))
    _ultimo_log_attesa = {"t": -10.0}
    def segnala_con_log(trascorsi):
        if segnala is not None:
            segnala(trascorsi)
        if trascorsi - _ultimo_log_attesa["t"] >= 10:
            _ultimo_log_attesa["t"] = trascorsi
            registra_log("click: pulsante non ancora visibile "
                         "dopo %.0fs, continuo ad aspettare "
                         "(titolo=%r)."
                         % (trascorsi, titolo_finestra_attiva()))
    tipo, punto = decidi_click_pulsante(
        cerca, finestra_pronta, coordinate_ok, timeout, intervallo,
        fallback_coordinate_secondi=cfg.get(
            "attesa_fallback_coordinate_secondi", 10),
        stabilita_secondi=cfg.get("stabilita_finestra_secondi", 1.0),
        puo_cercare=finestra_muse_o_brave_attiva,
        segnala=segnala_con_log)
    if tipo is None:
        registra_log("click: pulsante non trovato entro %ds, nessun "
                     "click. Titolo attivo: %s"
                     % (int(timeout), titolo_finestra_attiva()))
        return False, ("Pulsante non trovato entro %d secondi: "
                       "nessun click a caso. Controlla che la pagina "
                       "Muse sia caricata e rifai 'Tara pulsante' "
                       "(la nuova taratura cattura il pulsante anche "
                       "senza mouse sopra)." % int(timeout))
    # Ultimo controllo prima del click: Muse/Brave in primo piano.
    if not finestra_muse_o_browser_attiva():
        return False, ("Pulsante trovato ma finestra attiva non e' "
                       "Muse/browser: click saltato per sicurezza.")
    if tipo == "immagine":
        pyautogui.click(punto.x, punto.y)
        registra_log("click: immagine tarata a (%s, %s)."
                     % (punto.x, punto.y))
        return True, "Pulsante comparso e cliccato."
    pyautogui.click(int(x), int(y))
    registra_log("click: coordinate tarate (%s, %s), immagine non "
                 "trovata ma Muse pronto e stabile." % (x, y))
    return True, ("Immagine del pulsante non riconosciuta, ma Muse "
                  "era pronto: cliccato sulle coordinate tarate "
                  "(%s, %s)." % (x, y))


def attiva_avatar_pip_e_nascondi(cfg, segnala=None,
                                 su_brave_nascosto=None,
                                 chiamata_confermata=False):
    """Dopo il click sul pulsante chiamata: attiva Avatar PiP da
    solo e nasconde Brave fuori schermo (NON minimizzato, o
    l'avatar si congela), lasciando solo l'avatar in finestrella.

    Funziona in entrambi i percorsi (browser gia' aperto con Muse e
    Brave chiuso aperto dal programma), perche' parte sempre DOPO
    il click chiamata riuscito, qualunque strada ci abbia portato.
    - Aspetta che l'estensione confermi l'apertura (marcatore
      "Avatar PiP attivo" nel titolo scheda).
    - Prima del primo click aspetta
      ritardo_prima_avatar_pip_secondi (default 5): subito il
      video avatar non e' ancora quello giusto e si vedrebbe un
      fotogramma fermo. L'estensione in piu' aspetta i fotogrammi
      veri prima di aprire la finestrella.
    - Finche' non conferma, clicca il pulsante Avatar PiP
      dell'estensione (posizione fissa in basso a destra) ogni
      riprova_click_avatar_pip_secondi, ma solo con Muse/Brave in
      primo piano e chiamata partita (microfono browser in uso o
      qualche secondo dal click). Il click a livello di sistema
      conta come gesto utente per il picture-in-picture.
    - A conferma arrivata, sposta Brave fuori schermo (mai
      minimizzato ne' chiuso: la chiamata resta attiva e
      l'avatar continua a muoversi) e VERIFICA che sia davvero
      nascosto (vedi nascondi_finestra_fuori_schermo).
    - RIPIEGO senza conferma (bug segnalato 26/12/2026 pomeriggio:
      Avatar PiP funzionava ma Brave restava visibile, perche'
      senza marcatore nel titolo Brave non veniva mai spostato):
      dopo nascondi_brave_senza_conferma_secondi (default 7) dal
      primo click, se la chiamata e' in corso (microfono browser
      attivo), nasconde comunque la finestra cliccata e ferma i
      click (un riclick tardivo richiuderebbe la finestrella).
    - A timeout senza conferma e senza chiamata rilevata NON
      nasconde Brave: resta visibile e l'utente puo' cliccare Avatar
      PiP a mano.
    Ogni passo finisce in muse_log.txt: click (punto, finestra,
    titolo), titoli browser visti, microfono, conferma si'/no,
    spostamento e suo esito verificato.
    Ritorna (ok, messaggio)."""
    if not cfg.get("avatar_pip_automatico", True):
        return False, ""
    try:
        import pyautogui
    except ImportError:
        return False, "Avatar PiP automatico saltato: pyautogui mancante."
    timeout = float(cfg.get("attesa_avatar_pip_secondi", 30))
    riprova = float(cfg.get("riprova_click_avatar_pip_secondi", 3))
    ritardo = float(cfg.get("ritardo_prima_avatar_pip_secondi", 5))
    senza_conferma = float(cfg.get(
        "nascondi_brave_senza_conferma_secondi", 7))
    # Il timeout totale deve coprire ritardo + riprove.
    timeout = max(timeout, ritardo + 15)
    # Difesa PiP vecchia (bug segnalato 26/12/2026): se una
    # finestrella della chiamata prima e' rimasta aperta, il
    # marcatore nel titolo la farebbe sembrare gia' confermata
    # per questa chiamata e lei stessa coprirebbe il pulsante
    # Avatar PiP in basso a destra. Questa chiamata e' appena
    # partita e la PiP nuova non puo' ancora essere aperta
    # (ritardo prima del primo click): chiudi le vecchie ora,
    # poi il flusso normale la riapre pulita.
    try:
        if scegli_finestre_pip_da_chiudere(
                dettagli_finestre_brave()) or avatar_pip_confermato():
            chiudi_finestre_pip(
                "difesa riattivazione: PiP vecchia prima dei click")
    except Exception as e:
        registra_log("avatar pip: difesa PiP vecchia fallita "
                     "(%r): continuo comunque." % (e,))
    registra_log("avatar pip: chiamata confermata=%s, aspetto "
                 "%.0fs prima del primo click (video avatar "
                 "giusto e in movimento); ripiego senza conferma "
                 "dopo %.0fs dal primo click se chiamata in "
                 "corso." % (chiamata_confermata, ritardo,
                             senza_conferma))
    inizio = time.monotonic()
    ultimo_click = None
    primo_click = None
    click_fatti = 0
    hwnd_cliccata = None
    ultimo_log_stato = -10.0

    def nascondi(hwnd, motivo):
        """Nasconde Brave (se l'opzione e' attiva) e ritorna il
        messaggio da mostrare. motivo: 'conferma' o 'senza
        conferma', per log e messaggio onesti.

        La finestra da nascondere e' SEMPRE la principale di
        Brave (grande): la finestrella avatar PiP e' dello
        stesso processo e puo' portare lo stesso titolo col
        marcatore, e nascondere lei invece di Brave e' il bug
        "l'avatar sparisce e il browser non sparisce"
        (26/12/2026). Se nessuna finestra principale si trova,
        non si nasconde niente."""
        # Titolo finestrella "il nome scelto" subito, anche se Brave
        # non va nascosto (conferma gia' arrivata / finestrella
        # gia' visibile: rinominare ora e' sicuro).
        rinomina_finestre_pip()
        if not cfg.get("nascondi_brave_dopo_pip", True):
            return "Avatar in finestrella sul desktop."
        time.sleep(0.8)  # la finestrella deve assestarsi
        candidati = registra_log_finestre_brave(
            "nascondi browser (%s)" % motivo)
        scelto = scegli_finestra_da_nascondere(
            candidati, preferita=hwnd)
        if scelto is None:
            registra_log("avatar pip: nessuna finestra Brave "
                         "principale da nascondere (indicata=%s, "
                         "elenco finestre Brave qui sopra): non "
                         "nascondo niente, la finestrella avatar "
                         "non si tocca." % (hwnd,))
            return ("Avatar in finestrella (browser non nascosto: "
                    "lascialo aperto dietro, non minimizzarlo o "
                    "l'avatar si ferma).")
        if scelto != hwnd:
            registra_log("avatar pip: finestra indicata hwnd=%s "
                         "non e' la principale (finestrella "
                         "PiP?): nascondo la finestra del browser "
                         "principale hwnd=%s titolo=%r."
                         % (hwnd, scelto, titolo_di_hwnd(scelto)))
        hwnd = scelto
        if nascondi_finestra_fuori_schermo(hwnd):
            registra_log("avatar pip: browser nascosto e verificato "
                         "(%s), resta solo l'avatar." % motivo)
            if su_brave_nascosto is not None:
                # L'App registra quando e con quale primo piano
                # Brave e' stato nascosto: serve per accorgersi
                # se l'utente lo richiama dall'icona nella barra
                # (transizione di primo piano) senza farlo
                # rimbalzare subito indietro.
                su_brave_nascosto(hwnd)
            return ("Avatar in finestrella: browser nascosto, "
                    "resta solo l'avatar.")
        registra_log("avatar pip: nascondi browser FALLITA (%s), "
                     "hwnd=%s." % (motivo, hwnd))
        return ("Avatar in finestrella (browser non nascosto: "
                "lascialo aperto dietro, non minimizzarlo o "
                "l'avatar si ferma).")

    while True:
        trascorsi = time.monotonic() - inizio
        if avatar_pip_confermato():
            # Conferma = marcatore ovunque (anche sul titolo
            # della finestrella stessa). Bersaglio da nascondere
            # = finestra cliccata o principale col marcatore,
            # mai la finestrella.
            hwnd_principale = finestra_avatar_pip_attivo()
            registra_log("avatar pip: conferma dall'estensione dopo "
                         "%.1fs, click fatti: %d, hwnd principale "
                         "col marcatore=%s hwnd cliccata=%s."
                         % (trascorsi, click_fatti, hwnd_principale,
                            hwnd_cliccata))
            hwnd_bersaglio = hwnd_cliccata or hwnd_principale
            return True, nascondi(
                hwnd_bersaglio,
                "conferma nel titolo")
        microfono = microfono_brave_in_uso()
        # Ripiego: niente marcatore ma chiamata in corso e click
        # gia' fatto da un po': Brave va nascosto comunque.
        if decidi_nascondi_senza_conferma(
                trascorsi, primo_click, click_fatti,
                microfono or (chiamata_confermata
                              and microfono is None),
                senza_conferma) and finestrella_avatar_presente(
                    dettagli_finestre_brave()):
            hwnd = hwnd_cliccata or finestra_in_primo_piano()
            registra_log("avatar pip: NESSUNA conferma nel titolo "
                         "dopo %.1fs (click fatti: %d, microfono "
                         "Brave attivo: chiamata in corso), "
                         "titoli browser visti: %r. Nascondo Brave "
                         "comunque (hwnd=%s titolo=%r) e fermo i "
                         "click."
                         % (trascorsi, click_fatti,
                            titoli_finestre_brave(), hwnd,
                            titolo_di_hwnd(hwnd)))
            return True, nascondi(hwnd, "senza conferma, "
                                        "chiamata in corso")
        if (decidi_nascondi_senza_conferma(
                trascorsi, primo_click, click_fatti,
                microfono or (chiamata_confermata
                              and microfono is None),
                senza_conferma)
                and not getattr(nascondi, "_senza_avatar_loggato",
                                False)):
            # Niente conferma E nessuna finestrella avatar
            # visibile: l'avatar NON si e' aperto (log l'utente
            # 16:08, estensione v1.5). Nascondere Brave lascerebbe
            # il desktop vuoto: il browser resta visibile, i click
            # continuano fino al timeout.
            nascondi._senza_avatar_loggato = True
            registra_log(
                "avatar pip: nessuna conferma e nessuna "
                "finestrella avatar visibile dopo %.1fs (click "
                "fatti: %d, titoli browser: %r): NON nascondo "
                "Brave, continuo a provare il click."
                % (trascorsi, click_fatti, titoli_finestre_brave()))
        if trascorsi >= timeout:
            registra_log("avatar pip: nessuna conferma entro %ds, "
                         "click fatti: %d, microfono browser in uso: "
                         "%s, titoli browser visti: %r; Brave resta "
                         "visibile."
                         % (int(timeout), click_fatti, microfono,
                            titoli_finestre_brave()))
            return False, ("Avatar PiP non confermato entro %d "
                           "secondi: il browser resta visibile, clicca tu "
                           "'Avatar PiP' in basso a destra (controlla "
                           "che l'estensione sia attiva)."
                           % int(timeout))
        if segnala is not None:
            segnala(trascorsi)
        # Log di stato ogni ~5 secondi: senza, da fuori non si
        # capisce se mancava il marcatore, il microfono o il click.
        if trascorsi - ultimo_log_stato >= 5:
            ultimo_log_stato = trascorsi
            registra_log("avatar pip: attesa %.1fs, click fatti: "
                         "%d, microfono browser in uso: %s, "
                         "conferma nel titolo: no, titoli browser: %r."
                         % (trascorsi, click_fatti, microfono,
                            titoli_finestre_brave()))
        if decidi_click_avatar_pip(
                trascorsi, microfono, ultimo_click, riprova,
                ritardo, chiamata_confermata) \
                and finestra_muse_o_browser_attiva():
            hwnd = finestra_in_primo_piano()
            rect = rettangolo_finestra(hwnd)
            punto = (punto_pulsante_avatar_pip(*rect)
                     if rect else None)
            if punto is not None:
                # Mai cliccare sopra una finestrella PiP che
                # copre il pulsante: chiudila/spostala prima.
                coprenti = pip_copre_punto(
                    dettagli_finestre_brave(), punto)
                if coprenti:
                    registra_log(
                        "avatar pip: finestrella PiP %s copre il "
                        "pulsante a %s: la chiudo/sposto prima "
                        "del click." % (coprenti, punto))
                    chiudi_finestre_pip(
                        "copre il pulsante Avatar PiP",
                        solo_hwnd=coprenti)
                    time.sleep(0.4)
                    porta_avanti(hwnd, evita_minimizza=True)
                pyautogui.click(punto[0], punto[1])
                ultimo_click = trascorsi
                if primo_click is None:
                    primo_click = trascorsi
                click_fatti += 1
                hwnd_cliccata = hwnd
                registra_log("avatar pip: click pulsante estensione "
                             "a (%d, %d), tentativo %d, hwnd=%s "
                             "titolo=%r rect=%s microfono=%s."
                             % (punto[0], punto[1], click_fatti,
                                hwnd, titolo_di_hwnd(hwnd), rect,
                                microfono))
            else:
                registra_log("avatar pip: finestra Brave troppo "
                             "piccola o rettangolo non letto "
                             "(hwnd=%s rect=%s titolo=%r): click "
                             "saltato."
                             % (hwnd, rect, titolo_di_hwnd(hwnd)))
                ultimo_click = trascorsi
        time.sleep(0.5)


class Tooltip:
    """Spiegazione che compare passando il mouse sopra un
    pulsante/campo (v3.1): istruzioni chiare per tutti, in
    italiano e inglese. Il testo si aggiorna col cambio lingua
    tramite aggiorna_testo()."""

    def __init__(self, widget, testo):
        self.widget = widget
        self.testo = testo
        self.finestra = None
        self._timer = None
        widget.bind("<Enter>", self._programma, add="+")
        widget.bind("<Leave>", self._nascondi, add="+")
        widget.bind("<ButtonPress>", self._nascondi, add="+")

    def aggiorna_testo(self, testo):
        self.testo = testo
        if self.finestra is not None:
            self._nascondi()
            self._mostra()

    def _programma(self, _evento=None):
        self._annulla()
        self._timer = self.widget.after(450, self._mostra)

    def _annulla(self):
        if self._timer is not None:
            try:
                self.widget.after_cancel(self._timer)
            except Exception:
                pass
            self._timer = None

    def _mostra(self):
        self._timer = None
        if self.finestra is not None or not self.testo:
            return
        try:
            x = self.widget.winfo_rootx() + 8
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
            finestra = tk.Toplevel(self.widget)
            finestra.wm_overrideredirect(True)
            finestra.attributes("-topmost", True)
            tk.Label(finestra, text=self.testo, justify="left",
                     font=("Segoe UI", 9), fg="#f4f7fc",
                     bg="#1a2333", wraplength=230,
                     highlightbackground="#2f7cf6",
                     highlightthickness=1,
                     padx=9, pady=7).pack()
            finestra.update_idletasks()
            larghezza = finestra.winfo_reqwidth()
            altezza = finestra.winfo_reqheight()
            schermo_x = finestra.winfo_screenwidth()
            schermo_y = finestra.winfo_screenheight()
            x = max(4, min(x, schermo_x - larghezza - 4))
            if y + altezza > schermo_y - 4:
                y = self.widget.winfo_rooty() - altezza - 6
            finestra.wm_geometry("+%d+%d" % (x, max(4, y)))
            self.finestra = finestra
        except Exception:
            self.finestra = None

    def _nascondi(self, _evento=None):
        self._annulla()
        if self.finestra is not None:
            try:
                self.finestra.destroy()
            except Exception:
                pass
            self.finestra = None


# ------------------------------------------------------------------- App ----
class App:
    def __init__(self, root):
        self.root = root
        self.cfg = carica_config()
        (self.nome_assistente,
         self.parola_chiamata) = nome_assistente_da_config(self.cfg)
        # Primo avvio (config vuota/generica): lingua da
        # scegliere e nome da inserire; nessuna parola viene
        # ascoltata finche' il nome non e' salvato.
        self.lingua_scelta = str(
            self.cfg.get("lingua") or "").lower() in ("it", "en")
        self.lingua = normalizza_lingua(self.cfg.get("lingua"))
        self.browser = applica_browser(
            self.cfg, self.cfg.get("browser"))
        registra_log("avvio %s v%s (parola ascoltata: %r, "
                     "browser: %s)"
                     % (NOME_PROGRAMMA, VERSIONE,
                        self.parola_chiamata or "(da scegliere)",
                        self.browser))
        self.pausa_manuale = False
        self.chiamata = StatoChiamata(self.cfg)
        self.ultima_attivazione = 0.0
        self.attivazione_in_corso = False
        self.coda_audio = queue.Queue()
        self.stop = threading.Event()
        # Cambio nome assistente (v2.9): l'interfaccia aggiorna
        # nome/parola e segnala al thread di ascolto di
        # ricostruire il riconoscitore Vosk con la nuova
        # grammatica, senza riavviare il programma.
        self._lock_parola = threading.Lock()
        self._versione_parola = 0
        self._parola_da_applicare = self.parola_chiamata
        self._lingua_da_applicare = self.lingua
        self._download_modello_in_corso = False
        self._modello_mancante_segnalato = None
        # browser nascosto fuori schermo dopo Avatar PiP:
        # {hwnd: istante del nascondimento}. Serve per riportarlo
        # sullo schermo a fine chiamata e per accorgersi se l'utente
        # lo richiama cliccando l'icona nella barra (transizione
        # di primo piano verso browser nascosto).
        self.brave_nascosti_da = {}
        self.ultimo_primo_piano = None
        # Fine chiamata rilevata ma ripristino Brave non ancora
        # confermato: istante monotonic della rilevazione, o
        # None. Brave torna solo se il microfono resta libero
        # ancora qualche secondo (vedi
        # decidi_ripristino_fine_chiamata): uno sfarfallio a
        # meta' chiamata non deve riportare il browser davanti
        # coprendo l'avatar.
        self.ripristino_brave_in_attesa_da = None
        # Scheda Muse della chiamata (v2.5): handle esatto della
        # finestra Brave e, se catturato prima del marcatore
        # Avatar PiP, codice unico della scheda. A fine chiamata
        # confermata si chiude solo lei, dopo PiP e Brave.
        self.scheda_chiamata_hwnd = None
        self.scheda_chiamata_id = None
        self.scheda_chiamata_vista_alle = None
        self.chiusura_scheda_in_attesa = None
        self.icona_tray = None
        self.pannello_visibile = True

        # Interfaccia verticale tipo widget (v2.2, richiesta di
        # l'utente): stretta, da angolo desktop, pulsanti impilati.
        # v2.9: aspetto piu' curato, campo nome assistente e
        # niente "Prova apertura"; comandi e logica confermati
        # restano gli stessi.
        root.title("%s v%s" % (NOME_PROGRAMMA, VERSIONE))
        self.stato_finestra = carica_stato_finestra(
            root.winfo_screenwidth(), root.winfo_screenheight())
        root.geometry("%dx%d+%d+%d" % (
            self.stato_finestra["larghezza"],
            self.stato_finestra["altezza"],
            self.stato_finestra["x"], self.stato_finestra["y"]))
        root.minsize(216, 692)
        sfondo = "#111722"
        scheda = "#1a2333"
        bordo = "#2b3850"
        testo = "#f4f7fc"
        attenuato = "#9aa8bf"
        accento = "#2f7cf6"
        accento_hover = "#4a90ff"
        pulsante_sfondo = "#232f45"
        pulsante_hover = "#2e3d59"
        root.configure(bg=sfondo)
        if self.stato_finestra["sempre_davanti"]:
            root.attributes("-topmost", True)
        # In fondo alla finestrella: firma sotto la versione,
        # sempre visibile (richiesta dell'utente).
        tk.Label(root, text=FIRMA,
                 font=("Segoe UI", 8), fg="#7f8ca3",
                 bg=sfondo).pack(side="bottom", pady=(0, 9))
        self.versione_label = tk.Label(
            root, text="%s v%s" % (NOME_PROGRAMMA, VERSIONE),
            font=("Segoe UI", 8), fg="#7f8ca3", bg=sfondo)
        self.versione_label.pack(side="bottom", pady=(2, 0))
        self.sempre_davanti_var = tk.BooleanVar(
            value=self.stato_finestra["sempre_davanti"])
        self.check_sempre = tk.Checkbutton(
            root, text=testo_ui(self.lingua, "sempre_davanti"),
            variable=self.sempre_davanti_var,
            command=self.toggle_sempre_davanti,
            font=("Segoe UI", 9), fg="#c9d1e0", bg=sfondo,
            activebackground=sfondo, activeforeground="#ffffff",
            selectcolor=pulsante_sfondo, bd=0,
            highlightthickness=0, cursor="hand2")
        self.check_sempre.pack(side="bottom", pady=(0, 2))

        # Intestazione: pallino di stato + nome scelto.
        intestazione = tk.Frame(root, bg=sfondo)
        intestazione.pack(fill="x", padx=14, pady=(13, 8))
        tk.Label(intestazione, text="\u25cf",
                 font=("Segoe UI", 11), fg="#34d399",
                 bg=sfondo).pack(side="left", padx=(0, 7))
        self.titolo_label = tk.Label(
            intestazione, text=NOME_PROGRAMMA,
            font=("Segoe UI", 13, "bold"), fg=testo, bg=sfondo,
            anchor="w")
        self.titolo_label.pack(side="left", fill="x", expand=True)
        # Scelta lingua semplice: IT / EN (v3.0).
        lingua_frame = tk.Frame(intestazione, bg=sfondo)
        lingua_frame.pack(side="right")
        self.btn_lingua = {}
        for codice in ("it", "en"):
            btn = tk.Button(
                lingua_frame, text=codice.upper(), width=3,
                command=lambda c=codice: self.cambia_lingua(c),
                font=("Segoe UI", 8, "bold"), fg=testo,
                bg=pulsante_sfondo, activebackground=pulsante_hover,
                activeforeground="#ffffff", relief="flat", bd=0,
                highlightbackground=bordo, highlightthickness=1,
                pady=2, cursor="hand2")
            btn.pack(side="left", padx=(4, 0))
            self.btn_lingua[codice] = btn

        # Scheda stato.
        scheda_stato = tk.Frame(
            root, bg=scheda, highlightbackground=bordo,
            highlightthickness=1)
        scheda_stato.pack(fill="x", padx=12, pady=(0, 10))
        self.stato = tk.Label(
            scheda_stato, text=testo_ui(self.lingua, "avvio"),
            font=("Segoe UI", 11, "bold"), fg=testo, bg=scheda,
            wraplength=190, justify="center")
        self.stato.pack(pady=(9, 3), padx=10)
        self.dettaglio = tk.Label(
            scheda_stato, text="", font=("Segoe UI", 9),
            fg=attenuato, bg=scheda, wraplength=190,
            justify="center")
        self.dettaglio.pack(padx=10, pady=(0, 9))

        # Nome assistente (v2.9): il programma ascolta solo
        # questa parola. Per l'utente resta nessun nome di default.
        scheda_nome = tk.Frame(
            root, bg=scheda, highlightbackground=bordo,
            highlightthickness=1)
        scheda_nome.pack(fill="x", padx=12, pady=(0, 10))
        self.label_nome = tk.Label(
            scheda_nome,
            text=testo_ui(self.lingua, "nome_assistente"),
                 font=("Segoe UI", 8, "bold"), fg=attenuato,
                 bg=scheda)
        self.label_nome.pack(anchor="w", padx=10, pady=(8, 4))
        self.nome_var = tk.StringVar(value=self.nome_assistente)
        self.nome_entry = tk.Entry(
            scheda_nome, textvariable=self.nome_var,
            font=("Segoe UI", 11), fg=testo, bg="#0e141f",
            insertbackground=testo, relief="flat", bd=0,
            highlightbackground=bordo, highlightcolor=accento,
            highlightthickness=1, justify="center")
        self.nome_entry.pack(fill="x", padx=10, ipady=5)
        self.nome_entry.bind(
            "<Return>", lambda _e: self.salva_nome_assistente())
        self.label_pronuncia = tk.Label(
            scheda_nome,
            text=testo_ui(self.lingua, "pronuncia"),
                 font=("Segoe UI", 8), fg=attenuato,
                 bg=scheda)
        self.label_pronuncia.pack(pady=(4, 0))

        def pulsante(testo_pulsante, comando, primario=False,
                     pericolo=False, genitore=None, padx=12,
                     pady=3, immagine=None, in_riga=False):
            bg = accento if primario else pulsante_sfondo
            hover = accento_hover if primario else pulsante_hover
            fg = "#ffb4b4" if pericolo else "#ffffff"
            btn = tk.Button(
                genitore or root, text=testo_pulsante,
                image=immagine,
                compound="left" if immagine else "none",
                command=comando, font=("Segoe UI", 10, "bold"
                                       if primario else "normal"),
                fg=fg, bg=bg, activebackground=hover,
                activeforeground="#ffffff", relief="flat", bd=0,
                highlightbackground=bordo,
                highlightthickness=1, pady=7, cursor="hand2")
            btn.bind("<Enter>", lambda _e, b=btn, h=hover:
                     b.config(bg=h))
            btn.bind("<Leave>", lambda _e, b=btn, normale=bg:
                     b.config(bg=normale))
            if in_riga:
                btn.pack(side="left", fill="x", expand=True,
                         padx=padx, pady=pady)
            else:
                btn.pack(fill="x", padx=padx, pady=pady)
            return btn

        self.btn_salva_nome = pulsante(
            testo_ui(self.lingua, "salva_nome"),
            self.salva_nome_assistente,
            primario=True, genitore=scheda_nome, padx=10,
            pady=(7, 10))

        # Browser Chromium (v3.2): scelta semplice, salvata
        # in config. Automatico = quello gia' aperto con
        # Muse, altrimenti primo installato.
        scheda_browser = tk.Frame(
            root, bg=scheda, highlightbackground=bordo,
            highlightthickness=1)
        scheda_browser.pack(fill="x", padx=12, pady=(0, 10))
        self.label_browser = tk.Label(
            scheda_browser,
            text=testo_ui(self.lingua, "browser"),
            font=("Segoe UI", 8, "bold"), fg=attenuato,
            bg=scheda)
        self.label_browser.pack(anchor="w", padx=10, pady=(8, 4))
        self.browser_var = tk.StringVar()
        self.browser_menu = tk.OptionMenu(
            scheda_browser, self.browser_var,
            testo_ui(self.lingua, "browser_auto"),
            *[BROWSERS[b]["nome"] for b in BROWSER_ORDINE],
            command=self.cambia_browser)
        self.browser_menu.config(
            font=("Segoe UI", 10), fg=testo, bg="#0e141f",
            activebackground=pulsante_hover,
            activeforeground="#ffffff", relief="flat", bd=0,
            highlightbackground=bordo, highlightthickness=1,
            cursor="hand2")
        self.browser_menu["menu"].config(
            font=("Segoe UI", 10), fg=testo, bg=pulsante_sfondo,
            activebackground=accento, activeforeground="#ffffff")
        self.browser_menu.pack(fill="x", padx=10, pady=(0, 9))

        # Browser nascosto fuori schermo dopo Avatar PiP non si
        # riapre cliccando l'icona nella barra (bug segnalato
        # 26/12/2026): questo pulsante lo riporta sempre sullo
        # schermo, nella posizione salvata.
        self.btn_mostra = pulsante(
            testo_ui(self.lingua, "mostra_brave") % nome_browser(),
            self.mostra_brave_click, primario=True)
        self.btn_pausa = pulsante(
            testo_ui(self.lingua, "pausa"), self.toggle_pausa)
        self.btn_tara = pulsante(
            testo_ui(self.lingua, "tara"), self.tara)
        # Reset + Nascondi in tray (v3.4), stessa riga.
        riga_reset = tk.Frame(root, bg=sfondo)
        riga_reset.pack(fill="x", padx=9, pady=0)
        self.btn_reset = pulsante(
            testo_ui(self.lingua, "reset"), self.reset,
            genitore=riga_reset, padx=3, in_riga=True)
        self.btn_tray = pulsante(
            testo_ui(self.lingua, "nascondi_tray"),
            self.nascondi_in_tray,
            genitore=riga_reset, padx=3, in_riga=True)
        self.btn_chiudi = pulsante(
            testo_ui(self.lingua, "chiudi"), self.chiudi,
            pericolo=True)
        # Pulsante GitHub con simbolo (v3.0): apre la pagina
        # del progetto: repository in config "github_url"
        # finche' l'utente non manda quello esatto.
        self.icona_github = self._crea_icona_github()
        self.btn_github = pulsante(
            "  GitHub", self.apri_github,
            immagine=self.icona_github)
        # Ricorda posizione/dimensione a ogni spostamento (con
        # piccola attesa, per non scrivere il file a ogni pixel).
        self._salvataggio_finestra = None
        root.bind("<Configure>", self._finestra_mossa)
        root.protocol("WM_DELETE_WINDOW", self.nascondi_in_tray)
        # Tooltip bilingui su ogni pulsante e campo (v3.1).
        self._tooltip = {}
        self._registra_tooltip(self.check_sempre, "tip_sempre")
        for _codice, _btn in self.btn_lingua.items():
            self._registra_tooltip(_btn, "tip_lingua")
        self._registra_tooltip(self.stato, "tip_stato")
        self._registra_tooltip(self.dettaglio, "tip_stato")
        self._registra_tooltip(self.nome_entry, "tip_nome")
        self._registra_tooltip(self.label_nome, "tip_nome")
        self._registra_tooltip(self.btn_salva_nome, "tip_salva_nome")
        self._registra_tooltip(self.browser_menu, "tip_browser")
        self._registra_tooltip(self.label_browser, "tip_browser")
        self._registra_tooltip(self.btn_mostra, "tip_mostra")
        self._registra_tooltip(self.btn_tara, "tip_tara")
        self._registra_tooltip(self.btn_reset, "tip_reset")
        self._registra_tooltip(self.btn_tray, "tip_tray")
        self._registra_tooltip(self.btn_chiudi, "tip_chiudi")
        self._registra_tooltip(self.btn_github, "tip_github")
        self._tooltip_pausa = Tooltip(
            self.btn_pausa, self._testo_tooltip_pausa())
        self.aggiorna_lingua_ui()
        if not self.lingua_scelta:
            self.mostra(self.t("setup_lingua_titolo"),
                        self.t("setup_lingua_dettaglio"))
        elif not self.parola_chiamata:
            self.mostra(self.t("setup_nome_titolo"),
                        self.t("setup_nome_dettaglio"))
            self.nome_entry.focus_set()

        # System tray Windows (v3.4): icona in basso a destra,
        # pannello nascosto di default a setup completo.
        self._avvia_tray()
        threading.Thread(target=self.loop_ascolto, daemon=True).start()
        # Il controllo chiamata gira sempre: oltre alla pausa
        # automatica serve per riportare il browser sullo schermo a
        # fine chiamata e quando l'utente lo richiama dalla barra,
        # anche con la pausa automatica disattivata.
        threading.Thread(target=self.loop_controllo_chiamata,
                         daemon=True).start()

    @property
    def pausa_auto(self):
        return bool(self.cfg.get("pausa_automatica_chiamata", True))

    @property
    def in_ascolto(self):
        """Ascolto effettivo: niente pausa manuale e, se la pausa
        automatica e' attiva, nessuna chiamata in corso."""
        if self.pausa_manuale:
            return False
        return not self.pausa_auto or self.chiamata.stato == "ascolto"

    def t(self, chiave):
        return testo_ui(self.lingua, chiave)

    def _testo_tooltip_pausa(self):
        return self.t("tip_riprendi" if self.pausa_manuale
                      else "tip_pausa")

    def _registra_tooltip(self, widget, chiave):
        self._tooltip[widget] = (chiave, Tooltip(widget, self.t(chiave)))

    def _crea_icona_github(self):
        """Simbolo GitHub (sagoma) come immagine per il pulsante."""
        righe = [
            "....##........##....",
            "...####......####...",
            "..################..",
            ".##################.",
            ".##################.",
            "####################",
            "####..########..####",
            "####..########..####",
            "####################",
            "####################",
            ".##################.",
            ".##################.",
            "..################..",
            "...####.####.####...",
            "...###..####..###...",
            "...##...####...##...",
            "........####........",
            ".......######.......",
        ]
        icona = tk.PhotoImage(master=self.root, width=20,
                              height=len(righe))
        for y, riga in enumerate(righe):
            for x, cella in enumerate(riga):
                if cella == "#":
                    icona.put("#ffffff", (x, y))
                else:
                    icona.transparency_set(x, y, True)
        return icona

    def aggiorna_lingua_ui(self):
        """Applica la lingua scelta a tutta la finestrella."""
        self.check_sempre.config(text=self.t("sempre_davanti"))
        self.label_nome.config(text=self.t("nome_assistente"))
        self.label_pronuncia.config(text=self.t("pronuncia"))
        self.btn_salva_nome.config(text=self.t("salva_nome"))
        self.label_browser.config(text=self.t("browser"))
        self._aggiorna_menu_browser()
        self.btn_mostra.config(
            text=self.t("mostra_brave") % nome_browser())
        self.btn_pausa.config(
            text=self.t("riprendi" if self.pausa_manuale
                        else "pausa"))
        self.btn_tara.config(text=self.t("tara"))
        if hasattr(self, "btn_reset"):
            self.btn_reset.config(text=self.t("reset"))
            self.btn_tray.config(text=self.t("nascondi_tray"))
            self._aggiorna_menu_tray()
        self.btn_chiudi.config(text=self.t("chiudi"))
        for codice, btn in self.btn_lingua.items():
            btn.config(bg="#2f7cf6" if codice == self.lingua
                       else "#232f45")
        for chiave, tooltip in getattr(self, "_tooltip", {}).values():
            testo_tip = self.t(chiave)
            if chiave == "tip_mostra":
                testo_tip = testo_tip % nome_browser()
            tooltip.aggiorna_testo(testo_tip)
        if hasattr(self, "_tooltip_pausa"):
            self._tooltip_pausa.aggiorna_testo(
                self._testo_tooltip_pausa())

    def _etichette_browser(self):
        return ([self.t("browser_auto")]
                + [BROWSERS[b]["nome"] for b in BROWSER_ORDINE])

    def _aggiorna_menu_browser(self):
        """Menu browser nella lingua corrente, scelta intatta."""
        etichette = self._etichette_browser()
        ids = ("auto",) + BROWSER_ORDINE
        menu = self.browser_menu["menu"]
        menu.delete(0, "end")
        for etichetta in etichette:
            menu.add_command(
                label=etichetta,
                command=lambda e=etichetta: self.cambia_browser(e))
        self.browser_var.set(etichette[ids.index(self.browser)])

    def cambia_browser(self, etichetta):
        """Salva il browser scelto senza toccare taratura."""
        etichette = self._etichette_browser()
        ids = ("auto",) + BROWSER_ORDINE
        if etichetta not in etichette:
            return
        self.browser = applica_browser(
            self.cfg, ids[etichette.index(etichetta)])
        try:
            salva_config(self.cfg)
        except Exception:
            pass
        self._aggiorna_menu_browser()
        self.btn_mostra.config(
            text=self.t("mostra_brave") % nome_browser())
        chiave_tip = self._tooltip.get(self.btn_mostra)
        if chiave_tip:
            chiave_tip[1].aggiorna_testo(
                self.t("tip_mostra") % nome_browser())
        registra_log("browser scelto: %s (estensione Avatar "
                     "PiP da installare nello stesso browser: "
                     "%s)." % (self.browser,
                               BROWSERS[self.browser]["estensioni"]
                               if self.browser != "auto"
                               else "pagina estensioni del browser"))
        self._aggiorna_menu_tray()
        self.mostra_stato()

    def chiedi_scarica_modello(self, lingua):
        """v3.3: se manca il modello della lingua scelta, chiede
        e scarica SOLO quello (l'installer scarica solo la
        lingua selezionata). Ritorna True se manca/in corso."""
        if percorso_modello(lingua) is not None:
            return False
        if self._download_modello_in_corso:
            return True
        try:
            from tkinter import messagebox
            accetta = messagebox.askyesno(
                self.t("modello_scarica_titolo"),
                self.t("modello_scarica_dettaglio"),
                parent=self.root)
        except Exception:
            accetta = False
        if not accetta:
            registra_log("modello %s mancante: download rifiutato, "
                         "ascolto resta sulla lingua precedente."
                         % lingua)
            self.mostra(self.t("modello_mancante"),
                        self.t("modello_mancante_dettaglio"))
            return True
        self._download_modello_in_corso = True
        self.mostra(self.t("modello_scaricando"),
                    self.t("audio_locale"))
        def lavoro():
            try:
                cartella = scarica_modello(
                    lingua, segnala=lambda m: registra_log(
                        "download modello %s: %s" % (lingua, m)))
                registra_log("modello %s scaricato in %s."
                             % (lingua, cartella))
                with self._lock_parola:
                    self._lingua_da_applicare = lingua
                    self._versione_parola += 1
                self.mostra_stato(self.t("modello_scaricato"))
            except Exception as e:
                registra_log("download modello %s fallito: %r"
                             % (lingua, e))
                self.mostra(self.t("modello_download_fallito"),
                            str(e))
            finally:
                self._download_modello_in_corso = False
        threading.Thread(target=lavoro, daemon=True).start()
        return True

    def cambia_lingua(self, lingua):
        lingua = normalizza_lingua(lingua)
        if lingua == self.lingua and self.lingua_scelta:
            return
        self.lingua = lingua
        self.lingua_scelta = True
        self.cfg["lingua"] = lingua
        try:
            salva_config(self.cfg)
        except Exception:
            pass
        with self._lock_parola:
            self._lingua_da_applicare = lingua
            self._versione_parola += 1
        self.aggiorna_lingua_ui()
        registra_log("lingua interfaccia cambiata: %s "
                     "(modello vocale e distrattori aggiornati "
                     "dal thread di ascolto)." % lingua)
        if self.chiedi_scarica_modello(lingua):
            return
        if not self.parola_chiamata:
            self.mostra(self.t("setup_nome_titolo"),
                        self.t("setup_nome_dettaglio"))
            self.nome_entry.focus_set()
        else:
            self.mostra_stato(self.t("audio_locale"))

    def apri_github(self):
        url = url_github_valido(self.cfg.get("github_url")) or GITHUB_URL
        webbrowser.open(url)

    # -- interfaccia (sempre dal thread principale tramite after) --
    def mostra(self, stato, dettaglio=""):
        stato = traduci_dettaglio(stato, self.lingua)
        dettaglio = traduci_dettaglio(dettaglio, self.lingua)
        self.root.after(0, lambda: (self.stato.config(text=stato),
                                    self.dettaglio.config(text=dettaglio)))

    def mostra_stato(self, dettaglio=""):
        if not self.lingua_scelta:
            self.mostra(self.t("setup_lingua_titolo"),
                        dettaglio or self.t("setup_lingua_dettaglio"))
        elif not self.parola_chiamata:
            self.mostra(self.t("setup_nome_titolo"),
                        dettaglio or self.t("setup_nome_dettaglio"))
        elif self.pausa_manuale:
            self.mostra(self.t("pausa_manuale"), dettaglio)
        elif self.pausa_auto and self.chiamata.stato == "chiamata":
            self.mostra(self.t("chiamata_in_corso"),
                        dettaglio or self.t("chiamata_dettaglio"))
        elif self.pausa_auto and self.chiamata.stato == "attesa":
            self.mostra(self.t("avvio_chiamata"), dettaglio)
        else:
            self.mostra(self.t("in_ascolto") % self.nome_assistente,
                        dettaglio)

    def salva_nome_assistente(self):
        """Salva il nome scelto: da ora il programma ascolta
        solo quella parola. Config e taratura restano intatte
        (si aggiornano solo nome_assistente e parola)."""
        if not self.lingua_scelta:
            self.mostra(self.t("scegli_lingua_prima"),
                        self.t("setup_lingua_dettaglio"))
            return
        normalizzato = normalizza_nome_assistente(
            self.nome_var.get())
        if normalizzato is None:
            self.mostra(self.t("nome_non_valido"),
                        self.t("nome_non_valido_dettaglio"))
            self.nome_entry.focus_set()
            self.nome_entry.selection_range(0, "end")
            return
        nome, parola = normalizzato
        if (nome, parola) == (self.nome_assistente,
                              self.parola_chiamata):
            self.nome_var.set(nome)
            self.mostra_stato(self.t("gia_ascolto") % nome)
            return
        vecchio_nome = self.cfg.get("nome_assistente")
        vecchia_parola = self.cfg.get("parola")
        applica_nome_assistente(self.cfg, nome)
        try:
            salva_config(self.cfg)
        except Exception as e:
            self.cfg["nome_assistente"] = vecchio_nome
            self.cfg["parola"] = vecchia_parola
            self.mostra(self.t("nome_non_salvato"), str(e))
            return
        self.nome_assistente = nome
        self.parola_chiamata = parola
        with self._lock_parola:
            self._parola_da_applicare = parola
            self._lingua_da_applicare = self.lingua
            self._versione_parola += 1
        self.nome_var.set(nome)
        # Titolo e nome in fondo restano "Muse Wake Word":
        # il nome scelto e' solo la parola di attivazione.
        registra_log("nome assistente cambiato: nome=%r "
                     "parola ascoltata=%r (grammatica Vosk "
                     "ricostruita dal thread di ascolto)."
                     % (nome, parola))
        if self.cfg.get("click_x") is None:
            self.mostra(self.t("setup_tara_titolo"),
                        self.t("setup_tara_dettaglio"))
        else:
            self.mostra_stato(self.t("ora_ascolto") % nome)

    def toggle_pausa(self):
        # Pausa manuale: la ripresa automatica a fine chiamata NON la
        # annulla; resta finche' l'utente non preme "Riprendi ascolto".
        self.pausa_manuale = not self.pausa_manuale
        self.btn_pausa.config(
            text=self.t("riprendi" if self.pausa_manuale
                        else "pausa"))
        if hasattr(self, "_tooltip_pausa"):
            self._tooltip_pausa.aggiorna_testo(
                self._testo_tooltip_pausa())
        self._aggiorna_menu_tray()
        self.mostra_stato()

    # -- system tray Windows (v3.4) --
    def _immagine_tray(self):
        """Icona tray disegnata al volo con Pillow: quadrato
        scuro, pallino verde e M bianca."""
        from PIL import Image, ImageDraw
        img = Image.new("RGBA", (64, 64), (17, 23, 34, 255))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([2, 2, 61, 61], radius=14,
                            fill=(26, 35, 51, 255),
                            outline=(47, 124, 246, 255), width=3)
        d.ellipse([8, 8, 22, 22], fill=(52, 211, 153, 255))
        d.text((24, 18), "M", fill=(255, 255, 255, 255))
        return img

    def _menu_tray(self):
        import pystray
        voci = voci_menu_tray(
            self.lingua, self.pausa_manuale,
            self.pannello_visibile, nome_browser())
        return pystray.Menu(
            pystray.MenuItem(
                voci["pannello"],
                lambda icon, item: self.root.after(
                    0, self.alterna_pannello),
                default=True),
            pystray.MenuItem(
                voci["pausa"],
                lambda icon, item: self.root.after(
                    0, self.toggle_pausa)),
            pystray.MenuItem(
                voci["reset"],
                lambda icon, item: self.root.after(
                    0, self.reset)),
            pystray.MenuItem(
                voci["mostra"],
                lambda icon, item: self.root.after(
                    0, self.mostra_brave_click)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                voci["chiudi"],
                lambda icon, item: self.root.after(
                    0, self.chiudi)))

    def _aggiorna_menu_tray(self):
        if getattr(self, "icona_tray", None) is not None:
            try:
                self.icona_tray.menu = self._menu_tray()
                self.icona_tray.update_menu()
            except Exception:
                pass

    def _avvia_tray(self):
        """Avvia icona tray su Windows; se pystray/Pillow
        mancano, il pannello resta visibile come prima."""
        if sys.platform != "win32":
            return False
        try:
            import pystray
            self.icona_tray = pystray.Icon(
                "muse-wake-word", self._immagine_tray(),
                "%s v%s" % (NOME_PROGRAMMA, VERSIONE),
                menu=self._menu_tray())
            threading.Thread(target=self.icona_tray.run,
                             daemon=True).start()
        except Exception as e:
            self.icona_tray = None
            registra_log("tray: icona non avviata (%r): "
                         "pannello visibile come prima; "
                         "esegui INSTALLA.bat per pystray."
                         % (e,))
            return False
        registra_log("tray: icona system tray attiva; click "
                     "apre/chiude il pannello, tasto destro "
                     "menu completo.")
        if deve_partire_nascosto(self.cfg, True):
            self.root.withdraw()
            self.pannello_visibile = False
            self._aggiorna_menu_tray()
            registra_log("tray: pannello nascosto di default "
                         "(setup completo); click icona Muse "
                         "in basso a destra per riaprirlo.")
        return True

    def mostra_pannello(self):
        self.pannello_visibile = True
        self.root.deiconify()
        self.root.lift()
        if self.sempre_davanti_var.get():
            self.root.attributes("-topmost", True)
        self.root.focus_force()
        self._aggiorna_menu_tray()

    def nascondi_in_tray(self):
        """Nasconde il pannello nella tray (anche con la X):
        il programma resta in ascolto. Senza tray (libreria
        mancante/non Windows) la X chiude come prima."""
        if getattr(self, "icona_tray", None) is None:
            self.chiudi()
            return
        self._salva_finestra()
        self.root.withdraw()
        self.pannello_visibile = False
        self._aggiorna_menu_tray()
        registra_log("tray: pannello nascosto, ascolto attivo; "
                     "click icona Muse per riaprirlo.")

    def alterna_pannello(self):
        if self.pannello_visibile:
            self.nascondi_in_tray()
        else:
            self.mostra_pannello()

    def _ferma_tray(self):
        if getattr(self, "icona_tray", None) is not None:
            try:
                self.icona_tray.stop()
            except Exception:
                pass
            self.icona_tray = None

    # -- browser nascosto fuori schermo: sempre recuperabile --
    def registra_brave_nascosto(self, hwnd):
        """Chiamata da attiva_avatar_pip_e_nascondi appena Brave
        e' stato spostato fuori schermo: ricorda quando e qual
        era il primo piano, per distinguere il richiamo dell'utente
        (transizione di primo piano verso Brave) dal primo piano
        rimasto su Brave dopo lo spostamento."""
        self.brave_nascosti_da[hwnd] = time.monotonic()
        self.ultimo_primo_piano = finestra_in_primo_piano()
        # Nuovo nascondimento: un eventuale ripristino in attesa
        # di conferma non vale piu'.
        self.ripristino_brave_in_attesa_da = None
        registra_log("brave nascosto registrato: hwnd=%s "
                     "primo_piano=%s titolo_primo_piano=%r; per "
                     "riaprirlo: pulsante 'Mostra browser' o fine "
                     "chiamata (il click sull'icona nella barra "
                     "non lo riporta piu' di default e mai "
                     "durante la chiamata)."
                     % (hwnd, self.ultimo_primo_piano,
                        titolo_di_hwnd(self.ultimo_primo_piano)))

    def riporta_brave_nascosto(self, motivo):
        """Riporta sullo schermo le finestre Brave nascoste fuori
        schermo (posizione salvata) e le porta in primo piano.
        Ritorna True se almeno una e' tornata visibile."""
        dettagli_brave = registra_log_finestre_brave(
            "riporta browser (%s)" % motivo)
        nascoste = scegli_finestre_brave_nascoste(dettagli_brave)
        # Anche gli handle esatti registrati al nascondimento ma
        # non piu' riconosciuti come fuori schermo (es.
        # minimizzati dal click in barra): solo se ancora vivi
        # e senza segnali PiP certi. La finestrella avatar non
        # viene mai riportata come fosse Brave (bug segnalato
        # 26/12/2026: "Mostra Brave mi mostra l'avatar").
        per_hwnd = {d["hwnd"]: d for d in dettagli_brave}
        for hwnd in list(self.brave_nascosti_da):
            if hwnd in nascoste:
                continue
            d = per_hwnd.get(hwnd)
            if d is not None and not d["pip_definita"]:
                nascoste.append(hwnd)
            else:
                registra_log(
                    "riporta browser: handle registrato hwnd=%s "
                    "scartato (dettaglio=%s): non e' la finestra "
                    "principale Brave viva." % (hwnd, d))
                self.brave_nascosti_da.pop(hwnd, None)
        if not nascoste:
            return False
        adesso = time.monotonic()
        dettagli = [
            (hwnd, round(adesso - self.brave_nascosti_da[hwnd], 1)
             if hwnd in self.brave_nascosti_da else None)
            for hwnd in nascoste]
        ripristinate = 0
        for hwnd in nascoste:
            if riporta_sullo_schermo(hwnd):
                ripristinate += 1
            self.brave_nascosti_da.pop(hwnd, None)
        self.ripristino_brave_in_attesa_da = None
        if ripristinate:
            # Porta davanti la principale piu' grande tra quelle
            # riportate, mai la finestrella avatar. Senza
            # minimizzare: con l'avatar PiP aperto il trucco
            # minimizza/ripristina puo' minimizzare anche la
            # finestrella avatar.
            da_portare = scegli_brave_da_mostrare(
                dettagli_finestre_brave())
            if da_portare:
                porta_avanti(da_portare[-1], evita_minimizza=True)
        registra_log("brave riportato sullo schermo (%s): "
                     "finestre_e_secondi_nascoste=%s "
                     "ripristinate=%d primo_piano=%s."
                     % (motivo, dettagli, ripristinate,
                        finestra_in_primo_piano()))
        return ripristinate > 0

    # -- scheda Muse della chiamata: chiusura a fine chiamata --
    def _ricorda_scheda_chiamata(self, hwnd, id_scheda=None):
        if not hwnd:
            return
        if self.scheda_chiamata_hwnd != hwnd:
            self.scheda_chiamata_hwnd = hwnd
            self.scheda_chiamata_id = id_scheda
        elif id_scheda:
            self.scheda_chiamata_id = id_scheda
        self.scheda_chiamata_vista_alle = time.monotonic()

    def aggiorna_scheda_chiamata(self, microfono_in_uso):
        """Durante la chiamata ricorda QUALE finestra/scheda e'
        quella della chiamata, per chiuderla a fine chiamata
        (v2.5) senza toccare schede che l'utente usa a mano:
        finestra Brave nascosta da noi, marcatore Avatar PiP,
        oppure (solo in attesa, prima del marcatore) scheda
        Muse in primo piano col codice unico dell'estensione."""
        if not (microfono_in_uso
                or self.chiamata.stato in ("attesa", "chiamata")):
            return
        try:
            if self.brave_nascosti_da:
                hwnd = None
                if self.scheda_chiamata_hwnd in \
                        self.brave_nascosti_da:
                    hwnd = self.scheda_chiamata_hwnd
                elif len(self.brave_nascosti_da) == 1:
                    hwnd = next(iter(self.brave_nascosti_da))
                if hwnd:
                    self._ricorda_scheda_chiamata(
                        hwnd, id_scheda_muse(titolo_di_hwnd(hwnd)))
                    return
            candidato = scegli_scheda_chiamata(
                dettagli_finestre_brave(),
                hwnd_nascosti=self.brave_nascosti_da.keys(),
                hwnd_preferito=self.scheda_chiamata_hwnd)
            if candidato:
                self._ricorda_scheda_chiamata(
                    candidato["hwnd"], candidato["id_scheda"])
                return
            attivo = finestra_in_primo_piano()
            if attivo and attivo == self.scheda_chiamata_hwnd \
                    and self.scheda_chiamata_id \
                    and id_scheda_muse(titolo_di_hwnd(attivo)) \
                    == self.scheda_chiamata_id:
                # Stessa scheda ancora davanti: vista adesso.
                self.scheda_chiamata_vista_alle = time.monotonic()
            elif self.chiamata.stato == "attesa" and attivo:
                # Prima che l'estensione metta il marcatore
                # Avatar PiP (che nasconde il codice nel titolo):
                # cattura codice unico + handle esatti.
                codice = id_scheda_muse(titolo_di_hwnd(attivo))
                if codice:
                    self._ricorda_scheda_chiamata(attivo, codice)
        except Exception as e:
            registra_log("scheda chiamata: aggiornamento fallito "
                         "(%r), continuo." % (e,))

    def candidato_chiusura_scheda(self):
        """Scheda Muse da chiudere a fine chiamata, o None.
        Prima il candidato certo adesso (finestra nascosta o
        marcatore Avatar PiP); altrimenti quello ricordato
        durante la chiamata, solo se visto da poco e con la
        scheda giusta ancora attiva (l'estensione puo' aver
        gia' chiuso la PiP e ripristinato il titolo col codice
        prima della conferma del programma). Se l'utente e'
        passato a un'altra scheda, titolo/codice non
        combaciano e non si chiude niente."""
        candidato = scegli_scheda_chiamata(
            dettagli_finestre_brave(),
            hwnd_nascosti=self.brave_nascosti_da.keys(),
            hwnd_preferito=self.scheda_chiamata_hwnd)
        if candidato:
            if self.scheda_chiamata_hwnd == candidato["hwnd"] \
                    and self.scheda_chiamata_id:
                candidato["id_scheda"] = self.scheda_chiamata_id
            candidato["era_nascosta"] = bool(
                candidato["nascosta"]
                or candidato["hwnd"] in self.brave_nascosti_da)
            return candidato
        hwnd = self.scheda_chiamata_hwnd
        vista = self.scheda_chiamata_vista_alle
        if not hwnd or vista is None \
                or time.monotonic() - vista > 20:
            return None
        dettaglio = next(
            (d for d in dettagli_finestre_brave()
             if d["hwnd"] == hwnd), None)
        if not dettaglio or dettaglio["pip_definita"] \
                or classifica_finestra_brave(dettaglio) \
                != "principale":
            return None
        if not scheda_muse_chiudibile(
                dettaglio["titolo"], self.scheda_chiamata_id):
            return None
        return {"hwnd": hwnd,
                "id_scheda": self.scheda_chiamata_id,
                "titolo": dettaglio["titolo"],
                "nascosta": bool(dettaglio["nascosta"]),
                "era_nascosta": bool(
                    dettaglio["nascosta"]
                    or hwnd in self.brave_nascosti_da),
                "marcatore": e_titolo_avatar_pip(
                    dettaglio["titolo"])}

    def esegui_fine_chiamata(self, evento, attesa=0.0):
        """Sequenza a fine chiamata confermata (v2.4 + v2.5):
        1) chiudi la finestrella PiP avatar; 2) riporta browser
        sullo schermo; 3) chiudi solo la scheda Muse della
        chiamata. Ritorna (brave_riportato, scheda_chiusa)."""
        candidato = self.chiusura_scheda_in_attesa
        if candidato is None and deve_chiudere_scheda_muse(
                self.cfg, evento):
            candidato = self.candidato_chiusura_scheda()
        motivo = ("fine chiamata confermata (microfono libero "
                  "da %.1fs)" % attesa
                  if evento == "chiamata_finita"
                  else "fine chiamata (%s)" % evento)
        if deve_chiudere_pip(self.cfg, evento):
            chiudi_finestre_pip(motivo)
        riportato = False
        if deve_riportare_brave(self.cfg, evento):
            riportato = self.riporta_brave_nascosto(motivo)
        scheda_chiusa = False
        if candidato and deve_chiudere_scheda_muse(
                self.cfg, evento):
            hwnd = candidato["hwnd"]
            dettaglio = next(
                (d for d in dettagli_finestre_brave()
                 if d["hwnd"] == hwnd), None)
            if dettaglio and (dettaglio["nascosta"]
                              or dettaglio["minimizzata"]):
                # Brave doveva tornare sullo schermo prima:
                # se resta nascosto (opzione spenta o ripristino
                # fallito) non si manda Ctrl+W alla cieca.
                registra_log(
                    "chiudi scheda Muse (%s): saltata, Brave "
                    "ancora nascosto/minimizzato (hwnd=%s)."
                    % (motivo, hwnd))
            elif dettaglio:
                if finestra_in_primo_piano() != hwnd and (
                        candidato.get("era_nascosta") or riportato):
                    # Brave e' appena stato riportato sullo
                    # schermo da noi: porta davanti proprio la
                    # finestra della chiamata. Se invece Brave
                    # era gia' visibile e l'utente sta usando altro,
                    # non gli si strappa il primo piano: la
                    # verifica finale saltera' la chiusura.
                    porta_avanti(hwnd, evita_minimizza=True)
                    time.sleep(0.4)
                scheda_chiusa = chiudi_scheda_muse_chiamata(
                    hwnd, candidato.get("id_scheda"), motivo,
                    consenti_microfono_sconosciuto=(
                        evento == "fallback_scaduto"))
            else:
                registra_log(
                    "chiudi scheda Muse (%s): finestra della "
                    "chiamata hwnd=%s non trovata (Brave gia' "
                    "chiuso?): niente da chiudere."
                    % (motivo, hwnd))
        self.chiusura_scheda_in_attesa = None
        self.scheda_chiamata_hwnd = None
        self.scheda_chiamata_id = None
        self.scheda_chiamata_vista_alle = None
        # Controllo dopo la chiusura (v3.4): Muse esiste
        # ancora? Se la scheda chiusa era l'unica, alla
        # prossima attivazione va riaperto muse.ai con l'URL
        # (lo fa il recupero in attivazione, non ora: la
        # chiamata e' appena finita).
        try:
            presente, dettaglio = verifica_muse_presente()
            registra_log(
                "fine chiamata: controllo dopo chiusura "
                "scheda_chiusa=%s Muse_presente=%s (%s); se "
                "manca, alla prossima attivazione riapro "
                "muse.ai con l'URL."
                % (scheda_chiusa, presente, dettaglio))
        except Exception as e:
            registra_log("fine chiamata: controllo dopo "
                         "chiusura fallito (%r)." % (e,))
        return riportato, scheda_chiusa

    def mostra_brave_click(self):
        """Pulsante "Mostra browser": la via sempre disponibile per
        riaprire browser nascosto fuori schermo, senza scorciatoie
        da tastiera. In un thread perche' il ripristino fa
        verifiche con attese e non deve bloccare la finestrella."""
        def lavoro():
            ok, msg = mostra_brave()
            if ok:
                self.brave_nascosti_da.clear()
                self.ripristino_brave_in_attesa_da = None
            registra_log("mostra Brave (pulsante): ok=%s %s"
                         % (ok, msg))
            self.mostra_stato(msg)
        threading.Thread(target=lavoro, daemon=True).start()

    def loop_controllo_chiamata(self):
        """Ogni pochi secondi: guarda se Brave usa il microfono
        (pausa automatica e fine chiamata), riporta browser sullo
        schermo a fine chiamata e si accorge se l'utente richiama
        browser nascosto cliccando la sua icona nella barra delle
        applicazioni (transizione di primo piano). Gira anche se
        la chiamata parte a mano e anche con la pausa automatica
        disattivata (in quel caso aggiorna solo il rilevamento
        per il ripristino, senza mettere in pausa l'ascolto)."""
        intervallo = max(0.5, float(
            self.cfg.get("controllo_chiamata_secondi", 2)))
        primo_giro = True
        while not self.stop.is_set():
            in_uso = microfono_brave_in_uso()
            if primo_giro:
                primo_giro = False
                # Recupero da sessione precedente: Brave rimasto
                # fuori schermo e nessuna chiamata in corso ->
                # riportalo subito, cosi' non resta "perso".
                if in_uso is False and finestre_brave_nascoste():
                    if self.riporta_brave_nascosto(
                            "avvio programma, Brave rimasto "
                            "fuori schermo"):
                        self.mostra_stato(
                            "Browser era rimasto fuori schermo: "
                            "riportato sullo schermo.")
            # Titolo finestrella avatar sempre "il nome scelto" durante
            # la chiamata (v2.6: restava "Muse AI"): se Brave
            # lo riscrive, qui torna "il nome scelto" entro un giro.
            if self.brave_nascosti_da or (
                    in_uso and self.chiamata.stato == "chiamata") \
                    or avatar_pip_confermato():
                rinomina_finestre_pip()
            # Ricorda la scheda della chiamata finche' e' in
            # corso: a fine chiamata va chiusa solo lei (v2.5).
            self.aggiorna_scheda_chiamata(in_uso)
            _, evento = self.chiamata.aggiorna(in_uso, time.time())
            # Fine chiamata: Brave torna, ma solo dopo una
            # seconda conferma di microfono libero (bug segnalato
            # 26/12/2026: uno sfarfallio a meta' chiamata
            # riportava Brave davanti e l'avatar spariva).
            # fallback_scaduto e' una pausa a tempo lunga
            # (default 10 minuti): li' il ripristino e' subito.
            # Fine chiamata: chiudi anche le finestrelle PiP
            # (bug segnalato 26/12/2026: restavano aperte e alla
            # chiamata dopo coprivano il pulsante Avatar PiP),
            # anche se Brave non era nascosto. Stessa seconda
            # conferma del ripristino Brave: uno sfarfallio a
            # meta' chiamata non deve chiudere l'avatar.
            pip_da_chiudere = deve_chiudere_pip(self.cfg, evento) \
                and bool(scegli_finestre_pip_da_chiudere(
                    dettagli_finestre_brave())
                    or avatar_pip_confermato())
            # Scheda Muse della chiamata da chiudere dopo PiP
            # e Brave (v2.5): identificata adesso, prima che
            # PiP/titolo cambino.
            candidato_scheda = None
            if deve_chiudere_scheda_muse(self.cfg, evento):
                candidato_scheda = self.candidato_chiusura_scheda()
                if candidato_scheda:
                    registra_log(
                        "fine chiamata: scheda Muse da chiudere "
                        "dopo PiP e Brave: hwnd=%s codice=%s "
                        "titolo=%r era_nascosta=%s."
                        % (candidato_scheda["hwnd"],
                           candidato_scheda.get("id_scheda"),
                           candidato_scheda.get("titolo"),
                           candidato_scheda.get("era_nascosta")))
            if (deve_riportare_brave(self.cfg, evento)
                    and self.brave_nascosti_da) or pip_da_chiudere \
                    or candidato_scheda:
                if evento == "fallback_scaduto":
                    self.chiusura_scheda_in_attesa = candidato_scheda
                    riportato, scheda_chiusa = \
                        self.esegui_fine_chiamata(evento)
                    if riportato or scheda_chiusa:
                        self.mostra_stato(
                            "Chiamata finita: Browser riportato "
                            "sullo schermo%s, ascolto ripreso."
                            % (", scheda Muse chiusa"
                               if scheda_chiusa else ""))
                        evento = None  # messaggio gia' mostrato
                elif self.ripristino_brave_in_attesa_da is None:
                    self.ripristino_brave_in_attesa_da = \
                        time.monotonic()
                    self.chiusura_scheda_in_attesa = candidato_scheda
                    registra_log(
                        "fine chiamata rilevata: aspetto la "
                        "conferma (microfono libero ancora %.0fs) "
                        "prima di chiudere PiP, riportare il browser "
                        "e chiudere la scheda Muse; nascosto da "
                        "%.1fs."
                        % (float(self.cfg.get(
                            "conferma_fine_chiamata_brave_secondi",
                            6)),
                           time.monotonic() - max(
                               self.brave_nascosti_da.values())
                           if self.brave_nascosti_da else 0.0))
            if self.ripristino_brave_in_attesa_da is not None:
                decisione = decidi_ripristino_fine_chiamata(
                    self.ripristino_brave_in_attesa_da,
                    time.monotonic(), in_uso,
                    float(self.cfg.get(
                        "conferma_fine_chiamata_brave_secondi", 6)))
                if decisione == "annulla":
                    registra_log(
                        "ripristino Brave a fine chiamata "
                        "ANNULLATO: microfono browser tornato in "
                        "uso dopo %.1fs (sfarfallio a meta' "
                        "chiamata): il browser resta nascosto, avatar "
                        "davanti."
                        % (time.monotonic()
                           - self.ripristino_brave_in_attesa_da))
                    self.ripristino_brave_in_attesa_da = None
                    self.chiusura_scheda_in_attesa = None
                elif decisione == "ripristina":
                    attesa = (time.monotonic()
                              - self.ripristino_brave_in_attesa_da)
                    self.ripristino_brave_in_attesa_da = None
                    # Sequenza v2.4+v2.5: prima chiudi la
                    # finestrella PiP, poi riporta browser, infine
                    # chiudi solo la scheda Muse della chiamata.
                    riportato, scheda_chiusa = \
                        self.esegui_fine_chiamata(
                            "chiamata_finita", attesa)
                    if riportato or scheda_chiusa:
                        self.mostra_stato(
                            "Chiamata finita: Browser riportato "
                            "sullo schermo%s, ascolto ripreso."
                            % (", scheda Muse chiusa"
                               if scheda_chiusa else ""))
                elif not self.brave_nascosti_da and not \
                        self.chiusura_scheda_in_attesa and not \
                        scegli_finestre_pip_da_chiudere(
                            dettagli_finestre_brave()):
                    self.ripristino_brave_in_attesa_da = None
            if self.pausa_auto:
                if evento == "chiamata_rilevata":
                    self.mostra_stato()
                elif evento == "chiamata_finita":
                    self.mostra_stato(
                        "Chiamata finita: ascolto ripreso.")
                elif evento == "chiamata_non_rilevata":
                    self.mostra_stato(
                        "Non ho rilevato la chiamata: ascolto "
                        "ripreso.")
                elif evento == "fallback_scaduto":
                    self.mostra_stato(
                        "Pausa a tempo finita: ascolto ripreso.")
                elif evento == "pausa_massima":
                    self.mostra_stato(
                        "Pausa massima raggiunta: ascolto ripreso.")
            # Richiamo dalla barra delle applicazioni: SPENTO di
            # default dal 26/12/2026 (bug dell'utente: "l'avatar
            # sparisce e il browser non sparisce"). Il cambio di
            # primo piano verso browser nascosto succede anche da
            # solo dopo il nascondimento (finestrella PiP che
            # prende il primo piano, poi Brave che lo riprende
            # assestandosi, campionato ogni 2 secondi): era
            # indistinguibile dal click dell'utente sull'icona e
            # Brave tornava visibile durante la chiamata. Anche
            # se riattivato in config, durante la chiamata non
            # scatta mai; in chiamata per riaprire Brave c'e' il
            # pulsante "Mostra browser".
            if self.brave_nascosti_da:
                attivo = finestra_in_primo_piano()
                precedente = self.ultimo_primo_piano
                self.ultimo_primo_piano = attivo
                chiamata_in_corso = (
                    in_uso is True
                    or self.chiamata.stato in ("attesa",
                                               "chiamata"))
                candidato = decidi_ripristino_brave_cliccato(
                    attivo, precedente, self.brave_nascosti_da,
                    time.monotonic())
                if candidato is not None and chiamata_in_corso:
                    registra_log(
                        "ripristino Brave da click BLOCCATO: "
                        "primo piano passato a browser nascosto "
                        "hwnd=%s da %s dopo %.1fs dal "
                        "nascondimento, ma chiamata in corso "
                        "(microfono=%s stato=%s): Brave resta "
                        "nascosto, avatar davanti."
                        % (candidato, precedente,
                           time.monotonic()
                           - self.brave_nascosti_da[candidato],
                           in_uso, self.chiamata.stato))
                elif candidato is not None and self.cfg.get(
                        "ripristina_brave_se_cliccato", False):
                    registra_log(
                        "brave richiamato dalla barra: primo piano "
                        "passato a hwnd=%s nascosto fuori schermo "
                        "da %.1fs, nessuna chiamata in corso, lo "
                        "riporto sullo schermo."
                        % (candidato,
                           time.monotonic()
                           - self.brave_nascosti_da[candidato]))
                    if self.riporta_brave_nascosto(
                            "richiamato dalla barra delle "
                            "applicazioni"):
                        self.mostra_stato(
                            "browser riportato sullo schermo.")
                elif candidato is not None:
                    registra_log(
                        "primo piano passato a browser nascosto "
                        "hwnd=%s dopo %.1fs, ma il ripristino da "
                        "click e' spento (default): Brave resta "
                        "nascosto. Per riaprirlo: pulsante "
                        "'Mostra Brave' o fine chiamata."
                        % (candidato,
                           time.monotonic()
                           - self.brave_nascosti_da[candidato]))
            # Rinomina titolo PiP ogni secondo in chiamata
            # (v2.7): se Brave riscrive "Muse AI", il nome
            # assistente torna entro un secondo, senza
            # aspettare il giro completo di controllo.
            attesa = 0.0
            while attesa < intervallo and not self.stop.is_set():
                self.stop.wait(min(1.0, intervallo - attesa))
                attesa += 1.0
                if attesa < intervallo and (
                        self.brave_nascosti_da
                        or self.chiamata.stato == "chiamata"
                        or avatar_pip_confermato()):
                    rinomina_finestre_pip()

    # -- finestrella widget: posizione e sempre-davanti --
    def _salva_finestra(self):
        self._salvataggio_finestra = None
        try:
            self.stato_finestra.update(
                x=self.root.winfo_x(), y=self.root.winfo_y(),
                larghezza=self.root.winfo_width(),
                altezza=self.root.winfo_height(),
                sempre_davanti=bool(self.sempre_davanti_var.get()))
            salva_stato_finestra(self.stato_finestra)
        except Exception:
            pass

    def _finestra_mossa(self, evento=None):
        try:
            larghezza_testo = max(
                150, self.root.winfo_width() - 48)
            self.stato.config(wraplength=larghezza_testo)
            self.dettaglio.config(wraplength=larghezza_testo)
        except Exception:
            pass
        if self._salvataggio_finestra is not None:
            self.root.after_cancel(self._salvataggio_finestra)
        self._salvataggio_finestra = self.root.after(
            600, self._salva_finestra)

    def toggle_sempre_davanti(self):
        self.root.attributes("-topmost",
                             bool(self.sempre_davanti_var.get()))
        self._salva_finestra()

    def reset(self):
        """Tasto Reset (v3.4): riporta il programma all'inizio
        come chiuderlo e riaprirlo. Riavvia davvero il
        processo (cosi' anche un'attivazione impallata in un
        thread muore), stato pulito e ascolto riattivo, senza
        perdere nome/lingua/browser/taratura (stanno in
        config.json, che non viene toccata). Se il riavvio
        non parte, ripiega su reset dello stato in memoria."""
        registra_log("reset: richiesto dall'utente, riavvio "
                     "pulito (nome/lingua/browser/taratura "
                     "conservati in config).")
        self.mostra(self.t("reset_in_corso"),
                    self.t("reset_dettaglio"))
        self._salva_finestra()
        self._ferma_tray()
        try:
            comando = comando_riavvio(
                sys.executable,
                os.path.abspath(__file__), sys.argv[1:])
            subprocess.Popen(comando, cwd=str(BASE),
                             close_fds=True)
        except Exception as e:
            registra_log("reset: riavvio processo fallito "
                         "(%r): reset stato in memoria." % (e,))
            self.pausa_manuale = False
            self.chiamata.reset()
            self.ultima_attivazione = 0.0
            self.attivazione_in_corso = False
            self.brave_nascosti_da.clear()
            self.ripristino_brave_in_attesa_da = None
            self.chiusura_scheda_in_attesa = None
            self.scheda_chiamata_hwnd = None
            self.scheda_chiamata_id = None
            self.scheda_chiamata_vista_alle = None
            while not self.coda_audio.empty():
                try:
                    self.coda_audio.get_nowait()
                except Exception:
                    break
            with self._lock_parola:
                self._parola_da_applicare = self.parola_chiamata
                self._lingua_da_applicare = self.lingua
                self._versione_parola += 1
            self.btn_pausa.config(text=self.t("pausa"))
            if hasattr(self, "_tooltip_pausa"):
                self._tooltip_pausa.aggiorna_testo(
                    self._testo_tooltip_pausa())
            self.pannello_visibile = True
            self._avvia_tray()
            self.mostra_pannello()
            self.mostra_stato(self.t("reset_dettaglio"))
            return
        self.stop.set()
        try:
            self.root.destroy()
        finally:
            os._exit(0)

    def chiudi(self):
        self._salva_finestra()
        self._ferma_tray()
        self.stop.set()
        self.root.destroy()

    def tara(self):
        """Conta 5 secondi: l'utente mette il mouse sul pulsante chiamata.
        Salva coordinate + DUE ritagli: con mouse sopra (hover) e,
        dopo aver spostato il mouse lontano da solo, senza mouse
        sopra (aspetto normale). La vecchia taratura catturava solo
        l'hover: poi il pulsante veniva riconosciuto solo rimettendo
        il mouse sopra (bug segnalato)."""
        def lavoro():
            for n in range(5, 0, -1):
                self.mostra(self.t("tara_conto") % n)
                time.sleep(1)
            try:
                import pyautogui
                x, y = pyautogui.position()
                # Ritaglio 80x44 intorno al punto, per la ricerca.
                left = max(0, x - 40)
                top = max(0, y - 22)
                regione = (left, top, 80, 44)
                # 1. Con il mouse sopra (hover).
                pyautogui.screenshot(str(TEMPLATE_HOVER_PATH),
                                     region=regione)
                # 2. Mouse lontano da solo: pulsante normale.
                larghezza, altezza = pyautogui.size()
                lontano = punto_lontano(int(x), int(y),
                                        larghezza, altezza)
                pyautogui.moveTo(lontano[0], lontano[1], duration=0.1)
                time.sleep(0.6)  # hover/tooltip devono sparire
                pyautogui.screenshot(str(TEMPLATE_PATH),
                                     region=regione)
                self.cfg["click_x"], self.cfg["click_y"] = int(x), int(y)
                # Dimensioni finestra ora: se all'attivazione sono
                # molto diverse, le coordinate non sono affidabili.
                larghezza_fin, altezza_fin = dimensioni_finestra_attiva()
                self.cfg["finestra_taratura_larghezza"] = larghezza_fin
                self.cfg["finestra_taratura_altezza"] = altezza_fin
                salva_config(self.cfg)
                registra_log("taratura: pulsante (%d, %d), finestra "
                             "%sx%s, catturate versione normale e "
                             "hover." % (x, y, larghezza_fin,
                                         altezza_fin))
                self.mostra(self.t("tara_fatto") % (x, y),
                            self.t("tara_fatto_dettaglio")
                            % self.nome_assistente)
            except Exception as e:
                self.mostra(self.t("tara_fallita"), str(e))
        threading.Thread(target=lavoro, daemon=True).start()

    def _dopo_click_chiamata(self, msg, click_ok, esito_apertura,
                             cercatore=None):
        """Sequenza rigorosa dopo il click chiamata (v3.3):
        conferma che la chiamata sia partita davvero (microfono
        del browser) -> attesa secondi giusti -> Avatar PiP.
        Se il pulsante chiamata e' ancora visibile, il click e'
        mancato (pulsante non ancora disponibile / scheda
        lenta): si aspetta di nuovo il pulsante e si riclicca,
        MAI Avatar PiP senza chiamata partita (prova reale:
        passava subito ad Avatar PiP e l'estensione diceva
        avatar non disponibile). Vale per tutti i percorsi."""
        if not deve_attivare_avatar_pip(self.cfg, click_ok,
                                        esito_apertura):
            registra_log("sequenza: Avatar PiP saltato "
                         "(click_ok=%s esito=%s)."
                         % (click_ok, esito_apertura))
            return msg
        if cercatore is None:
            cercatore = CercatorePulsante(self.cfg)
        tentativi = max(1, int(self.cfg.get(
            "tentativi_click_chiamata", 3)))
        confermata = False
        for tentativo in range(1, tentativi + 1):
            ultimo_secondo = {"n": -1}
            def segnala_conferma(trascorsi):
                secondo = int(trascorsi)
                if secondo != ultimo_secondo["n"]:
                    ultimo_secondo["n"] = secondo
                    self.mostra(
                        "Chiamata avviata: aspetto la conferma...",
                        "Controllo che la chiamata sia partita "
                        "davvero da %d secondi (tentativo %d/%d)."
                        % (secondo, tentativo, tentativi))
            def pulsante_ancora_visibile():
                return (cercatore.disponibile
                        and finestra_muse_o_browser_attiva()
                        and cercatore.cerca() is not None)
            esito_conferma, _secondi = aspetta_conferma_chiamata(
                microfono_brave_in_uso,
                pulsante_visibile_fn=pulsante_ancora_visibile,
                timeout_secondi=float(self.cfg.get(
                    "conferma_chiamata_timeout_secondi", 45)),
                attesa_pulsante_secondi=float(self.cfg.get(
                    "attesa_pulsante_dopo_click_secondi", 10)),
                segnala=segnala_conferma, log=registra_log)
            registra_log("sequenza: tentativo %d/%d conferma=%s"
                         % (tentativo, tentativi, esito_conferma))
            if esito_conferma in ("microfono",
                                  "microfono_non_disponibile"):
                confermata = True
                break
            if esito_conferma == "pulsante_ancora_visibile" \
                    and tentativo < tentativi:
                self.mostra(
                    "Pulsante ancora visibile: riclicco...",
                    "Il click non ha avviato la chiamata: "
                    "aspetto il pulsante e riprovo.")
                ultimo = {"n": -1}
                def segnala_attesa(trascorsi):
                    secondo = int(trascorsi)
                    if secondo != ultimo["n"]:
                        ultimo["n"] = secondo
                        self.mostra(
                            "Aspetto che il pulsante chiamata "
                            "compaia...",
                            "Da %d secondi: clicco appena e' "
                            "davvero disponibile." % secondo)
                ok, msg_click = clicca_pulsante(
                    self.cfg, segnala=segnala_attesa,
                    esito_apertura=esito_apertura,
                    cercatore=cercatore)
                registra_log("sequenza: riclick tentativo %d "
                             "ok=%s %s" % (tentativo + 1, ok,
                                           msg_click))
                if not ok:
                    return (msg + " " + msg_click +
                            " Avatar PiP non cliccato: chiamata "
                            "non partita.").strip()
                self.chiamata.riavvia_attesa(time.time())
                msg = msg_click
                continue
            break
        if not confermata:
            registra_log("sequenza: chiamata NON confermata, "
                         "Avatar PiP NON cliccato.")
            return (msg + " Chiamata non confermata dal "
                    "microfono: Avatar PiP non cliccato. "
                    "Controlla la pagina Muse e muse_log.txt."
                    ).strip()
        ultimo_secondo = {"n": -1}
        def segnala(trascorsi):
            secondo = int(trascorsi)
            if secondo != ultimo_secondo["n"]:
                ultimo_secondo["n"] = secondo
                self.mostra("Chiamata aperta: metto l'avatar in "
                            "finestrella...",
                            "Aspetto la conferma Avatar PiP da %d "
                            "secondi, poi nascondo il browser."
                            % secondo)
        _ok, msg_pip = attiva_avatar_pip_e_nascondi(
            self.cfg, segnala=segnala,
            su_brave_nascosto=self.registra_brave_nascosto,
            chiamata_confermata=True)
        if self.brave_nascosti_da:
            msg_pip += (" Per riaprire il browser: pulsante 'Mostra "
                        "browser' qui sotto, oppure chiudi la "
                        "chiamata e torna da solo.")
        return (msg + " " + msg_pip).strip()

    def attiva(self, motivo):
        # L'attesa del pulsante puo' durare a lungo (Brave a freddo):
        # mai due attivazioni insieme.
        if self.attivazione_in_corso:
            return
        adesso = time.time()
        if not cooldown_scaduto(self.ultima_attivazione, adesso,
                                float(self.cfg["cooldown_secondi"])):
            return
        self.attivazione_in_corso = True
        try:
            self._attiva(motivo, adesso)
        finally:
            self.attivazione_in_corso = False

    def _attiva(self, motivo, adesso):
        self.ultima_attivazione = adesso
        pausa_auto = self.cfg.get("pausa_automatica_chiamata", True)
        # Chiamata gia' in corso: porta davanti Muse ma NON cliccare
        # di nuovo il pulsante. L'ascolto resta in pausa finche' la
        # chiamata non finisce (controllo microfono browser).
        gia_in_chiamata = not deve_cliccare_chiamata(
            self.chiamata.stato,
            microfono_brave_in_uso() if pausa_auto else None)
        if not gia_in_chiamata and pausa_auto:
            # Pausa subito: da ora decide il controllo chiamata quando
            # riprendere (fine chiamata rilevata o fallback a tempo).
            self.chiamata.attivato(adesso)
        self.mostra("Attivato (%s): apro Muse..." % motivo)
        if not gia_in_chiamata:
            # Difesa PiP vecchia (bug segnalato 26/12/2026): nessuna
            # chiamata in corso, quindi una finestrella PiP
            # ancora aperta e' della chiamata prima: chiudila
            # ora, prima di qualsiasi click, cosi' non copre
            # pulsante chiamata/Avatar PiP e non lascia il
            # marcatore nel titolo a confondere la conferma.
            try:
                if scegli_finestre_pip_da_chiudere(
                        dettagli_finestre_brave()) \
                        or avatar_pip_confermato():
                    chiudi_finestre_pip(
                        "difesa riattivazione: PiP vecchia, "
                        "nessuna chiamata in corso")
            except Exception as e:
                registra_log("attivazione: difesa PiP vecchia "
                             "fallita (%r): continuo." % (e,))
        try:
            registra_log("attivazione: motivo=%s gia_in_chiamata=%s "
                         "titolo_attivo=%r"
                         % (motivo, gia_in_chiamata,
                            titolo_finestra_attiva()))
            cercatore = CercatorePulsante(self.cfg)
            # 1. Pulsante gia' visibile sullo schermo: Muse e' gia'
            # davanti, qualunque titolo abbia la scheda. Clicca
            # subito, senza aprire o girare niente. (Sicurezza:
            # solo con Muse/Brave in primo piano.)
            if not gia_in_chiamata and cercatore.disponibile \
                    and finestra_muse_o_browser_attiva():
                punto = cercatore.cerca()
                registra_log("attivazione: pulsante gia' visibile: %s"
                             % (punto,))
                if punto is not None:
                    # Schede Muse doppie: chiudile prima della
                    # chiamata, tenendo questa attiva, e verifica
                    # la chiusura. POI ricontrolla il pulsante:
                    # chiudere/girare schede puo' spostare la
                    # pagina o far sparire il pulsante per un
                    # attimo, e cliccare il punto vecchio era il
                    # bug "con un'altra scheda da chiudere non
                    # riesce a cliccarlo" (v3.3).
                    registra_log("sequenza: pulsante gia' visibile "
                                 "a (%s, %s), chiudo le doppie e "
                                 "poi riverifico il pulsante."
                                 % (punto.x, punto.y))
                    chiudi_schede_muse_doppie(
                        self.cfg, finestra_in_primo_piano())
                    ultimo = {"n": -1}
                    def segnala_attesa_subito(trascorsi):
                        secondo = int(trascorsi)
                        if secondo != ultimo["n"]:
                            ultimo["n"] = secondo
                            self.mostra(
                                "Aspetto che il pulsante chiamata "
                                "compaia...",
                                "Da %d secondi: clicco appena e' "
                                "davvero disponibile." % secondo)
                    ok, msg = clicca_pulsante(
                        self.cfg, segnala=segnala_attesa_subito,
                        esito_apertura="clicca_subito",
                        cercatore=cercatore)
                    if ok:
                        self.chiamata.riavvia_attesa(time.time())
                        msg = ("Muse era gia' davanti: " + msg)
                        msg = self._dopo_click_chiamata(
                            msg, True, "clicca_subito",
                            cercatore=cercatore)
                        if pausa_auto:
                            self.mostra_stato(msg)
                        else:
                            self.mostra(
                                "In ascolto: di' \u00ab%s\u00bb"
                                % self.nome_assistente, msg)
                        return
                    # v3.4 recupero: pulsante visto ma click
                    # fallito (scheda chiusa nel frattempo?
                    # finestra sparita?): non fermarsi, passa
                    # al percorso con controlli e riapertura.
                    presente, dettaglio = verifica_muse_presente(
                        cercatore)
                    registra_log(
                        "recupero: click immediato fallito "
                        "(%s), Muse presente=%s (%s): ricontrollo "
                        "e se manca riapro muse.ai con l'URL."
                        % (msg, presente, dettaglio))
            # 2. Porta davanti il browser e gira le schede
            # cercando titolo Muse OPPURE pulsante visibile;
            # 3. apri_muse apre muse.ai solo se il browser e'
            # chiuso o il giro completo non ha trovato niente.
            # v3.4 RECUPERO a ogni passaggio: dopo chiusura
            # doppie/scheda verifica che Muse esista ancora;
            # se non c'e' piu' scheda Muse riapre muse.ai con
            # l'URL e aspetta il pulsante; prima del click
            # verifica finestra/scheda; se il click fallisce
            # perche' Muse e' sparito, recupera e riprova
            # invece di fermarsi (bug: chiudeva una schermata
            # ma non riscriveva la pagina nuova).
            def pulsante_visibile():
                if not cercatore.disponibile:
                    return False
                if not finestra_muse_o_browser_attiva():
                    return False
                return cercatore.cerca_con_attesa() is not None

            msg_apertura = ""
            msg = ""
            ok = False
            for recupero in range(3):
                esito, msg_apertura = apri_muse(
                    self.cfg, pulsante_visibile=pulsante_visibile,
                    vieta_nuova_scheda=gia_in_chiamata)
                if gia_in_chiamata:
                    self.mostra_stato(
                        msg_apertura + " Chiamata gia' in corso: "
                        "niente nuovo click.")
                    return
                registra_log(
                    "recupero: giro %d/3 esito_apertura=%s %s"
                    % (recupero + 1, esito, msg_apertura))
                if esito in ("esistente", "scheda_trovata",
                             "nuova"):
                    # Marcatore estensione: controllo rapido,
                    # niente attese fisse lunghe (v3.4).
                    for _ in range(15):
                        if id_scheda_muse(
                                titolo_finestra_attiva()):
                            break
                        time.sleep(0.1)
                    hwnd_keeper = finestra_in_primo_piano()
                    registra_log(
                        "sequenza: chiudo schede Muse doppie "
                        "prima del pulsante (esito=%s keeper=%s)."
                        % (esito, hwnd_keeper))
                    chiudi_schede_muse_doppie(
                        self.cfg, hwnd_keeper)
                    # Controllo DOPO la chiusura doppie: la
                    # scheda da tenere esiste ancora?
                    if hwnd_keeper and not finestra_esiste(
                            hwnd_keeper):
                        registra_log(
                            "recupero: dopo chiusura doppie la "
                            "finestra keeper hwnd=%s non esiste "
                            "piu': ricontrollo Muse." % hwnd_keeper)
                    presente, dettaglio = verifica_muse_presente(
                        cercatore)
                    if not presente:
                        registra_log(
                            "recupero: dopo chiusura doppie Muse "
                            "NON c'e' piu' (%s): riapro muse.ai "
                            "con l'URL." % dettaglio)
                        esito, msg_apertura = apri_url_muse(
                            self.cfg)
                        if esito == "non_trovata":
                            msg = msg_apertura
                            break
                    else:
                        registra_log(
                            "sequenza: doppie chiuse/verificate, "
                            "Muse presente: controllo il pulsante "
                            "in continuo e clicco appena visibile.")
                else:
                    # Ricerca inconcludente: ricontrolla davvero.
                    presente, dettaglio = verifica_muse_presente(
                        cercatore)
                    decisione = decidi_recupero(
                        esito, presente)
                    registra_log(
                        "recupero: apertura inconcludente, Muse "
                        "presente=%s decisione=%s (%s)."
                        % (presente, decisione, dettaglio))
                    if not presente and recupero >= 1:
                        # Due controlli senza Muse: la scheda
                        # non c'e' piu', riscrivi l'URL.
                        registra_log(
                            "recupero: nessuna scheda Muse dopo "
                            "due controlli: riapro muse.ai con "
                            "l'URL.")
                        esito, msg_apertura = apri_url_muse(
                            self.cfg)
                        if esito == "non_trovata":
                            msg = msg_apertura
                            break
                    elif not presente:
                        continue  # ricontrolla una volta
                # Controllo prima del click: finestra/scheda
                # Muse o browser in primo piano?
                if esito != "nuova":
                    presente, dettaglio = verifica_muse_presente(
                        cercatore)
                    if not presente:
                        registra_log(
                            "recupero: prima del click Muse non "
                            "c'e' piu' (%s): riapro muse.ai con "
                            "l'URL invece di cliccare a vuoto."
                            % dettaglio)
                        esito, msg_apertura = apri_url_muse(
                            self.cfg)
                        if esito == "non_trovata":
                            msg = msg_apertura
                            break
                ultimo_secondo = {"n": -1}

                def segnala_attesa(trascorsi):
                    secondo = int(trascorsi)
                    if secondo != ultimo_secondo["n"]:
                        ultimo_secondo["n"] = secondo
                        self.mostra(
                            "Aspetto che il pulsante chiamata "
                            "compaia...",
                            "%s Da %d secondi: controllo in "
                            "continuo, clicco appena e' davvero "
                            "disponibile."
                            % (msg_apertura, secondo))

                ok, msg = clicca_pulsante(
                    self.cfg, segnala=segnala_attesa,
                    esito_apertura=esito, cercatore=cercatore)
                registra_log(
                    "recupero: giro %d click ok=%s esito=%s %s"
                    % (recupero + 1, ok, esito, msg))
                if ok:
                    self.chiamata.riavvia_attesa(time.time())
                    msg = self._dopo_click_chiamata(
                        msg, ok, esito, cercatore=cercatore)
                    break
                # Click fallito: Muse esiste ancora?
                presente, dettaglio = verifica_muse_presente(
                    cercatore)
                decisione = decidi_recupero(
                    esito, presente, click_ok=False)
                registra_log(
                    "recupero: click fallito, Muse presente=%s "
                    "decisione=%s (%s)."
                    % (presente, decisione, dettaglio))
                if decisione == "ferma" or recupero >= 2:
                    break
                # Muse sparito: giro dopo riapre URL/controlla.
                self.mostra(
                    "Muse non c'e' piu': lo riapro...",
                    "Riscrivo muse.ai e aspetto il pulsante "
                    "chiamata.")
            if not ok and pausa_auto:
                self.chiamata.annulla_attesa()
            if pausa_auto:
                self.mostra_stato(
                    (msg_apertura + " " + msg).strip())
            else:
                self.mostra(
                    "In ascolto: di' \u00ab%s\u00bb"
                    % self.nome_assistente,
                    (msg_apertura + " " + msg).strip())
        except Exception as e:
            self.chiamata.annulla_attesa()
            self.mostra("Errore in attivazione", str(e))

    # -- ascolto microfono + Vosk (tutto in locale) --
    def loop_ascolto(self):
        try:
            import sounddevice as sd
            from vosk import Model, KaldiRecognizer
        except ImportError as e:
            self.mostra(self.t("librerie_mancanti"),
                        self.t("installa_prima") % e)
            return
        modelli = {}

        def crea_riconoscitore(parola, lingua):
            # Grammatica: parola scelta + parole comuni della
            # lingua come alternative + [unk]. Con la sola
            # parola chiave il riconoscitore la "sente" in
            # quasi qualsiasi parlato (bug segnalato).
            percorso = percorso_modello(lingua)
            if percorso is None:
                raise FileNotFoundError(
                    "modello vocale %s mancante" % lingua)
            chiave = str(percorso)
            if chiave not in modelli:
                modelli[chiave] = Model(chiave)
            riconoscitore = KaldiRecognizer(
                modelli[chiave], 16000,
                grammatica(parola, lingua))
            riconoscitore.SetWords(True)
            return riconoscitore

        # Primo avvio: niente ascolto finche' l'utente non
        # sceglie lingua e nome nella finestrella.
        while not self.stop.is_set():
            with self._lock_parola:
                if self._parola_da_applicare:
                    break
            time.sleep(0.5)
        if self.stop.is_set():
            return
        rec = None
        while not self.stop.is_set() and rec is None:
            try:
                with self._lock_parola:
                    parola_riconoscitore = self._parola_da_applicare
                    lingua_riconoscitore = self._lingua_da_applicare
                    versione_parola = self._versione_parola
                rec = crea_riconoscitore(parola_riconoscitore,
                                         lingua_riconoscitore)
            except FileNotFoundError:
                # v3.3: non morire: aspetta che il modello della
                # lingua scelta venga scaricato (installer o
                # download chiesto al cambio lingua), poi parti.
                self.mostra(self.t("modello_mancante"),
                            self.t("modello_mancante_dettaglio"))
                while not self.stop.is_set():
                    with self._lock_parola:
                        lingua_ora = self._lingua_da_applicare
                        versione_ora = self._versione_parola
                    if percorso_modello(lingua_ora) is not None \
                            or versione_ora != versione_parola:
                        break
                    time.sleep(0.5)
            except Exception as e:
                self.mostra(self.t("errore_modello"), str(e))
                return
        if rec is None:
            return

        def applica_parola_se_cambiata():
            """Ricostruisce il riconoscitore se nome o lingua
            sono stati cambiati nella finestrella (v2.9/v3.0),
            senza riavvio."""
            nonlocal rec, parola_riconoscitore
            nonlocal lingua_riconoscitore, versione_parola
            with self._lock_parola:
                if self._versione_parola == versione_parola:
                    return False
                nuova_parola = self._parola_da_applicare
                nuova_lingua = self._lingua_da_applicare
                nuova_versione = self._versione_parola
            if percorso_modello(nuova_lingua) is None:
                # Modello mancante: non consumare la versione,
                # cosi' appena il download finisce si riprova.
                if self._modello_mancante_segnalato != nuova_versione:
                    self._modello_mancante_segnalato = nuova_versione
                    registra_log(
                        "cambio lingua: modello %s mancante, "
                        "ascolto resta %r/%s finche' non viene "
                        "scaricato." % (nuova_lingua,
                                        parola_riconoscitore,
                                        lingua_riconoscitore))
                    self.mostra(
                        self.t("modello_mancante"),
                        self.t("modello_mancante_dettaglio"))
                return False
            try:
                nuovo_rec = crea_riconoscitore(nuova_parola,
                                               nuova_lingua)
            except Exception as e:
                registra_log(
                    "cambio nome/lingua: grammatica Vosk per "
                    "%r/%s non creata (%r): resta %r/%s."
                    % (nuova_parola, nuova_lingua, e,
                       parola_riconoscitore, lingua_riconoscitore))
                versione_parola = nuova_versione
                return False
            rec = nuovo_rec
            parola_riconoscitore = nuova_parola
            lingua_riconoscitore = nuova_lingua
            versione_parola = nuova_versione
            registra_log(
                "nome/lingua applicati all'ascolto: parola=%r "
                "lingua=%s, grammatica Vosk ricostruita."
                % (nuova_parola, nuova_lingua))
            return True

        def callback(indata, frames, time_info, status):
            self.coda_audio.put(bytes(indata))

        self.mostra_stato(self.t("audio_locale"))
        try:
            with sd.RawInputStream(samplerate=16000, blocksize=4000,
                                   dtype="int16", channels=1,
                                   callback=callback):
                era_in_ascolto = True
                while not self.stop.is_set():
                    try:
                        dati = self.coda_audio.get(timeout=0.5)
                    except queue.Empty:
                        if applica_parola_se_cambiata():
                            era_in_ascolto = True
                            self.mostra_stato(
                                self.t("ora_ascolto")
                                % self.nome_assistente)
                        continue
                    if applica_parola_se_cambiata():
                        era_in_ascolto = True
                    if not self.in_ascolto:
                        # In pausa (manuale o chiamata): audio
                        # scartato, cosi' dire il nome in chiamata
                        # non riattiva.
                        era_in_ascolto = False
                        continue
                    if not era_in_ascolto:
                        rec.Reset()  # niente residui di prima della pausa
                        era_in_ascolto = True
                    if rec.AcceptWaveform(dati):
                        # SOLO risultato finale, con confidenza della
                        # parola chiave sopra soglia. I risultati parziali
                        # NON attivano mai: non hanno confidenza e con la
                        # grammatica ristretta contengono la parola
                        # scelta quasi sempre (causa del bug).
                        risultato = json.loads(rec.Result())
                        attiva, conf = decisione_attivazione(
                            risultato, parola_riconoscitore,
                            self.cfg["confidenza_minima"])
                        if attiva:
                            self.attiva("voce")
                        elif risultato.get("text"):
                            # Aiuta a tarare la soglia: mostra cosa ha
                            # sentito e con che confidenza, senza attivare.
                            dettaglio = "%s: «%s»" % (
                                self.t("ultimo_sentito"),
                                risultato["text"][:60])
                            if conf is not None:
                                dettaglio += (" (%s %.2f, "
                                              "%s %.2f)" % (
                                                  self.t("confidenza"),
                                                  conf,
                                                  self.t("soglia"),
                                                  float(self.cfg[
                                                      "confidenza_minima"])))
                            self.mostra_stato(dettaglio)
                    # else: risultato parziale, ignorato di proposito.
        except Exception as e:
            self.mostra(self.t("errore_microfono"), str(e))


def main():
    if "--selftest" in sys.argv:
        assert contiene_parola("luna", "luna")
        assert contiene_parola("ehi luna apri", "luna")
        assert not contiene_parola("gliuna", "luna")
        assert not contiene_parola("", "luna")
        assert cooldown_scaduto(0, 11, 10)
        assert not cooldown_scaduto(5, 11, 10)
        cfg = carica_config()
        # Pacchetto generico: nessun nome preimpostato; la
        # config personale dell'utente conserva il suo nome.
        assert DEFAULT_CONFIG["nome_assistente"] == ""
        assert DEFAULT_CONFIG["parola"] == ""
        assert DEFAULT_CONFIG["lingua"] == ""
        assert nome_assistente_da_config(DEFAULT_CONFIG) == ("", "")
        assert not configurazione_completa(DEFAULT_CONFIG)
        assert configurazione_completa(
            dict(DEFAULT_CONFIG, lingua="it",
                 nome_assistente="Pippo", parola="pippo"))
        assert nome_assistente_da_config(
            {"nome_assistente": "Pippo", "parola": "pippo"}) == \
            ("Pippo", "pippo")
        assert NOME_PROGRAMMA == "Muse Wake Word"
        assert FIRMA == "dev by F4k3M4n"
        assert GITHUB_URL == "https://github.com/F4k3M4n/Muse-Wake-Word"
        assert LOG_PATH.name == "muse_log.txt"
        # Tooltip presenti e completi in entrambe le lingue.
        chiavi_tip = [k for k in TESTI_UI["it"]
                      if k.startswith("tip_")]
        assert chiavi_tip and all(
            TESTI_UI[lingua].get(k)
            for lingua in ("it", "en") for k in chiavi_tip)
        assert "5 secondi" in TESTI_UI["it"]["tip_tara"]
        assert "5 seconds" in TESTI_UI["en"]["tip_tara"]
        assert cfg["confidenza_minima"] >= 0.7  # mai piu' soglia 0
        # Attivazione: solo "luna" finale con confidenza sopra soglia.
        def ris(parole):
            return {"text": " ".join(p for p, _ in parole),
                    "result": [{"word": p, "conf": c} for p, c in parole]}
        # Parola diversa: non attiva, anche con confidenza altissima.
        assert decisione_attivazione(ris([("ciao", 0.99)]),
                                     "luna", 0.75) == (False, None)
        # [unk]: non attiva mai.
        assert decisione_attivazione(ris([("[unk]", 0.99)]),
                                     "luna", 0.75) == (False, None)
        # "luna" con confidenza bassa: non attiva.
        attiva, conf = decisione_attivazione(ris([("luna", 0.40)]),
                                             "luna", 0.75)
        assert not attiva and conf == 0.40
        # "luna" con confidenza alta: attiva.
        attiva, conf = decisione_attivazione(ris([("luna", 0.92)]),
                                             "luna", 0.75)
        assert attiva and conf == 0.92
        # "luna" senza confidenza riportata: non attiva.
        assert decisione_attivazione(
            {"text": "luna", "result": [{"word": "luna"}]},
            "luna", 0.75) == (False, None)
        # Testo vuoto / nessuna parola: non attiva.
        assert decisione_attivazione({"text": "", "result": []},
                                     "luna", 0.75) == (False, None)
        # Grammatica: chiave + distrattori + [unk], senza doppioni.
        g = json.loads(grammatica("luna"))
        assert g[0] == "luna" and g[-1] == "[unk]" and "ciao" in g
        assert len(g) == len(set(g))
        # v2.9 nome assistente per tutti: normalizzazione,
        # grammatica col nome scelto e ascolto solo di quello.
        assert normalizza_nome_assistente("  pippo ") == (
            "Pippo", "pippo")
        assert normalizza_nome_assistente("Luna   Blu") == (
            "Luna Blu", "luna blu")
        assert normalizza_nome_assistente("") is None
        assert normalizza_nome_assistente("123") is None
        assert normalizza_nome_assistente("A") is None
        cfg_nome = dict(DEFAULT_CONFIG, click_x=123, click_y=456)
        assert applica_nome_assistente(cfg_nome, "Pippo") == (
            "Pippo", "pippo")
        assert (cfg_nome["click_x"], cfg_nome["click_y"]) == (123, 456)
        g_pippo = json.loads(grammatica(cfg_nome["parola"]))
        assert g_pippo[0] == "pippo" and "ciao" in g_pippo
        assert g_pippo[-1] == "[unk]" and "luna" not in g_pippo
        assert decisione_attivazione(ris([("pippo", 0.92)]),
                                     "pippo", 0.75) == (True, 0.92)
        assert decisione_attivazione(ris([("luna", 0.99)]),
                                     "pippo", 0.75) == (False, None)
        # Nome di due parole: sequenza completa, confidenza minima.
        attiva, conf = decisione_attivazione(
            ris([("luna", 0.91), ("blu", 0.82)]),
            "luna blu", 0.75)
        assert attiva and conf == 0.82
        assert decisione_attivazione(ris([("luna", 0.99)]),
                                     "luna blu", 0.75) == (False, None)
        # v3.0 bilingue + GitHub: lingua, distrattori EN,
        # testi UI e link GitHub.
        assert normalizza_lingua("en-US") == "en"
        assert normalizza_lingua("it") == "it"
        assert normalizza_lingua(None) == "it"
        g_en = json.loads(grammatica("pippo", "en"))
        assert g_en[0] == "pippo" and "hello" in g_en
        assert "ciao" not in g_en and g_en[-1] == "[unk]"
        assert testo_ui("en", "pausa").endswith("Pause listening")
        assert testo_ui("it", "pausa").endswith("Pausa ascolto")
        assert traduci_dettaglio(
            "Chiamata finita: ascolto ripreso.", "en") == \
            "Call ended: listening resumed."
        assert url_github_valido(GITHUB_URL_PLACEHOLDER) is None
        assert url_github_valido(GITHUB_URL) == GITHUB_URL
        assert url_github_valido(
            "https://github.com/F4k3M4n/repo/") == \
            "https://github.com/F4k3M4n/repo"
        assert url_github_valido("https://example.com/x/y") is None
        # v3.5: config vecchia col profilo -> repository,
        # taratura intatta; link personalizzato rispettato.
        cfg_gh = dict(DEFAULT_CONFIG, github_url=GITHUB_URL_VECCHIO_PROFILO,
                      click_x=123, click_y=456)
        assert migra_url_github(cfg_gh)
        assert cfg_gh["github_url"] == GITHUB_URL
        assert (cfg_gh["click_x"], cfg_gh["click_y"]) == (123, 456)
        cfg_gh2 = dict(DEFAULT_CONFIG,
                       github_url="https://github.com/F4k3M4n/altro")
        assert not migra_url_github(cfg_gh2)
        assert cfg_gh2["github_url"].endswith("/altro")
        # Migrazione config vecchia: soglia 0.0 corretta, taratura intatta.
        vecchia = dict(DEFAULT_CONFIG, confidenza_minima=0.0,
                       click_x=123, click_y=456)
        raw_vecchia = {"confidenza_minima": 0.0, "click_x": 123,
                       "click_y": 456}
        assert migra_config(vecchia, raw_vecchia)
        assert vecchia["confidenza_minima"] == 0.75
        assert (vecchia["click_x"], vecchia["click_y"]) == (123, 456)
        # Config gia' nuova: nessuna migrazione, soglia scelta rispettata.
        nuova = dict(DEFAULT_CONFIG, confidenza_minima=0.6)
        assert not migra_config(nuova, {"versione_config": 4,
                                        "confidenza_minima": 0.6})
        assert nuova["confidenza_minima"] == 0.6
        # v3.4: default v3.3 lenti aggiornati a rapidi,
        # personalizzati e taratura intatti.
        cfg_v33 = dict(DEFAULT_CONFIG, click_x=111, click_y=222,
                       controllo_pulsante_secondi=0.5,
                       attesa_fallback_coordinate_secondi=30,
                       stabilita_finestra_secondi=4.0)
        assert migra_config(cfg_v33, {
            "versione_config": 3, "click_x": 111, "click_y": 222,
            "controllo_pulsante_secondi": 0.5,
            "attesa_fallback_coordinate_secondi": 30,
            "stabilita_finestra_secondi": 4.0})
        assert cfg_v33["controllo_pulsante_secondi"] == 0.1
        assert cfg_v33["attesa_fallback_coordinate_secondi"] == 10
        assert cfg_v33["stabilita_finestra_secondi"] == 1.0
        assert cfg_v33["versione_config"] == 4
        assert (cfg_v33["click_x"], cfg_v33["click_y"]) == (111, 222)
        cfg_lento = dict(DEFAULT_CONFIG,
                         controllo_pulsante_secondi=0.3)
        assert migra_config(cfg_lento, {
            "versione_config": 3,
            "controllo_pulsante_secondi": 0.3})
        assert cfg_lento["controllo_pulsante_secondi"] == 0.3
        # v3.3: vecchi default attesa pulsante aggiornati,
        # valori personalizzati e taratura intatti.
        cfg_v2 = dict(DEFAULT_CONFIG, click_x=111, click_y=222,
                      attesa_pulsante_timeout_secondi=60,
                      attesa_fallback_coordinate_secondi=10,
                      stabilita_finestra_secondi=1.0)
        raw_v2 = {"versione_config": 2, "click_x": 111,
                  "click_y": 222,
                  "attesa_pulsante_timeout_secondi": 60,
                  "attesa_fallback_coordinate_secondi": 10,
                  "stabilita_finestra_secondi": 1.0}
        assert migra_config(cfg_v2, raw_v2)
        assert cfg_v2["attesa_pulsante_timeout_secondi"] == 120
        assert cfg_v2["attesa_fallback_coordinate_secondi"] == 10
        assert cfg_v2["stabilita_finestra_secondi"] == 1.0
        assert (cfg_v2["click_x"], cfg_v2["click_y"]) == (111, 222)
        cfg_custom = dict(DEFAULT_CONFIG,
                          attesa_pulsante_timeout_secondi=90)
        assert migra_config(cfg_custom, {
            "versione_config": 2,
            "attesa_pulsante_timeout_secondi": 90})
        assert cfg_custom["attesa_pulsante_timeout_secondi"] == 90
        # v3.3: un solo modello per lingua, download solo quello.
        assert info_modello("it")[1].endswith("it-0.22.zip")
        assert info_modello("en")[1].endswith("en-us-0.15.zip")
        import io as _io
        import tempfile as _tempfile
        import zipfile as _zipfile
        _buf = _io.BytesIO()
        with _zipfile.ZipFile(_buf, "w") as _z:
            _z.writestr("vosk-model-small-en-us-0.15/am/final.mdl",
                        b"finto")
        _zip_bytes = _buf.getvalue()
        _base_vecchia = globals()["BASE"]
        _model_vecchia = globals()["MODEL_DIR"]
        try:
            with _tempfile.TemporaryDirectory() as _tmp:
                globals()["BASE"] = Path(_tmp)
                globals()["MODEL_DIR"] = Path(_tmp) / "modello"
                _url_chieste = []
                def _apri_finto(url):
                    _url_chieste.append(url)
                    return _io.BytesIO(_zip_bytes)
                _cartella = scarica_modello("en",
                                            apri_url=_apri_finto)
                assert _url_chieste == [info_modello("en")[2]]
                assert (_cartella / "am" / "final.mdl").exists()
                assert percorso_modello("it") is None
                # Gia' presente: nessun secondo download.
                scarica_modello("en", apri_url=_apri_finto)
                assert len(_url_chieste) == 1
        finally:
            globals()["BASE"] = _base_vecchia
            globals()["MODEL_DIR"] = _model_vecchia
        # Rilevamento microfono: conta solo Brave, stop==0 = in uso.
        assert microfono_brave_in_uso_da_voci(
            [(r"C:#...#brave.exe", 100, 0)])
        assert not microfono_brave_in_uso_da_voci(
            [(r"C:#...#brave.exe", 100, 200)])
        assert not microfono_brave_in_uso_da_voci(
            [(r"C:#Python#python.exe", 100, 0)])  # siamo noi: ignorati
        assert not microfono_brave_in_uso_da_voci([])
        # Flusso normale: attivato -> chiamata -> finita -> ascolto.
        s = StatoChiamata(cfg)
        s.attivato(0)
        assert s.stato == "attesa"
        assert s.aggiorna(False, 10)[0] == "attesa"
        assert s.aggiorna(True, 12) == ("chiamata", "chiamata_rilevata")
        assert s.aggiorna(True, 100)[0] == "chiamata"
        assert s.aggiorna(False, 110)[0] == "chiamata"   # debounce
        assert s.aggiorna(False, 112)[0] == "chiamata"   # < 3s liberi
        assert s.aggiorna(False, 114) == ("ascolto", "chiamata_finita")
        # Chiamata partita a mano: pausa e ripresa automatiche.
        assert s.aggiorna(True, 200) == ("chiamata", "chiamata_rilevata")
        assert s.aggiorna(False, 300)[0] == "chiamata"
        assert s.aggiorna(False, 304) == ("ascolto", "chiamata_finita")
        # Sfarfallio a fine chiamata: non riattiva prima del debounce.
        s.aggiorna(True, 400)
        s.aggiorna(False, 500)
        s.aggiorna(True, 501)            # microfono di nuovo in uso
        assert s.aggiorna(False, 502)[0] == "chiamata"
        assert s.aggiorna(False, 506) == ("ascolto", "chiamata_finita")
        # Chiamata mai partita: dopo l'attesa massima riprende.
        s.attivato(600)
        assert s.aggiorna(False, 600 + 44)[0] == "attesa"
        assert s.aggiorna(False, 600 + 46) == (
            "ascolto", "chiamata_non_rilevata")
        # Rilevamento non disponibile: fallback a tempo.
        s.attivato(1000)
        assert s.aggiorna(None, 1000 + 599)[0] == "attesa"
        assert s.aggiorna(None, 1000 + 601) == (
            "ascolto", "fallback_scaduto")
        # --- Scheda Muse gia' aperta: niente pannello nuovo ---
        brave_exe = r"C:\Program Files\BraveSoftware\Brave-Browser" \
                    r"\Application\brave.exe"
        # Muse scheda attiva in una finestra Brave: porta davanti quella.
        azione, hwnd = piano_apertura([
            (11, "YouTube - Brave", brave_exe),
            (22, "Muse - Brave", brave_exe),
        ])
        assert (azione, hwnd) == ("esistente", 22)
        # Brave aperto, Muse non attivo: cerca tra le schede Brave,
        # ignorando le finestre di altri programmi.
        azione, hwnds = piano_apertura([
            (11, "YouTube - Brave", brave_exe),
            (33, "Documenti", r"C:\Windows\explorer.exe"),
            (44, "Notizie - Brave", brave_exe),
        ])
        assert (azione, hwnds) == ("cerca_schede", [11, 44])
        # Nessuna finestra Brave: apre muse.ai.
        assert piano_apertura(
            [(33, "Documenti", r"C:\Windows\explorer.exe")]) == (
                "apri_nuova", None)
        assert piano_apertura([]) == ("apri_nuova", None)
        # Processo non leggibile: si ripiega sul titolo "- Brave".
        assert piano_apertura([(11, "YouTube - Brave", "")]) == (
            "cerca_schede", [11])
        # Giro schede: Muse terza scheda -> trovata dopo 2 cambi.
        titoli = iter(["YouTube - Brave", "Notizie - Brave",
                       "Muse - Brave"])
        stato_titolo = {"t": "YouTube - Brave"}
        def leggi_finto():
            return stato_titolo["t"]
        def cambia_finto():
            stato_titolo["t"] = next(titoli, stato_titolo["t"])
        # primo leggi: iniziale; poi ogni cambio avanza la sequenza
        titoli = iter(["Notizie - Brave", "Muse - Brave"])
        assert cerca_scheda_muse(leggi_finto, cambia_finto, 20,
                                 dormi=lambda s: None)
        assert stato_titolo["t"] == "Muse - Brave"
        # Giro completo senza Muse: si ferma al ritorno alla partenza.
        sequenza = ["Notizie - Brave", "Sport - Brave",
                    "YouTube - Brave", "Notizie - Brave"]
        stato_titolo["t"] = "YouTube - Brave"
        cambi = {"n": 0}
        def cambia_giro():
            stato_titolo["t"] = sequenza[min(cambi["n"],
                                             len(sequenza) - 1)]
            cambi["n"] += 1
        assert not cerca_scheda_muse(leggi_finto, cambia_giro, 20,
                                     dormi=lambda s: None)
        assert cambi["n"] == 3  # non gira all'infinito
        # Una scheda sola (titolo mai cambia): si ferma al limite.
        stato_titolo["t"] = "YouTube - Brave"
        cambi["n"] = 0
        def cambia_fermo():
            cambi["n"] += 1
        assert not cerca_scheda_muse(leggi_finto, cambia_fermo, 5,
                                     dormi=lambda s: None)
        assert cambi["n"] == 5
        # Muse gia' attivo: nessun cambio scheda.
        stato_titolo["t"] = "Muse - Brave"
        cambi["n"] = 0
        assert cerca_scheda_muse(leggi_finto, cambia_fermo, 5,
                                 dormi=lambda s: None)
        assert cambi["n"] == 0
        # Chiamata gia' in corso: niente nuovo click sul pulsante.
        # Schede Muse doppie: marcatore unico, keeper tenuto,
        # non-Muse mai chiuse, altre finestre svuotate di Muse.
        assert id_scheda_muse("Muse\u00b7a3f9k2 \u2014 Chat \u2014 Luna - Brave") == "a3f9k2"
        assert id_scheda_muse("Chat \u2014 Luna - Brave") is None
        assert id_scheda_muse("muse band - Cerca - Brave") is None
        def fake_finestra(schede):
            stato = {"schede": list(schede), "i": 0}
            def leggi():
                return stato["schede"][stato["i"]] if stato["schede"] else ""
            def cambia():
                if stato["schede"]:
                    stato["i"] = (stato["i"] + 1) % len(stato["schede"])
            def chiudi():
                if stato["schede"]:
                    stato["schede"].pop(stato["i"])
                    if stato["schede"]:
                        stato["i"] %= len(stato["schede"])
            return stato, leggi, cambia, chiudi
        keeper = "Muse\u00b7keeper \u2014 Chat - Brave"
        stato, leggi, cambia, chiudi = fake_finestra([
            keeper, "YouTube - Brave",
            "Muse\u00b7dup001 \u2014 Chat - Brave",
            "Muse\u00b7dup002 \u2014 Altra chat - Brave",
            "museo egizio - Brave"])
        chiuse, completo = chiudi_doppioni_muse(
            leggi, cambia, chiudi, attesa_secondi=0,
            dormi=lambda s: None, keeper_id="keeper")
        assert (chiuse, completo) == (2, True), (chiuse, completo, stato)
        assert stato["schede"] == [keeper, "YouTube - Brave",
                                   "museo egizio - Brave"], stato
        assert leggi() == keeper
        # Altra finestra: tutte le Muse chiuse, non-Muse restano.
        stato, leggi, cambia, chiudi = fake_finestra([
            "Muse\u00b7dup003 \u2014 Chat - Brave", "News - Brave",
            "Muse\u00b7dup004 \u2014 Chat - Brave"])
        chiuse, completo = chiudi_doppioni_muse(
            leggi, cambia, chiudi, attesa_secondi=0,
            dormi=lambda s: None, keeper_id=None)
        assert (chiuse, completo) == (2, True), (chiuse, completo, stato)
        assert stato["schede"] == ["News - Brave"], stato
        # Senza marcatore sul keeper: niente chiusure.
        stato, leggi, cambia, chiudi = fake_finestra([
            "Chat - Brave", "Muse\u00b7dup005 \u2014 Chat - Brave"])
        assert chiudi_doppioni_muse(
            leggi, cambia, chiudi, attesa_secondi=0,
            dormi=lambda s: None, keeper_id="keeper") == (0, False)
        assert len(stato["schede"]) == 2
        # v2.6: keeper Muse senza codice tenuto, doppie col
        # codice chiuse, non-Muse restano.
        stato, leggi, cambia, chiudi = fake_finestra([
            "Muse - Brave", "YouTube - Brave",
            "Muse\u00b7dup006 \u2014 Chat - Brave",
            "Muse\u00b7dup007 \u2014 Altra - Brave"])
        chiuse, completo = chiudi_doppioni_muse(
            leggi, cambia, chiudi, attesa_secondi=0,
            dormi=lambda s: None,
            keeper_id="__keeper_senza_marcatore__",
            keeper_senza_marcatore=True)
        assert (chiuse, completo) == (2, True), (chiuse, stato)
        assert stato["schede"] == ["Muse - Brave",
                                   "YouTube - Brave"], stato
        assert leggi() == "Muse - Brave"
        # v3.3 schede doppie: titolo lento (cambia dopo 3
        # letture) e prima chiusura che non va a segno:
        # verifica + riprova chiudono comunque il doppione.
        stato, leggi, cambia, chiudi = fake_finestra([
            keeper, "YouTube - Brave",
            "Muse\u00b7dup008 \u2014 Chat - Brave"])
        _letture = {"n": 0, "titolo": keeper}
        _chiusure = {"n": 0}
        def leggi_lento():
            _letture["n"] += 1
            if _letture["n"] % 3 == 0:
                _letture["titolo"] = leggi()
            return _letture["titolo"]
        def chiudi_al_secondo():
            _chiusure["n"] += 1
            if _chiusure["n"] >= 2:
                chiudi()
            return True
        chiuse, completo = chiudi_doppioni_muse(
            leggi_lento, cambia, chiudi_al_secondo,
            attesa_secondi=0, dormi=lambda s: None,
            keeper_id="keeper")
        assert (chiuse, completo) == (1, True), (chiuse, stato)
        assert stato["schede"] == [keeper, "YouTube - Brave"], stato
        # v3.3: schede non-Muse omonime non bloccano il giro e
        # non vengono chiuse; il doppione dopo di loro si chiude.
        stato, leggi, cambia, chiudi = fake_finestra([
            keeper, "News - Brave", "News - Brave",
            "Muse\u00b7dup009 \u2014 Chat - Brave", "News - Brave"])
        chiuse, completo = chiudi_doppioni_muse(
            leggi, cambia, chiudi, attesa_secondi=0,
            dormi=lambda s: None, keeper_id="keeper")
        assert (chiuse, completo) == (1, True), (chiuse, stato)
        assert stato["schede"] == [keeper, "News - Brave",
                                   "News - Brave",
                                   "News - Brave"], stato
        assert leggi() == keeper
        # v3.3 conferma chiamata: microfono dopo qualche secondo.
        class _Oro:
            def __init__(self): self.t = 0.0
            def adesso(self): return self.t
            def dormi(self, sec): self.t += sec
        _o = _Oro()
        _esito, _sec = aspetta_conferma_chiamata(
            lambda: _o.t >= 3, lambda: True, timeout_secondi=45,
            attesa_pulsante_secondi=10, adesso_fn=_o.adesso,
            dormi=_o.dormi)
        assert _esito == "microfono" and _sec == 3.0
        # Click mancato: pulsante ancora visibile -> riclicca,
        # mai Avatar PiP.
        _o = _Oro()
        _esito, _sec = aspetta_conferma_chiamata(
            lambda: False, lambda: True, timeout_secondi=45,
            attesa_pulsante_secondi=10, adesso_fn=_o.adesso,
            dormi=_o.dormi)
        assert _esito == "pulsante_ancora_visibile" and _sec == 10.0
        # Microfono non rilevabile ma pulsante sparito: conferma.
        _o = _Oro()
        _esito, _sec = aspetta_conferma_chiamata(
            lambda: None, lambda: False, timeout_secondi=45,
            attesa_pulsante_secondi=10, adesso_fn=_o.adesso,
            dormi=_o.dormi)
        assert _esito == "microfono_non_disponibile"
        # Nessuna conferma: timeout, niente Avatar PiP.
        _o = _Oro()
        _esito, _sec = aspetta_conferma_chiamata(
            lambda: False, lambda: False, timeout_secondi=5,
            attesa_pulsante_secondi=10, adesso_fn=_o.adesso,
            dormi=_o.dormi)
        assert _esito == "timeout" and _sec == 5.0
        assert not deve_cliccare_chiamata("chiamata", False)
        assert not deve_cliccare_chiamata("ascolto", True)
        assert deve_cliccare_chiamata("ascolto", False)
        assert deve_cliccare_chiamata("attesa", None)
        # --- Attesa attiva del pulsante (niente attesa fissa) ---
        # Orologio finto: dormi() fa avanzare il tempo.
        class OrologioFinto:
            def __init__(self):
                self.t = 0.0
            def adesso(self):
                return self.t
            def dormi(self, secondi):
                self.t += secondi
        # Pulsante gia' presente: trovato subito, nessuna attesa.
        orologio = OrologioFinto()
        controlli = {"n": 0}
        def cerca_subito():
            controlli["n"] += 1
            return (100, 200)
        punto = aspetta_pulsante(cerca_subito, 60, 0.5,
                                 adesso_fn=orologio.adesso,
                                 dormi=orologio.dormi)
        assert punto == (100, 200)
        assert controlli["n"] == 1 and orologio.t == 0.0
        # Pulsante appare dopo alcuni controlli (pagina che si carica):
        # clicca solo allora, non prima.
        orologio = OrologioFinto()
        controlli = {"n": 0}
        def cerca_tardi():
            controlli["n"] += 1
            return (100, 200) if controlli["n"] >= 5 else None
        punto = aspetta_pulsante(cerca_tardi, 60, 0.5,
                                 adesso_fn=orologio.adesso,
                                 dormi=orologio.dormi)
        assert punto == (100, 200)
        assert controlli["n"] == 5 and orologio.t == 2.0
        # Pulsante mai appare: timeout, nessun punto -> nessun click.
        orologio = OrologioFinto()
        controlli = {"n": 0}
        def cerca_mai():
            controlli["n"] += 1
            return None
        punto = aspetta_pulsante(cerca_mai, 2, 0.5,
                                 adesso_fn=orologio.adesso,
                                 dormi=orologio.dormi)
        assert punto is None
        assert orologio.t == 2.0 and controlli["n"] == 5
        # Finestra non Muse/Brave in primo piano: non cerca finche'
        # non torna davanti, ma il timeout scorre lo stesso.
        orologio = OrologioFinto()
        controlli = {"n": 0}
        def puo_cercare_dopo():
            return orologio.t >= 1.0
        punto = aspetta_pulsante(cerca_subito, 60, 0.5,
                                 puo_cercare=puo_cercare_dopo,
                                 adesso_fn=orologio.adesso,
                                 dormi=orologio.dormi)
        assert punto == (100, 200) and orologio.t == 1.0
        # Ripiego senza immagine: titolo Muse subito, ma aspetta
        # comunque l'attesa minima prima di cliccare alle coordinate.
        orologio = OrologioFinto()
        assert aspetta_finestra_muse(lambda: "Muse - Brave", 4, 60,
                                     0.5, adesso_fn=orologio.adesso,
                                     dormi=orologio.dormi)
        assert orologio.t == 4.0
        # Titolo Muse arriva tardi (Brave a freddo): pronta appena
        # compare, se l'attesa minima e' gia' passata.
        orologio = OrologioFinto()
        def titolo_tardi():
            return "Muse - Brave" if orologio.t >= 10 else "Brave"
        assert aspetta_finestra_muse(titolo_tardi, 4, 60, 0.5,
                                     adesso_fn=orologio.adesso,
                                     dormi=orologio.dormi)
        assert orologio.t == 10.0
        # Finestra Muse mai pronta: timeout, niente click coordinate.
        orologio = OrologioFinto()
        assert not aspetta_finestra_muse(lambda: "YouTube - Brave",
                                         4, 3, 0.5,
                                         adesso_fn=orologio.adesso,
                                         dormi=orologio.dormi)
        assert orologio.t == 3.0
        # Default nuovi presenti anche con config vecchia (mancanti):
        # carica_config parte dai DEFAULT e sovrascrive con il file.
        assert DEFAULT_CONFIG["attesa_pulsante_timeout_secondi"] == 120
        assert DEFAULT_CONFIG["controllo_pulsante_secondi"] == 0.1
        assert cfg["attesa_pulsante_timeout_secondi"] >= 30
        # Pulsante mai comparso: attesa annullata, ascolto ripreso.
        s2 = StatoChiamata(cfg)
        s2.attivato(0)
        assert s2.annulla_attesa() and s2.stato == "ascolto"
        # Click dopo lunga attesa: rilevamento riparte dal click.
        s2.attivato(0)
        s2.riavvia_attesa(50)
        assert s2.aggiorna(False, 50 + 44)[0] == "attesa"
        assert s2.aggiorna(True, 50 + 45) == (
            "chiamata", "chiamata_rilevata")
        # --- Bug hover / scheda nuova (segnalato, 26/12/2026) ---
        # "Muse" nel titolo di un altro programma non e' la scheda.
        assert piano_apertura([
            (11, "muse - Esplora file", r"C:\Windows\explorer.exe"),
        ]) == ("apri_nuova", None)
        # Nuova scheda solo se Brave chiuso o giro completo senza Muse.
        assert deve_aprire_nuova_scheda("nessuna_finestra")
        assert deve_aprire_nuova_scheda("non_trovata_completa")
        assert not deve_aprire_nuova_scheda("inconcludente")
        # Giro schede: completo solo tornando alla partenza.
        sequenza = ["Notizie - Brave", "YouTube - Brave"]
        stato_titolo["t"] = "YouTube - Brave"
        cambi["n"] = 0
        def cambia_giro2():
            stato_titolo["t"] = sequenza[min(cambi["n"], 1)]
            cambi["n"] += 1
        assert cerca_scheda_muse_dettaglio(
            leggi_finto, cambia_giro2, 20,
            dormi=lambda s: None) == (False, True)
        # Titolo mai cambia: inconcludente, niente scheda nuova.
        stato_titolo["t"] = "YouTube - Brave"
        assert cerca_scheda_muse_dettaglio(
            leggi_finto, cambia_fermo, 5,
            dormi=lambda s: None) == (False, False)
        # Mouse parcheggiato lontano dal pulsante (niente hover).
        px, py = punto_lontano(1800, 100, 1920, 1080)
        assert (px - 1800) ** 2 + (py - 100) ** 2 > 1000 ** 2
        # Regione di ricerca tagliata ai bordi.
        assert regione_ricerca(10, 10, 240, 1920, 1080) == (0, 0, 250, 250)
        assert regione_ricerca(None, 10, 240, 1920, 1080) is None
        # Coordinate affidabili solo a finestra delle stesse dimensioni.
        cfg_dim = dict(DEFAULT_CONFIG, finestra_taratura_larghezza=1920,
                       finestra_taratura_altezza=1040)
        assert coordinate_affidabili(cfg_dim, 1920, 1040)
        assert not coordinate_affidabili(cfg_dim, 1280, 800)
        assert coordinate_affidabili(DEFAULT_CONFIG, 1280, 800)
        # Immagine mai trovata ma Muse pronto e stabile: coordinate
        # dopo il fallback (10s), non dopo tutto il timeout (60s).
        orologio = OrologioFinto()
        tipo, punto = decidi_click_pulsante(
            cerca_mai, lambda: True, True, 60, 0.5,
            fallback_coordinate_secondi=10, stabilita_secondi=1.0,
            adesso_fn=orologio.adesso, dormi=orologio.dormi)
        assert (tipo, punto) == ("coordinate", None)
        assert orologio.t == 10.0
        # Immagine trovata prima del fallback: vince l'immagine.
        orologio = OrologioFinto()
        controlli = {"n": 0}
        tipo, punto = decidi_click_pulsante(
            cerca_tardi, lambda: True, True, 60, 0.5,
            fallback_coordinate_secondi=10, stabilita_secondi=1.0,
            adesso_fn=orologio.adesso, dormi=orologio.dormi)
        assert (tipo, punto) == ("immagine", (100, 200))
        assert orologio.t == 2.0
        # Finestra mai pronta: timeout, nessun click coordinate.
        orologio = OrologioFinto()
        tipo, punto = decidi_click_pulsante(
            cerca_mai, lambda: False, True, 3, 0.5,
            fallback_coordinate_secondi=1, stabilita_secondi=0.5,
            adesso_fn=orologio.adesso, dormi=orologio.dormi)
        assert (tipo, punto) == (None, None) and orologio.t == 3.0
        # Finestra pronta a tratti: la stabilita' riparte da zero.
        orologio = OrologioFinto()
        tipo, punto = decidi_click_pulsante(
            cerca_mai, lambda: orologio.t < 1.5 or orologio.t >= 2.0,
            True, 60, 0.5, fallback_coordinate_secondi=2,
            stabilita_secondi=1.0,
            adesso_fn=orologio.adesso, dormi=orologio.dormi)
        assert tipo == "coordinate" and orologio.t == 3.0
        # Senza coordinate tarate: solo immagine o niente.
        orologio = OrologioFinto()
        tipo, punto = decidi_click_pulsante(
            cerca_mai, lambda: True, False, 3, 0.5,
            fallback_coordinate_secondi=1, stabilita_secondi=0.5,
            adesso_fn=orologio.adesso, dormi=orologio.dormi)
        assert (tipo, punto) == (None, None)
        # Default nuovi presenti anche con config vecchia.
        assert DEFAULT_CONFIG["attesa_fallback_coordinate_secondi"] == 10
        assert DEFAULT_CONFIG["confidenza_immagine_pulsante"] == 0.8
        # --- Bug Brave gia' aperto con Muse non riconosciuto ---
        # Titolo Muse riconosciuto in tutte le varianti.
        for titolo_muse in ("Muse - Brave", "MUSE - Brave",
                            "muse.ai - Brave", "Muse AI — Brave",
                            "Chat con Luna | Muse - Brave",
                            "Muse", "  Muse  -  Brave "):
            assert e_titolo_muse(titolo_muse), titolo_muse
        for titolo_non_muse in ("YouTube - Brave", "Conversazione - Brave",
                                "", "Museo - Brave"):
            # "Museo" contiene "muse" ma non come parola: non conta.
            assert not e_titolo_muse(titolo_non_muse), titolo_non_muse
        # Finestra Brave riconosciuta da processo o da titolo.
        assert e_finestra_brave("Qualsiasi - Brave", brave_exe)
        assert e_finestra_brave("Conversazione - Brave", "")
        assert e_finestra_brave("Conversazione — Brave",
                                r"C:\Windows\explorer.exe")
        assert not e_finestra_brave("Documenti",
                                    r"C:\Windows\explorer.exe")
        # Muse gia' attivo con vari titoli: esistente, niente nuova.
        for titolo_muse in ("Muse - Brave", "MUSE.AI - Brave",
                            "Muse AI — Brave"):
            assert piano_apertura(
                [(22, titolo_muse, brave_exe)]) == ("esistente", 22)
        # Titolo conversazione senza "muse", Brave aperto: si gira
        # tra le schede Brave, NON si apre subito una scheda nuova.
        assert piano_apertura(
            [(22, "Conversazione - Brave", brave_exe)]) == (
                "cerca_schede", [22])
        # Pulsante gia' visibile: clicca subito, anche se nessun
        # titolo contiene Muse e anche se Brave sembra chiuso.
        assert piano_attivazione(True, [
            (22, "Conversazione - Brave", brave_exe)]) == (
                "clicca_subito", None)
        assert piano_attivazione(True, []) == ("clicca_subito", None)
        # Pulsante non visibile: piano normale (Brave chiuso -> nuova).
        assert piano_attivazione(False, []) == ("apri_nuova", None)
        assert piano_attivazione(False, [
            (22, "Conversazione - Brave", brave_exe)]) == (
                "cerca_schede", [22])
        # Scheda Muse attiva ma titolo senza "muse": il pulsante
        # visibile la riconosce subito, senza girare schede.
        stato_titolo["t"] = "Conversazione - Brave"
        cambi["n"] = 0
        assert cerca_scheda_muse_dettaglio(
            leggi_finto, cambia_fermo, 20, dormi=lambda s: None,
            pulsante_visibile=lambda: True) == (True, True)
        assert cambi["n"] == 0
        # Scheda Muse non attiva, titolo senza "muse": trovata
        # girando, quando il pulsante compare (terza scheda).
        sequenza = ["Notizie - Brave", "Conversazione - Brave",
                    "Sport - Brave"]
        stato_titolo["t"] = "YouTube - Brave"
        cambi["n"] = 0
        def cambia_verso_muse():
            stato_titolo["t"] = sequenza[min(cambi["n"],
                                             len(sequenza) - 1)]
            cambi["n"] += 1
        assert cerca_scheda_muse_dettaglio(
            leggi_finto, cambia_verso_muse, 20, dormi=lambda s: None,
            pulsante_visibile=lambda: (
                stato_titolo["t"] == "Conversazione - Brave")) == (
                    True, True)
        assert cambi["n"] == 2
        # Ne' titolo ne' pulsante in tutto il giro: giro completo,
        # solo allora aprire muse.ai e' giustificato.
        sequenza = ["Notizie - Brave", "YouTube - Brave"]
        stato_titolo["t"] = "YouTube - Brave"
        cambi["n"] = 0
        assert cerca_scheda_muse_dettaglio(
            leggi_finto, cambia_giro2, 20, dormi=lambda s: None,
            pulsante_visibile=lambda: False) == (False, True)
        # --- Avatar PiP automatico + Brave nascosto (sempre) ---
        # Entrambi i percorsi: Brave gia' aperto con Muse e Brave
        # chiuso aperto dal programma.
        for esito in ("clicca_subito", "esistente", "scheda_trovata",
                      "nuova"):
            assert deve_attivare_avatar_pip(cfg, True, esito), esito
        # Click chiamata fallito o ricerca inconcludente: niente PiP.
        assert not deve_attivare_avatar_pip(cfg, False, "nuova")
        assert not deve_attivare_avatar_pip(cfg, True, "non_trovata")
        # Disattivabile da config.
        cfg_no_pip = dict(cfg, avatar_pip_automatico=False)
        assert not deve_attivare_avatar_pip(cfg_no_pip, True, "nuova")
        assert not deve_attivare_avatar_pip(cfg_no_pip, True,
                                            "esistente")
        # Default attivi anche con config vecchia (chiavi mancanti).
        assert DEFAULT_CONFIG["avatar_pip_automatico"] is True
        assert DEFAULT_CONFIG["nascondi_brave_dopo_pip"] is True
        # Centro pulsante Avatar PiP dal rettangolo finestra Brave
        # massimizzata 1920x1040: 140x44, margine 14 in basso a destra.
        assert punto_pulsante_avatar_pip(0, 0, 1920, 1040) == (
            1920 - 14 - 70, 1040 - 14 - 22)
        # Finestra piccola ma sufficiente / troppo piccola: niente click.
        assert punto_pulsante_avatar_pip(100, 100, 500, 400) == (
            500 - 84, 400 - 36)
        assert punto_pulsante_avatar_pip(0, 0, 150, 60) is None
        # Ripiego senza conferma: solo con finestrella avatar
        # visibile (log l'utente 16:08: Brave nascosto senza avatar).
        principale = {"hwnd": 1, "titolo": "Chat - Brave",
                      "larghezza": 1920, "altezza": 1040}
        assert not finestrella_avatar_presente([principale])
        assert finestrella_avatar_presente([principale, {
            "hwnd": 2, "titolo": "Avatar PiP attivo | Muse",
            "larghezza": 360, "altezza": 240,
            "exstyle": WS_EX_TOPMOST}])
        # Marcatore estensione nel titolo scheda.
        assert e_titolo_avatar_pip("Avatar PiP attivo | Muse - Brave")
        assert not e_titolo_avatar_pip("Muse - Brave")
        assert not e_titolo_avatar_pip("Conversazione - Brave")
        # Tempi di click: MAI prima del ritardo (default 5s dal
        # click chiamata, anche con microfono gia' in uso: subito
        # il video avatar non e' quello giusto e si vede un
        # fotogramma fermo, prova sul campo 26/12/2026), poi riprove
        # ogni 3 secondi finche' non conferma.
        assert DEFAULT_CONFIG["ritardo_prima_avatar_pip_secondi"] == 5
        assert not decidi_click_avatar_pip(1, False, None, 3)
        assert not decidi_click_avatar_pip(1, True, None, 3)
        assert not decidi_click_avatar_pip(4.9, True, None, 3)
        assert decidi_click_avatar_pip(5, True, None, 3)
        # v3.3: mai Avatar PiP senza chiamata confermata.
        assert not decidi_click_avatar_pip(5, False, None, 3)
        assert not decidi_click_avatar_pip(60, False, None, 3)
        assert decidi_click_avatar_pip(5, False, None, 3, 5, True)
        assert not decidi_click_avatar_pip(6, True, 5, 3)
        assert decidi_click_avatar_pip(8, True, 5, 3)
        # Ritardo configurabile: 0 = click appena la chiamata parte.
        assert decidi_click_avatar_pip(1, True, None, 3, 0)
        assert not decidi_click_avatar_pip(7, True, None, 3, 8)
        # Nascondi Brave fuori schermo (NON minimizzato: da
        # minimizzato l'avatar si congelava, bug dell'utente 26/12/2026).
        # Area di lavoro 1920x1040 (barra applicazioni esclusa):
        # resta visibile solo un pezzettino 120x2px nell'angolo in
        # basso a destra (x = 1920-120, y = 1040-2), stesse
        # dimensioni, cosi' la pagina resta "visibile" per il
        # browser, l'avatar continua a muoversi e sul desktop si
        # vedono il desktop e solo la finestrella.
        area = (0, 0, 1920, 1040)
        assert posizione_fuori_schermo((0, 0, 1920, 1040), area) == \
            (1800, 1038, 1920, 1040)
        assert posizione_fuori_schermo((100, 50, 1100, 750), area) == \
            (1800, 1038, 1000, 700)
        # Secondo monitor a destra (coordinate oltre 1920): il
        # pezzettino resta sul monitor di Brave, in basso a destra.
        area2 = (1920, 0, 3840, 1040)
        assert posizione_fuori_schermo(
            (2000, 0, 3840, 1040), area2) == (3720, 1038, 1840, 1040)
        # Riconoscimento posizione nascosta (anche dopo riavvio del
        # programma): nascosta si', visibile no.
        assert finestra_nascosta_fuori_schermo(
            (1800, 1038, 3720, 2078), area)
        assert not finestra_nascosta_fuori_schermo(
            (0, 0, 1920, 1040), area)
        assert not finestra_nascosta_fuori_schermo(None, area)
        # Ripristino di ripiego: visibile e dentro l'area di lavoro.
        x, y, w, h = posizione_ripristino((0, 1034, 2500, 2074), area)
        assert (x, y) == (40, 40) and w <= 1920 and h <= 1040
        # Ripiego senza conferma (bug segnalato 26/12/2026 pomeriggio:
        # Avatar PiP funzionava ma Brave restava visibile perche'
        # il marcatore nel titolo non arrivava): nasconde comunque
        # dopo 7s dal primo click SOLO se la chiamata e' in corso
        # (microfono Brave attivo) e un click e' stato fatto.
        assert DEFAULT_CONFIG[
            "nascondi_brave_senza_conferma_secondi"] == 7
        # Primo click a 5s: a 11.9s ancora no, a 12s si'.
        assert not decidi_nascondi_senza_conferma(
            11.9, 5, 2, True, 7)
        assert decidi_nascondi_senza_conferma(12, 5, 2, True, 7)
        assert decidi_nascondi_senza_conferma(20, 5, 1, True, 7)
        # Senza chiamata in corso: mai (Brave potrebbe servire).
        assert not decidi_nascondi_senza_conferma(30, 5, 3, False, 7)
        assert not decidi_nascondi_senza_conferma(30, 5, 3, None, 7)
        # Senza click fatto: mai.
        assert not decidi_nascondi_senza_conferma(30, None, 0, True, 7)
        # Ripiego disattivato in config (0): solo conferma titolo.
        assert not decidi_nascondi_senza_conferma(30, 5, 3, True, 0)
        # Posizione ridotta di ripiego: max 480x320, stesso
        # pezzettino visibile 120x2 in basso a destra, anche su
        # secondo monitor.
        assert posizione_ridotta_fuori_schermo(
            (0, 0, 1920, 1040), area) == (1800, 1038, 480, 320)
        assert posizione_ridotta_fuori_schermo(
            (2000, 0, 3840, 1040), area2) == (3720, 1038, 480, 320)
        # La posizione ridotta conta come nascosta alla verifica.
        x, y, w, h = posizione_ridotta_fuori_schermo(
            (0, 0, 1920, 1040), area)
        assert finestra_nascosta_fuori_schermo(
            (x, y, x + w, y + h), area)
        # --- Brave nascosto sempre recuperabile (bug segnalato
        # 26/12/2026: icona nella barra, solo anteprima, Brave
        # fuori schermo non si riapriva) ---
        assert DEFAULT_CONFIG["riporta_brave_a_fine_chiamata"] is True
        # Ripristino da click icona SPENTO di default (bug segnalato
        # 26/12/2026: il primo piano tornava a Brave da solo
        # dopo il nascondimento, Brave ricompariva in chiamata
        # e l'avatar spariva).
        assert DEFAULT_CONFIG["ripristina_brave_se_cliccato"] is False
        assert DEFAULT_CONFIG[
            "conferma_fine_chiamata_brave_secondi"] == 6
        # A fine chiamata Brave torna da solo; non a chiamata non
        # rilevata o pausa massima (chiamata forse ancora in
        # corso: resta il pulsante "Mostra Brave").
        assert deve_riportare_brave(cfg, "chiamata_finita")
        assert deve_riportare_brave(cfg, "fallback_scaduto")
        assert not deve_riportare_brave(cfg, "chiamata_non_rilevata")
        assert not deve_riportare_brave(cfg, "pausa_massima")
        assert not deve_riportare_brave(cfg, "chiamata_rilevata")
        assert not deve_riportare_brave(cfg, None)
        cfg_no_riporta = dict(cfg, riporta_brave_a_fine_chiamata=False)
        assert not deve_riportare_brave(cfg_no_riporta,
                                        "chiamata_finita")
        # Chiusura PiP a fine chiamata (bug segnalato 26/12/2026: PiP
        # rimasta aperta copriva il pulsante alla chiamata dopo).
        assert DEFAULT_CONFIG["chiudi_pip_a_fine_chiamata"] is True
        assert deve_chiudere_pip(cfg, "chiamata_finita")
        assert deve_chiudere_pip(cfg, "fallback_scaduto")
        assert not deve_chiudere_pip(cfg, "chiamata_non_rilevata")
        assert not deve_chiudere_pip(cfg, "pausa_massima")
        assert not deve_chiudere_pip(
            dict(cfg, chiudi_pip_a_fine_chiamata=False),
            "chiamata_finita")
        # Chiusura scheda Muse a fine chiamata (v2.5): stessa
        # conferma della PiP, mai con chiamata forse in corso,
        # spegnibile da config, attiva anche con config vecchia.
        assert DEFAULT_CONFIG[
            "chiudi_scheda_muse_a_fine_chiamata"] is True
        assert "lavoro_pip_automatico" not in DEFAULT_CONFIG
        assert deve_chiudere_scheda_muse(cfg, "chiamata_finita")
        assert deve_chiudere_scheda_muse(cfg, "fallback_scaduto")
        assert not deve_chiudere_scheda_muse(
            cfg, "chiamata_non_rilevata")
        assert not deve_chiudere_scheda_muse(cfg, "pausa_massima")
        assert not deve_chiudere_scheda_muse(
            dict(cfg, chiudi_scheda_muse_a_fine_chiamata=False),
            "chiamata_finita")
        # Codice scheda: solo quella della chiamata; un'altra
        # scheda Muse o una non-Muse non si chiudono mai.
        assert scheda_muse_chiudibile(
            "Muse\u00b7abc123 \u2014 Chat - Brave", "abc123")
        assert not scheda_muse_chiudibile(
            "Muse\u00b7xyz789 \u2014 Chat - Brave", "abc123")
        assert not scheda_muse_chiudibile(
            "YouTube - Brave", "abc123")
        assert scheda_muse_chiudibile(
            "Muse\u00b7abc123 \u2014 Chat - Brave")
        assert scheda_muse_chiudibile("Muse - Brave")
        assert not scheda_muse_chiudibile("YouTube - Brave")
        # Identificazione finestra della chiamata: nascosta e/o
        # marcatore; ambiguita' senza preferita = niente.
        main_chiamata = {"hwnd": 22,
                         "titolo": "Avatar PiP attivo | Muse - Brave",
                         "larghezza": 1920, "altezza": 1040,
                         "rect": (1800, 1038, 3720, 2078),
                         "proprietario": 0, "exstyle": 0,
                         "salvata": True, "nascosta": True}
        main_altra = {"hwnd": 33, "titolo": "YouTube - Brave",
                      "larghezza": 1280, "altezza": 800,
                      "rect": (0, 0, 1280, 800),
                      "proprietario": 0, "exstyle": 0}
        scelto = scegli_scheda_chiamata(
            [main_altra, main_chiamata], hwnd_nascosti=[22])
        assert scelto["hwnd"] == 22 and scelto["nascosta"]
        assert scegli_scheda_chiamata([main_altra]) is None
        main_marker2 = dict(main_chiamata, hwnd=44, salvata=False,
                            nascosta=False, rect=(0, 0, 1920, 1040))
        assert scegli_scheda_chiamata(
            [main_chiamata, main_marker2])["hwnd"] == 22
        assert scegli_scheda_chiamata(
            [dict(main_marker2, hwnd=55), main_marker2]) is None
        assert scegli_scheda_chiamata(
            [dict(main_marker2, hwnd=55), main_marker2],
            hwnd_preferito=55)["hwnd"] == 55
        # Decisione finale Ctrl+W: solo handle esatto, Brave
        # principale visibile in primo piano, microfono libero,
        # scheda giusta.
        main_visibile = dict(
            main_chiamata, salvata=False, nascosta=False,
            rect=(0, 0, 1920, 1040),
            titolo="Muse\u00b7abc123 \u2014 Chat - Brave")
        ok, _motivo = decidi_chiusura_scheda_muse(
            main_visibile, 22, "abc123", 22, False)
        assert ok
        for dettaglio, atteso, codice, davanti, mic in (
                (main_visibile, 33, "abc123", 22, False),
                (main_visibile, 22, "xyz789", 22, False),
                (main_visibile, 22, "abc123", 99, False),
                (main_visibile, 22, "abc123", 22, True),
                (main_visibile, 22, "abc123", 22, None),
                (main_chiamata, 22, None, 22, False),
                (dict(main_visibile, titolo="YouTube - Brave"),
                 22, None, 22, False)):
            ok, _motivo = decidi_chiusura_scheda_muse(
                dettaglio, atteso, codice, davanti, mic)
            assert not ok, (dettaglio, atteso, codice, davanti, mic)
        # Fallback a tempo: microfono sconosciuto consentito
        # solo li', come la chiusura PiP v2.4.
        ok, _motivo = decidi_chiusura_scheda_muse(
            main_visibile, 22, "abc123", 22, None,
            consenti_microfono_sconosciuto=True)
        assert ok
        pip_vecchia = {"hwnd": 11,
                       "titolo": "Avatar PiP attivo | Muse",
                       "larghezza": 360, "altezza": 360,
                       "rect": (1500, 600, 1860, 960),
                       "proprietario": 22,
                       "exstyle": WS_EX_TOPMOST | WS_EX_TOOLWINDOW}
        pip_nome = {"hwnd": 12,
                      "titolo": "Luna",
                          "larghezza": 320, "altezza": 220,
                          "rect": (1100, 700, 1420, 920),
                          "proprietario": 22,
                          "exstyle": WS_EX_TOPMOST}
        principale_v = {"hwnd": 22, "titolo": "Chat - Brave",
                        "larghezza": 1920, "altezza": 1040,
                        "rect": (0, 0, 1920, 1040),
                        "proprietario": 0, "exstyle": 0}
        assert scegli_finestre_pip_da_chiudere(
            [pip_vecchia, pip_nome, principale_v]) == [11, 12]
        assert scegli_finestre_pip_da_chiudere(
            [principale_v]) == []
        # v2.6 titolo finestrella "Luna": rinomina solo PiP
        # non ancora Luna, mai la principale.
        pip_muse_ai = dict(pip_vecchia, hwnd=14, titolo="Muse AI")
        assert scegli_pip_da_rinominare(
            [pip_muse_ai, pip_nome, principale_v],
            nome="Luna") == [14]
        assert scegli_pip_da_rinominare(
            [pip_nome, principale_v], nome="Luna") == []
        # v2.7: nome assistente dal marcatore estensione,
        # niente nome fisso; Document PiP grande topmost col
        # marcatore rinominata anche se classificata male;
        # principale salvata/nascosta mai rinominata.
        pip_nome = dict(pip_vecchia, hwnd=15,
                        titolo="Pippo | Avatar PiP attivo")
        assert nome_assistente_da_candidati(
            [pip_nome, principale_v]) == "Pippo"
        assert nome_assistente_da_candidati(
            [pip_vecchia, principale_v]) is None
        doc_grande_muse_ai = {"hwnd": 16, "titolo": "Muse AI",
                              "larghezza": 700, "altezza": 700,
                              "rect": (1100, 200, 1800, 900),
                              "proprietario": 0,
                              "exstyle": WS_EX_TOPMOST}
        assert scegli_pip_da_rinominare(
            [doc_grande_muse_ai, pip_nome, principale_v]) == [16, 15]
        principale_nascosta = dict(principale_v, salvata=True,
                                   nascosta=True,
                                   titolo="Muse AI",
                                   exstyle=WS_EX_TOPMOST)
        assert scegli_pip_da_rinominare(
            [principale_nascosta], nome="Pippo") == []
        # v2.8: titolo-link "muse.ai" sulla finestrella
        # (utente: Brave prende il link e lo mette nel titolo):
        # candidata alla rinomina/barra tolta; principale
        # salvata mai toccata. Stile senza barra: via solo
        # WS_CAPTION, bordo ridimensionabile resta.
        doc_link = dict(doc_grande_muse_ai, hwnd=17,
                        titolo="muse.ai")
        assert titolo_da_pip("muse.ai")
        assert titolo_da_pip("https://muse.ai/chat")
        assert not titolo_da_pip("Chat - Brave")
        assert scegli_pip_da_rinominare(
            [doc_link, pip_nome, principale_v]) == [17, 15]
        stile_test = WS_CAPTION | WS_THICKFRAME | 0x10000000
        assert stile_senza_barra_titolo(stile_test) == \
            WS_THICKFRAME | 0x10000000
        # Document PiP avatar v1.9 grande, titolo "Luna":
        # resta finestrella, mai finestra principale Brave.
        doc_pip_grande = {"hwnd": 13, "titolo": "Luna",
                          "larghezza": 700, "altezza": 700,
                          "rect": (1100, 200, 1800, 900),
                          "proprietario": 0,
                          "exstyle": WS_EX_TOPMOST}
        assert classifica_finestra_brave(doc_pip_grande) == "pip"
        assert scegli_finestre_pip_da_chiudere(
            [doc_pip_grande, principale_v]) == [13]
        assert scegli_brave_da_mostrare(
            [doc_pip_grande, principale_v]) == [22]
        # PiP proprio davanti al pulsante Avatar PiP (in basso
        # a destra): copre il punto di click; altrove no.
        assert pip_copre_punto([pip_vecchia], (1836, 950)) == [11]
        assert pip_copre_punto([pip_vecchia], (1836, 1044)) == []
        assert pip_copre_punto([principale_v], (900, 500)) == []
        assert pip_copre_punto([pip_vecchia], None) == []
        # Richiamo dalla barra (solo se riattivato in config):
        # conta la TRANSIZIONE di primo piano verso Brave
        # nascosto (hwnd 22 nascosto a t=100), con 15 secondi
        # di grazia e MAI durante la chiamata.
        nascosti = {22: 100.0}
        # Appena nascosto Brave e' ancora in primo piano: niente
        # rimbalzo indietro durante la chiamata.
        assert decidi_ripristino_brave_cliccato(
            22, 22, nascosti, 130.0) is None
        # Grazia lunga: l'assestamento PiP/browser puo' far
        # tornare il primo piano a Brave anche dopo 10 secondi
        # dal nascondimento: ignorato (prima con 3s scattava).
        assert decidi_ripristino_brave_cliccato(
            22, 99, nascosti, 101.0) is None
        assert decidi_ripristino_brave_cliccato(
            22, 99, nascosti, 110.0) is None
        assert decidi_ripristino_brave_cliccato(
            22, 99, nascosti, 114.9) is None
        # l'utente clicca l'icona Brave fuori chiamata, dopo la
        # grazia: primo piano da altra finestra (99) a Brave
        # nascosto (22) -> ripristina.
        assert decidi_ripristino_brave_cliccato(
            22, 99, nascosti, 130.0) == 22
        # Durante la chiamata MAI, anche dopo la grazia e anche
        # con la transizione perfetta: li' e' l'assestamento,
        # non un click, e Brave coprirebbe l'avatar.
        assert decidi_ripristino_brave_cliccato(
            22, 99, nascosti, 200.0,
            chiamata_in_corso=True) is None
        # Primo click minimizza (primo piano altrove), secondo
        # riattiva fuori schermo: transizione -> ripristina
        # (fuori chiamata, dopo la grazia).
        assert decidi_ripristino_brave_cliccato(
            99, 22, nascosti, 120.0) is None
        assert decidi_ripristino_brave_cliccato(
            22, 99, nascosti, 121.0) == 22
        # Altre finestre / nessun nascosto: niente.
        assert decidi_ripristino_brave_cliccato(
            99, 22, nascosti, 130.0) is None
        assert decidi_ripristino_brave_cliccato(
            22, 99, {}, 130.0) is None
        assert decidi_ripristino_brave_cliccato(
            0, 99, nascosti, 130.0) is None
        # Seconda conferma a fine chiamata: Brave torna solo se
        # il microfono resta libero ancora 6 secondi dalla fine
        # rilevata; se torna in uso era uno sfarfallio a meta'
        # chiamata e il ripristino si annulla.
        assert decidi_ripristino_fine_chiamata(
            None, 200.0, False) is None
        assert decidi_ripristino_fine_chiamata(
            100.0, 103.0, False) == "aspetta"
        assert decidi_ripristino_fine_chiamata(
            100.0, 106.0, False) == "ripristina"
        assert decidi_ripristino_fine_chiamata(
            100.0, 120.0, False) == "ripristina"
        assert decidi_ripristino_fine_chiamata(
            100.0, 103.0, True) == "annulla"
        assert decidi_ripristino_fine_chiamata(
            100.0, 120.0, True) == "annulla"
        # Rilevamento perso: nel dubbio non toccare Brave.
        assert decidi_ripristino_fine_chiamata(
            100.0, 120.0, None) == "aspetta"
        # Finestra da nascondere: sempre la principale di Brave,
        # mai la finestrella avatar PiP (piccola, stesso
        # processo, magari stesso titolo col marcatore).
        candidati = [(11, 360, 360), (22, 1920, 1040)]
        # Preferita = finestrella PiP (11): si nasconde Brave
        # principale (22), non l'avatar.
        assert scegli_finestra_da_nascondere(
            candidati, preferita=11) == 22
        # Preferita = principale: vince lei anche se ce n'e'
        # un'altra grande.
        assert scegli_finestra_da_nascondere(
            [(22, 1280, 800), (33, 1920, 1040)],
            preferita=22) == 22
        # Nessuna preferita: la piu' grande.
        assert scegli_finestra_da_nascondere(
            [(22, 1280, 800), (33, 1920, 1040)]) == 33
        # Solo finestrelle piccole: niente da nascondere.
        assert scegli_finestra_da_nascondere(
            [(11, 360, 360), (12, 400, 250)]) is None
        assert scegli_finestra_da_nascondere([]) is None
        # Pulsante "Mostra Brave": nascoste prima, altrimenti la
        # principale visibile piu' grande; Brave chiuso -> niente.
        assert scegli_brave_da_mostrare(
            [(11, False), (22, True), (33, True)]) == [22, 33]
        assert scegli_brave_da_mostrare([(11, False)]) == [11]
        assert scegli_brave_da_mostrare([]) == []
        # --- Principale vs finestrella PiP (bug segnalato 26/12/2026:
        # "quando clicco mostra Brave mi mostra l'avatar; lui
        # calcola questo avatar come Brave"). Stesso processo,
        # stesso titolo col marcatore, PiP sempre in primo piano
        # (in ordine di schermo viene PRIMA della principale).
        pip = {"hwnd": 11, "titolo": "Avatar PiP attivo | Muse - Brave",
               "larghezza": 360, "altezza": 360,
               "rect": (1500, 600, 1860, 960),
               "classe": "Chrome_WidgetWin_1", "proprietario": 22,
               "exstyle": WS_EX_TOPMOST | WS_EX_TOOLWINDOW}
        principale = {"hwnd": 22,
                      "titolo": "Avatar PiP attivo | Muse - Brave",
                      "larghezza": 1920, "altezza": 1040,
                      "rect": (1800, 1038, 3720, 2078),
                      "classe": "Chrome_WidgetWin_1",
                      "proprietario": 0, "exstyle": 0,
                      "salvata": True, "nascosta": True}
        assert classifica_finestra_brave(pip) == "pip"
        assert e_pip_definita(pip)
        assert classifica_finestra_brave(principale) == "principale"
        # Caso esatto dell'utente: PiP prima in elenco, principale
        # nascosta fuori schermo con handle salvato -> Mostra
        # Brave riporta la principale, mai l'avatar.
        assert scegli_brave_da_mostrare([pip, principale]) == [22]
        # Principale visibile (nascondimento non riuscito) e PiP
        # davanti: si porta davanti la principale, non la prima
        # finestra Brave in ordine di schermo.
        principale_visibile = dict(principale, salvata=False,
                                   nascosta=False,
                                   rect=(0, 0, 1920, 1040))
        assert scegli_brave_da_mostrare(
            [pip, principale_visibile]) == [22]
        # Solo finestrella avatar: niente da mostrare come Brave.
        assert scegli_brave_da_mostrare([pip]) == []
        # PiP ingrandita dall'utente oltre le dimensioni minime, con
        # proprietario/topmost: resta PiP, non diventa Brave.
        pip_grande = dict(pip, larghezza=900, altezza=700,
                          rect=(900, 200, 1800, 900))
        assert classifica_finestra_brave(pip_grande) == "pip"
        assert scegli_brave_da_mostrare(
            [pip_grande, principale]) == [22]
        assert scegli_finestra_da_nascondere(
            [pip_grande, principale_visibile],
            preferita=11) == 22
        # Principale ridotta di ripiego 480x320 fuori schermo e
        # salvata: piccola ma e' lei da riportare, non la PiP.
        principale_ridotta = dict(
            principale, larghezza=480, altezza=320,
            rect=(1800, 1038, 2280, 1358))
        assert classifica_finestra_brave(
            principale_ridotta) == "principale"
        assert scegli_brave_da_mostrare(
            [pip, principale_ridotta]) == [22]
        # Finestre nascoste per fine chiamata/avvio: solo la
        # principale, anche se la PiP fosse salvata per errore
        # da una versione precedente.
        pip_salvata = dict(pip, salvata=True, nascosta=True)
        assert scegli_finestre_brave_nascoste(
            [pip_salvata, principale]) == [22]
        assert scegli_finestre_brave_nascoste([pip]) == []
        # Marcatore: conferma anche dalla sola finestrella, ma
        # la finestra principale col marcatore e' un'altra.
        assert avatar_pip_confermato_da_candidati([pip])
        assert scegli_finestra_principale_marker(
            [pip, principale]) == 22
        assert scegli_finestra_principale_marker([pip]) is None
        # Nascondimento: preferita = finestrella col marcatore ->
        # si nasconde la principale; solo PiP -> niente.
        assert scegli_finestra_da_nascondere(
            [pip, principale_visibile], preferita=11) == 22
        assert scegli_finestra_da_nascondere(
            [pip], preferita=11) is None
        # Brave in finestra piccola senza segnali PiP, cliccata:
        # si puo' nascondere lei se non c'e' una principale.
        piccola_main = {"hwnd": 44, "titolo": "Muse - Brave",
                        "larghezza": 480, "altezza": 600,
                        "proprietario": 0, "exstyle": 0}
        assert scegli_finestra_da_nascondere(
            [piccola_main], preferita=44) == 44
        # Finestrella widget v2.2: posizione salvata fuori schermo
        # (monitor sparito) rientra; posizione valida resta uguale.
        assert posizione_finestra_valida(
            5000, -300, 220, 712, 1920, 1080) == (1700, 0, 220, 712)
        assert posizione_finestra_valida(
            1668, 368, 220, 712, 1920, 1080) == (1668, 368, 220, 712)
        assert posizione_finestra_valida(
            0, 0, 50, 50, 1920, 1080) == (0, 0, 200, 692)
        # v2.3: all'avvio sempre in alto a sinistra con margine,
        # qualunque dimensione ricordata.
        assert posizione_avvio_finestra(
            1920, 1080, 220, 430) == (12, 12, 220, 692)
        assert posizione_avvio_finestra(
            1920, 1080, 300, 500) == (12, 12, 300, 692)
        # --- v3.2 browser Chromium per tutti ---
        assert DEFAULT_CONFIG["browser"] == "auto"
        assert normalizza_browser("Google Chrome") == "chrome"
        assert normalizza_browser("Microsoft Edge") == "edge"
        assert normalizza_browser("sconosciuto") == "auto"
        cfg_br = dict(DEFAULT_CONFIG, click_x=123, click_y=456)
        assert applica_browser(cfg_br, "opera") == "opera"
        assert (cfg_br["click_x"], cfg_br["click_y"]) == (123, 456)
        assert nome_browser() == "Opera"
        esempi = {
            "brave": (r"C:\\Brave\\brave.exe", "Chat - Brave"),
            "chrome": (r"C:\\Chrome\\chrome.exe",
                       "Chat - Google Chrome"),
            "opera": (r"C:\\Opera\\opera.exe", "Chat - Opera"),
            "edge": (r"C:\\Edge\\msedge.exe",
                     "Chat - Microsoft Edge"),
            "vivaldi": (r"C:\\Vivaldi\\vivaldi.exe",
                        "Chat - Vivaldi"),
        }
        for bid, (exe, titolo) in esempi.items():
            assert browser_da_processo(exe) == bid
            assert browser_da_titolo(titolo) == bid
            assert e_finestra_browser(titolo, exe, bid)
            assert e_finestra_browser(titolo, exe, "auto")
            altri = [b for b in BROWSER_ORDINE if b != bid]
            assert not e_finestra_browser(titolo, exe, altri[0])
            assert microfono_browser_in_uso_da_voci(
                [("C:#" + exe.split("\\")[-1], 100, 0)], bid)
            assert not microfono_browser_in_uso_da_voci(
                [("C:#" + exe.split("\\")[-1], 100, 0)], altri[0])
        finestre_br = [(1, "Muse - Google Chrome",
                        esempi["chrome"][0]),
                       (2, "News - Opera", esempi["opera"][0])]
        assert rileva_browser(finestre_br) == ["chrome", "opera"]
        assert piano_apertura(finestre_br, "chrome") == \
            ("esistente", 1)
        assert piano_apertura(finestre_br, "opera") == \
            ("cerca_schede", [2])
        assert piano_apertura(finestre_br, "edge") == \
            ("apri_nuova", None)
        assert piano_apertura(finestre_br, "auto") == \
            ("esistente", 1)
        env_finto = {"ProgramFiles": r"C:\\Program Files",
                     "ProgramFiles(x86)": r"C:\\Program Files (x86)",
                     "LOCALAPPDATA": r"C:\\Users\\x\\AppData\\Local"}
        solo_chrome = lambda percorso: percorso.endswith("chrome.exe")
        assert trova_browser(dict(DEFAULT_CONFIG), "auto",
                             esiste=solo_chrome,
                             env=env_finto).endswith("chrome.exe")
        assert [b for b, _ in browser_installati(
            dict(DEFAULT_CONFIG), esiste=solo_chrome,
            env=env_finto)] == ["chrome"]
        assert trova_browser(dict(DEFAULT_CONFIG), "vivaldi",
                             esiste=solo_chrome,
                             env=env_finto) is None
        # Chi aggiorna resta su Brave: globale ripristinato.
        applica_browser(cfg_br, "brave")
        assert nome_browser() == "Brave"
        assert "tip_browser" in TESTI_UI["it"]
        assert "tip_browser" in TESTI_UI["en"]
        # --- v3.4 recupero scheda chiusa + pulsante rapido
        # + Reset ---
        brave_exe_v34 = r"C:\Brave\brave.exe"
        assert muse_presente(
            [(1, "Muse - Brave", brave_exe_v34)], browser="brave")
        assert muse_presente(
            [(1, "Muse\u00b7abc123 \u2014 Chat - Brave",
              brave_exe_v34)], browser="brave")
        assert muse_presente([], pulsante_visibile=True)
        assert not muse_presente(
            [(1, "Nuova scheda - Brave", brave_exe_v34)],
            browser="brave")
        assert not muse_presente([], browser="brave")
        # Dopo chiusura senza Muse: riapri URL; ricerca
        # inconcludente: ricontrolla; Muse presente ma
        # pulsante non trovato: ferma (taratura).
        assert decidi_recupero("esistente", False) == "riapri_url"
        assert decidi_recupero(
            "nuova", False, click_ok=False) == "riapri_url"
        assert decidi_recupero(
            "non_trovata", False) == "riprova_apertura"
        assert decidi_recupero("esistente", True) == "click"
        assert decidi_recupero(
            "esistente", True, click_ok=False) == "ferma"
        assert decidi_recupero(
            "nuova", True, click_ok=True) == "ferma"
        # Simulazione recupero: scheda chiusa a fine
        # chiamata, prossima attivazione non trova Muse,
        # riapre URL, pulsante compare e viene cliccato.
        _stato_rec = {"schede": ["Nuova scheda - Brave"],
                      "url_aperto": False, "click": False}
        def _finestre_rec():
            return [(1, _stato_rec["schede"][0], brave_exe_v34)]
        assert not muse_presente(_finestre_rec(), browser="brave")
        assert decidi_recupero("non_trovata", False) == \
            "riprova_apertura"
        _stato_rec["url_aperto"] = True
        _stato_rec["schede"] = ["Muse - Brave"]
        assert muse_presente(_finestre_rec(), browser="brave")
        _o = OrologioFinto()
        _controlli = {"n": 0}
        def _cerca_rapido():
            _controlli["n"] += 1
            return (100, 200) if _controlli["n"] >= 4 else None
        _tipo, _punto = decidi_click_pulsante(
            _cerca_rapido, lambda: True, True, 60,
            DEFAULT_CONFIG["controllo_pulsante_secondi"],
            fallback_coordinate_secondi=10, stabilita_secondi=1.0,
            adesso_fn=_o.adesso, dormi=_o.dormi)
        assert (_tipo, _punto) == ("immagine", (100, 200))
        assert _o.t <= 0.31, _o.t  # click appena visibile
        _stato_rec["click"] = True
        assert _stato_rec["url_aperto"] and _stato_rec["click"]
        # Titolo che cambia subito: attesa rapida, niente 0,5s.
        _o = OrologioFinto()
        _titoli = iter(["Vecchio - Brave", "Muse - Brave",
                        "Muse - Brave", "Muse - Brave"])
        assert _attendi_cambio_titolo(
            lambda: next(_titoli), "Vecchio - Brave", 0.25,
            _o.dormi) == "Muse - Brave"
        assert _o.t <= 0.11, _o.t
        # Reset: comando riavvio pulito e stato azzerato.
        assert comando_riavvio(
            "pythonw.exe", "muse_wake_word.py",
            ["--selftest"]) == ["pythonw.exe",
                                "muse_wake_word.py"]
        _s_reset = StatoChiamata(cfg)
        _s_reset.attivato(10)
        _s_reset.aggiorna(True, 11)
        assert _s_reset.stato == "chiamata"
        _s_reset.reset()
        assert _s_reset.stato == "ascolto"
        assert _s_reset.libero_da is None
        assert "tip_reset" in TESTI_UI["it"]
        assert "tip_reset" in TESTI_UI["en"]
        assert TESTI_UI["it"]["reset"].endswith("Reset")
        assert VERSIONE == "3.5"
        # Tray: nascosto solo a setup completo su Windows.
        _cfg_tray = dict(DEFAULT_CONFIG, lingua="it",
                         nome_assistente="Pippo", parola="pippo",
                         click_x=100, click_y=200)
        assert deve_partire_nascosto(_cfg_tray, True, "win32")
        assert not deve_partire_nascosto(_cfg_tray, False, "win32")
        assert not deve_partire_nascosto(_cfg_tray, True, "linux")
        assert not deve_partire_nascosto(
            dict(_cfg_tray, click_x=None), True, "win32")
        assert not deve_partire_nascosto(
            dict(DEFAULT_CONFIG), True, "win32")
        assert not deve_partire_nascosto(
            dict(_cfg_tray, nascondi_in_tray=False), True, "win32")
        _voci = voci_menu_tray("it", False, False, "Brave")
        assert _voci["pannello"] == "Apri pannello"
        assert "Pausa" in _voci["pausa"]
        assert "Reset" in _voci["reset"]
        assert "Brave" in _voci["mostra"]
        assert "Chiudi" in _voci["chiudi"]
        _voci_en = voci_menu_tray("en", True, True, "Chrome")
        assert _voci_en["pannello"] == "Close panel"
        assert "Resume" in _voci_en["pausa"]
        assert "tip_tray" in TESTI_UI["it"]
        assert "tip_tray" in TESTI_UI["en"]
        print("selftest OK")
        return
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()

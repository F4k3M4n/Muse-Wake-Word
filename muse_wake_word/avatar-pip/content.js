// Avatar PiP v2.8 — pulsante in pagina che forza il picture-in-picture
// sull'avatar video della chiamata Muse, anche se il sito lo disabilita.
// Il pulsante ha posizione e dimensioni FISSE (140x44, 14px dal bordo
// destro e dal basso): il programma wake word lo clicca da solo appena
// la chiamata si apre (Brave gia' aperto o aperto dal programma) e poi
// minimizza Brave. Quando la finestrella e' aperta, il titolo della
// scheda diventa "Avatar PiP attivo | Muse": e' il segnale con cui il
// programma sa che puo' nascondere Brave. A finestrella chiusa il
// titolo torna quello di prima.
//
// IMPORTANTE (bug "il video non si muove", l'utente 26/12/2026): Brave
// NON va minimizzato con la finestrella aperta, o la pagina diventa
// nascosta, il rendering si ferma e l'avatar resta congelato. Il
// programma wake word sposta Brave quasi tutto fuori schermo in
// basso a destra, lasciando visibile solo un pezzettino 120x2
// pixel sopra la barra delle applicazioni: la pagina resta
// visibile, l'avatar si muove e sul desktop resta solo la
// finestrella. A mano: lascia Brave aperto dietro la finestrella,
// non minimizzarlo.
//
// ATTESA FOTOGRAMMI VERI (prova sul campo 26/12/2026: "deve cliccare
// Avatar PiP dopo qualche secondo perche' il video non si ricarica
// quello giusto, si vede solo un frame"): prima di aprire la
// finestrella l'estensione aspetta che il video stia davvero
// producendo fotogrammi nuovi (currentTime che avanza). Se entro
// ~3 secondi non si muove, NON apre niente e non mette il marcatore
// nel titolo: il programma wake word riprova il click dopo pochi
// secondi (e in piu' aspetta 5 secondi prima del primo click).
// L'attesa resta sotto i ~5 secondi dell'attivazione utente, cosi'
// il click vale ancora come gesto per il picture-in-picture.
//
// MARCATORE TITOLO ROBUSTO (bug segnalato 26/12/2026 pomeriggio: Avatar
// PiP funzionava ma Brave restava visibile, il programma non
// nascondeva il browser): il segnale "Avatar PiP attivo" nel
// titolo poteva perdersi se l'app riscriveva il titolo o se il
// controllo "finestrella aperta" falliva. Ora l'estensione tiene
// uno stato proprio (pipAttivo), riapplica il marcatore ogni
// 250ms e subito quando l'app cambia il titolo (MutationObserver).
// In piu' il programma wake word, se la conferma non arriva ma la
// chiamata e' in corso, nasconde Brave comunque dopo qualche
// secondo dal click.
//
// NUVOLETTA ATTIVITA' (v1.9, corretta in v2.0, v2.1 e v2.2 su
// prove sul campo 26/12/2026): la seconda finestrella "assistente al lavoro"
// (v1.5-v1.8) non funzionava e viene rimossa del tutto:
// niente pulsante, niente secondo click del programma,
// niente marcatore "+ lavoro". Al suo posto, sulla
// finestrella dell'avatar compare una nuvoletta SOLO mentre
// l'assistente lavora davvero, con lo stato di attivita' che la
// pagina Muse mostra in quel momento (es. "Verificando
// l'assistente 2.5"): mai messaggi di chat, mai risposte, niente
// a riposo e niente "Fatto". In v1.9 la nuvoletta mostrava
// anche righe di chat e compariva a riposo (testo della
// conversazione letto come stato): in v2.0 si leggono solo
// gli indicatori di attivita' della pagina (zone di stato,
// aria-busy, spinner, testi brevi di attivita'). Sopra la
// PiP CLASSICA del video una
// nuvoletta non e' possibile: quella finestra la disegna
// Brave e contiene solo il video, senza DOM da modificare
// (e il suo titolo lo decide Brave: "Muse AI", non
// cambiabile). Quindi l'avatar va in Document PiP: stessa
// finestrella sempre in primo piano, titolo col nome assistente,
// avatar specchiato con captureStream (l'elemento originale
// resta nella pagina, non viene spostato) e nuvoletta
// sopra. Se Document PiP o lo specchio non funzionano
// (niente fotogrammi), ripiego automatico alla PiP classica
// v1.4/v1.8: avatar come prima, senza nuvoletta e col
// titolo deciso da Brave. L'avatar non si rompe mai per la
// nuvoletta.
//
// CHIUSURA A FINE CHIAMATA (v1.8, bug segnalato 26/12/2026: chiusa
// la chiamata senza toccare il mouse, la finestrella PiP
// restava aperta e alla chiamata dopo era proprio davanti al
// pulsante Avatar PiP, cosi' il programma non riusciva a
// cliccarlo): l'estensione sorveglia la pagina mentre la PiP
// e' aperta e chiude avatar + finestrella "al lavoro" quando
// la chiamata finisce (elemento avatar rimosso dalla pagina,
// video terminato, oppure comandi di chiamata visti prima e
// poi spariti per alcuni secondi). In piu' il programma wake
// word chiude la finestrella a fine chiamata confermata
// dal microfono Brave libero e, come difesa, chiude/sposta
// una PiP vecchia rimasta aperta prima dei click della
// chiamata dopo: due strade, stessa chiusura.
(function () {
  "use strict";
  if (window.__avatarMusePip) return;
  window.__avatarMusePip = true;

  // v2.8: nuvoletta SOLO col testo di attivita' vero scritto
  // nella pagina Muse (prova reale 26/12/2026): se la pagina
  // non dice che sta lavorando, nella finestrella non compare
  // niente, niente testo generico/inventato tipo "Sta
  // lavorando...". Riconosce anche "Sto facendo..." e testi
  // di stato/aria-label, cerca tra gli ultimi elementi della
  // pagina (l'attivita' corrente e' in fondo alla chat).
  // Marcatore scheda riagganciato se la pagina sostituisce
  // l'elemento <title>, cosi' le schede doppie si beccano
  // sempre. Schede doppie chiuse/verificate dal programma.
  // v2.7: browser Chromium per tutti (Brave, Chrome, Opera,
  // Edge, Vivaldi): manifest MV3 compatibile, stessa logica;
  // installala nel browser scelto nella finestrella wake word.
  // v2.6: firma dev by F4k3M4n, nomi interni con Muse,
// nessun nome assistente preimpostato (letto dalla pagina).
// Versione visibile sul pulsante (richiesta dell'utente 26/12/2026:
  // sapere sempre che versione e', cosi' se una funzione si perde
  // si capisce in che versione c'era). Solo testo: posizione e
  // dimensioni fisse del pulsante non cambiano, il click automatico
  // del programma wake word resta identico. Storico in LEGGIMI.txt.
  var VERSIONE = "2.8";
  // Marcatore scheda Muse con codice unico per scheda
  // (richiesta dell'utente 26/12/2026: se ci sono altre schede Muse
  // aperte, il programma le chiude tutte e ne tiene una sola).
  // Il programma wake word gira le schede leggendo i titoli:
  // senza codice unico, due schede Muse con lo stesso titolo
  // sono indistinguibili e non si sa quale tenere. Col prefisso
  // "Muse·xxxxxx — " ogni scheda Muse e' riconoscibile con
  // certezza (l'estensione gira solo su muse.ai) e quella da
  // tenere e' quella attiva/con la chiamata. Le schede non-Muse
  // non hanno il prefisso e non vengono mai chiuse.
  var ID_SCHEDA = (Math.random().toString(36).slice(2, 8) +
    "000000").slice(0, 6);
  var PREFISSO_SCHEDA = "Muse\u00b7" + ID_SCHEDA + " \u2014 ";
  var titoloPipInPreparazione = false;
  function segnaSchedaMuse() {
    if (pipAttivo) return; // in PiP il titolo e' il marcatore avatar
    if (titoloPipInPreparazione) return; // titolo = nome, pre-apertura
    // Marcatore rimasto da una PiP gia' chiusa: senza codice
    // scheda il programma non chiude le schede Muse doppie
    // (bug segnalato 26/12/2026 con v1.9/v2.5). Rimetti subito il
    // prefisso col codice unico.
    if (/^(Avatar PiP attivo \| Muse|.+ \| Avatar PiP attivo)$/
          .test(document.title))
      document.title = "Muse";
    if (document.title.indexOf(PREFISSO_SCHEDA) !== 0) {
      document.title = PREFISSO_SCHEDA + document.title.replace(
        /^Muse[\u00b7.\-][a-z0-9]{4,8}\s*[\u2014\-|]\s*/i, "");
    }
  }
  var TESTO_PULSANTE = "Avatar PiP v" + VERSIONE;
  // Interfaccia italiano/inglese (v2.5, progetto per tutti):
  // lingua dalla pagina/browser, italiano se "it", altrimenti
  // inglese. Posizione/dimensioni pulsante invariati.
  var LINGUA = /^it/i.test(
    (document.documentElement && document.documentElement.lang) ||
    navigator.language || "") ? "it" : "en";
  var TESTI = LINGUA === "it" ? {
    aspetto: "Aspetto l'avatar\u2026",
    nonTrovato: "Avatar non trovato",
    nonPronto: "Avatar non pronto, riprovo\u2026",
    apro: "Apro finestrella\u2026",
    nonRiuscito: "Non riuscito: ",
    titolo: "Avatar PiP v" + VERSIONE +
      ": metti solo l'avatar in una finestrella sul desktop"
  } : {
    aspetto: "Waiting for the avatar\u2026",
    nonTrovato: "Avatar not found",
    nonPronto: "Avatar not ready, retrying\u2026",
    apro: "Opening window\u2026",
    nonRiuscito: "Failed: ",
    titolo: "Avatar PiP v" + VERSIONE +
      ": put only the avatar in a small desktop window"
  };

  // Nome dell'assistente letto dalla pagina (richiesta di
  // l'utente 26/12/2026: il titolo della finestrella deve essere
  // il nome scritto sopra nella pagina Muse, cosi' se
  // un'altra persona lo ha chiamato in un altro modo prende
  // quel nome; niente nome fisso nel codice, "il nome scelto" solo
  // come ripiego se il nome non si trova).
  var nomeAssistenteCache = "";
  var NOMI_NON_ASSISTENTE = /^(muse|muse ai|chat|nuova chat|new chat|chiamata|call|avatar pip.*|impostazioni|settings|home|menu|cerca|search)$/i;
  function nomePulito(t) {
    t = (t || "").replace(/\s+/g, " ").trim();
    if (t.length < 2 || t.length > 40) return "";
    if (NOMI_NON_ASSISTENTE.test(t)) return "";
    if (/[.!?;:]/.test(t)) return "";
    if (t.split(" ").length > 4) return "";
    return t;
  }
  function leggiNomeAssistente() {
    try {
      // 1) Nome mostrato in alto nella pagina: intestazioni
      // e elementi in header/nav nella fascia superiore.
      var candidati = [];
      document.querySelectorAll(
        "header h1, header h2, header [class*=name i], " +
        "header [class*=title i], nav h1, nav h2, " +
        "[role=banner] h1, [role=banner] h2, h1")
        .forEach(function (el) {
          if (el.id === "avatar-muse-pip-btn") return;
          var r = el.getBoundingClientRect();
          if (r.width === 0 || r.height === 0 || r.top > 220)
            return;
          var t = nomePulito(el.innerText || el.textContent);
          if (t) candidati.push({ nome: t, top: r.top,
            area: r.width * r.height });
        });
      if (candidati.length) {
        candidati.sort(function (a, b) {
          return a.top - b.top || b.area - a.area; });
        nomeAssistenteCache = candidati[0].nome;
        return nomeAssistenteCache;
      }
      // 2) Titolo scheda tipo "Chat \u2014 l'assistente" o
      // "l'assistente | Muse": prendi la parte che non e' Muse.
      var titolo = document.title
        .replace(/^Muse[\u00b7.\-][a-z0-9]{4,8}\s*[\u2014\-|]\s*/i, "")
        .replace(/\s*\|\s*Avatar PiP attivo.*$/i, "")
        .replace(/^Avatar PiP attivo\s*\|\s*/i, "");
      var parti = titolo.split(/\s*[\u2014\-|]\s*/);
      for (var i = 0; i < parti.length; i++) {
        var t2 = nomePulito(parti[i]);
        if (t2 && !/^(chat|conversazione|conversation)$/i.test(t2)) {
          nomeAssistenteCache = t2;
          return t2;
        }
      }
    } catch (e) {}
    return nomeAssistenteCache || "Muse"; // solo ripiego
  }
  // La scritta visibile nella barra della PiP classica la
  // disegna Brave dai metadati media della pagina (titolo
  // "Muse AI" impostato dal sito): SetWindowText del
  // programma cambia solo il titolo Windows, non quella
  // scritta. Qui mettiamo il nome assistente nei metadati
  // media prima di aprire la PiP e lo riapplichiamo finche'
  // la finestrella e' aperta, se il sito lo riscrive.
  function applicaNomeMedia() {
    try {
      if (!("mediaSession" in navigator) ||
          typeof MediaMetadata === "undefined") return;
      var nome = leggiNomeAssistente();
      var attuale = navigator.mediaSession.metadata;
      if (!attuale || attuale.title !== nome) {
        navigator.mediaSession.metadata = new MediaMetadata({
          title: nome, artist: "", album: "" });
      }
    } catch (e) {}
  }

  // Titolo VERO della finestrella (chiarimento dell'utente
  // 26/12/2026: il nome NON come etichetta dentro la
  // finestrella, ma nel titolo dove Brave mette link/
  // origine "Muse AI"/muse.ai). Brave prende quel titolo
  // da document.title e dai metadati media della pagina
  // AL MOMENTO dell'apertura: prima era il titolo scheda
  // col prefisso codice, quindi usciva Muse AI/link. Qui,
  // subito prima di aprire (Document PiP o classica),
  // titolo pagina e metadati diventano il nome assistente
  // letto in alto nella pagina; il marcatore per il
  // programma si mette solo DOPO l'apertura. Niente
  // etichetta col nome dentro la finestrella.
  function preparaTitoloPip() {
    var nome = leggiNomeAssistente();
    titoloPipInPreparazione = true;
    try { document.title = nome; } catch (e) {}
    applicaNomeMedia();
    return nome;
  }

  function trovaAvatar() {
    var candidati = Array.from(document.querySelectorAll("video, canvas"));
    var visibili = candidati.filter(function (el) {
      var r = el.getBoundingClientRect();
      var s = getComputedStyle(el);
      return r.width >= 60 && r.height >= 60 && s.display !== "none" && s.visibility !== "hidden";
    });
    visibili.sort(function (a, b) {
      var ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      return rb.width * rb.height - ra.width * ra.height;
    });
    // Preferisci un <video> in riproduzione; altrimenti l'elemento piu' grande.
    var video = visibili.find(function (el) {
      return el.tagName === "VIDEO" && el.readyState >= 2;
    });
    return video || visibili[0] || null;
  }

  function sblocca(el) {
    if (el.tagName === "VIDEO") {
      el.removeAttribute("disablepictureinpicture");
      try { el.disablePictureInPicture = false; } catch (e) {}
    }
  }

  function dormi(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  // True se l'avatar sta davvero producendo fotogrammi nuovi.
  // Video: currentTime deve avanzare (un frame fermo o il video
  // "non ancora quello giusto" non avanza). Canvas: confronto dei
  // pixel; se il canvas WebGL restituisce tutto nero (niente
  // preserveDrawingBuffer) non si puo' giudicare e si lascia
  // passare dopo una breve attesa, per non bloccare tutto.
  async function aspettaAvatarVivo(el, timeoutMs) {
    var inizio = Date.now();
    if (el.tagName === "VIDEO") {
      if (el.paused) el.play().catch(function () {});
      var t0 = el.currentTime;
      while (Date.now() - inizio < timeoutMs) {
        await dormi(120);
        if (!el.isConnected) return false; // elemento sostituito
        if (el.paused) el.play().catch(function () {});
        if (el.readyState >= 2 && el.currentTime - t0 >= 0.15) return true;
        // currentTime ripartito da zero (nuovo flusso): riconta.
        if (el.currentTime < t0) t0 = el.currentTime;
      }
      return false;
    }
    // Canvas.
    var copia = document.createElement("canvas");
    copia.width = 24; copia.height = 24;
    var ctx = copia.getContext("2d", { willReadFrequently: true });
    var precedente = null, giudicabile = false;
    while (Date.now() - inizio < timeoutMs) {
      try {
        ctx.drawImage(el, 0, 0, 24, 24);
        var dati = ctx.getImageData(0, 0, 24, 24).data;
        var somma = 0;
        for (var i = 0; i < dati.length; i += 16) somma += dati[i] + dati[i + 1] + dati[i + 2];
        if (somma > 0) {
          giudicabile = true;
          if (precedente !== null && somma !== precedente) return true;
          precedente = somma;
        }
      } catch (e) { break; } // canvas non leggibile: lascia passare
      await dormi(150);
      if (!el.isConnected) return false;
      // Non giudicabile (tutto nero) da ~1 secondo: lascia passare.
      if (!giudicabile && Date.now() - inizio > 1000) return true;
    }
    // Canvas giudicabile ma fermo, o timeout: lascia passare lo
    // stesso (un avatar fermo da idle non deve bloccare tutto);
    // per il video invece il controllo sopra e' affidabile.
    return true;
  }

  async function pipClassico(el) {
    sblocca(el);
    if (document.pictureInPictureElement) {
      await document.exitPictureInPicture();
      return true;
    }
    await el.requestPictureInPicture();
    return true;
  }

  // Document PiP: finestrella avatar con titolo "il nome scelto" e
  // nuvoletta "sta lavorando" sopra l'avatar (v1.9). L'avatar
  // viene specchiato con captureStream: l'elemento originale
  // resta nella pagina e la chiamata non viene toccata. Se lo
  // specchio non produce fotogrammi veri, lancia un errore e
  // il chiamante ripiega sulla PiP classica.
  async function pipDocumento(el) {
    if (!("documentPictureInPicture" in window))
      throw new Error("Document PiP non supportato");
    if (!el.captureStream)
      throw new Error("captureStream non disponibile");
    var r = el.getBoundingClientRect();
    preparaTitoloPip();
    var win = await documentPictureInPicture.requestWindow({
      width: Math.max(220, Math.round(r.width)),
      height: Math.max(220, Math.round(r.height))
    });
    try {
      var doc = win.document;
      // Titolo della finestrella: "il nome scelto" (richiesta dell'utente).
      // In v1.9 restava "Muse AI": Brave puo' riscrivere il
      // titolo della Document PiP, quindi lo impostiamo con un
      // elemento <title> esplicito e lo riapplichiamo a ogni
      // giro del timer qui sotto. In piu' il programma wake
      // word v2.6 rinomina la finestrella da Windows
      // (SetWindowText) e la tiene rinominata durante la
      // chiamata, anche se ricade nella PiP classica.
      impostaTitoloPip(win);
      doc.body.style.cssText =
        "margin:0;background:#000;overflow:hidden;height:100vh";
      var contenitore = doc.createElement("div");
      contenitore.style.cssText =
        "position:relative;width:100%;height:100%;background:#000";
      var v = doc.createElement("video");
      v.autoplay = true; v.muted = true; v.playsInline = true;
      v.style.cssText = "position:absolute;inset:0;width:100%;" +
        "height:100%;object-fit:contain;background:#000";
      v.srcObject = el.captureStream(30);
      contenitore.appendChild(v);
      // NIENTE etichetta col nome dentro la finestrella
      // (l'utente 26/12/2026): il nome va nel titolo vero.
      // NIENTE controlli a comparsa (l'utente 26/12/2026, dopo
      // v2.3): i pulsanti chiusura/microfono/fine chiamata
      // al passaggio del mouse non gli servono, ci sono gia'
      // nel pannello Brave. Finestrella pulita: solo avatar
      // e nuvoletta attivita'.
      // Senza barra del titolo la finestrella si trascina
      // dall'avatar stesso.
      contenitore.addEventListener("pointerdown", function (ev) {
        var x0 = ev.screenX, y0 = ev.screenY;
        var wx = win.screenX, wy = win.screenY;
        function muovi(e2) {
          try {
            win.moveTo(wx + e2.screenX - x0,
                       wy + e2.screenY - y0);
          } catch (e3) {}
        }
        function fine() {
          doc.removeEventListener("pointermove", muovi);
          doc.removeEventListener("pointerup", fine);
        }
        doc.addEventListener("pointermove", muovi);
        doc.addEventListener("pointerup", fine);
      });
      // Nuvoletta sopra l'avatar: visibile solo mentre l'assistente
      // lavora (piu' un breve "Fatto" alla fine).
      var stile = doc.createElement("style");
      stile.textContent =
        "#nuvoletta{position:absolute;left:12px;right:12px;" +
        "bottom:16px;background:rgba(255,255,255,.96);color:#111;" +
        "border-radius:16px;padding:9px 12px;" +
        "font:600 14px/1.35 sans-serif;box-shadow:0 4px 18px " +
        "rgba(0,0,0,.45);display:none;pointer-events:none}" +
        "#nuvoletta::after{content:'';position:absolute;left:34px;" +
        "bottom:-8px;border:9px solid transparent;" +
        "border-top-color:rgba(255,255,255,.96);border-bottom:0}" +
        "#nuvoletta{word-break:break-word}";
      doc.head.appendChild(stile);
      var nuvoletta = doc.createElement("div");
      nuvoletta.id = "nuvoletta";
      contenitore.appendChild(nuvoletta);
      doc.body.appendChild(contenitore);
      await v.play().catch(function () {});
      // Verifica fotogrammi veri dello specchio: se resta nero
      // o fermo, chiudi e lascia ripiegare sulla PiP classica.
      var inizio = Date.now(), fotogrammi = false;
      var tela = doc.createElement("canvas");
      tela.width = 24; tela.height = 24;
      var ctx = tela.getContext("2d", { willReadFrequently: true });
      while (Date.now() - inizio < 800) {
        if (win.closed) throw new Error("Document PiP chiusa");
        if (v.readyState >= 2 && v.videoWidth > 0) {
          try {
            ctx.drawImage(v, 0, 0, 24, 24);
            var dati = ctx.getImageData(0, 0, 24, 24).data;
            var somma = 0;
            for (var i = 0; i < dati.length; i += 16)
              somma += dati[i] + dati[i + 1] + dati[i + 2];
            if (somma > 0) { fotogrammi = true; break; }
          } catch (e) {
            // Canvas non leggibile: fidati di readyState/dimensioni.
            fotogrammi = true; break;
          }
        }
        await dormi(100);
      }
      if (!fotogrammi)
        throw new Error("specchio avatar senza fotogrammi");
      // Tieni vivo lo specchio e aggiorna la nuvoletta con
      // lo stato di attivita' corrente della pagina: visibile
      // solo mentre l'assistente lavora davvero, con cosa sta
      // facendo (es. "Verificando programma 2.5"). Niente
      // messaggi di chat, niente a riposo, niente "Fatto":
      // senza segnale di lavoro vero la nuvoletta non
      // compare proprio, e quando l'attivita' finisce
      // sparisce del tutto entro un secondo.
      var ultimoTestoVeroAlle = 0;
      var aggiornaNuvoletta = function () {
        try {
          impostaTitoloPip(win);
          var s = leggiAttivita();
          if (s.testo) {
            // Solo testo di attivita' VERO scritto nella
            // pagina Muse (v2.8): mai testo generico o
            // inventato dall'estensione.
            ultimoTestoVeroAlle = Date.now();
            nuvoletta.textContent = "\uD83D\uDCAD " + s.testo;
            nuvoletta.style.display = "block";
          } else if (s.segnale && ultimoTestoVeroAlle &&
              Date.now() - ultimoTestoVeroAlle <= 6000) {
            // Lavoro vero ancora in corso (spinner/aria-busy/
            // stop) ma testo momentaneamente assente tra un
            // passo e l'altro: tieni l'ultimo testo vero
            // letto dalla pagina, massimo 6 secondi, cosi'
            // non sfarfalla a meta' lavoro.
          } else {
            // La pagina non dice che sta lavorando: niente
            // nuvoletta, sparisce subito.
            ultimoTestoVeroAlle = 0;
            nuvoletta.style.display = "none";
            nuvoletta.textContent = "";
          }
        } catch (e) {}
      };
      aggiornaNuvoletta();
      var timer = setInterval(function () {
        if (win.closed) { clearInterval(timer); return; }
        if (v.paused) v.play().catch(function () {});
        aggiornaNuvoletta();
      }, 500);
      win.addEventListener("pagehide", function () {
        clearInterval(timer);
        segnaChiuso();
      });
      return win;
    } catch (e) {
      try { if (!win.closed) win.close(); } catch (e2) {}
      throw e;
    }
  }

  // Marcatore nel titolo scheda: il programma wake word lo aspetta
  // per sapere che la finestrella e' aperta e minimizzare Brave.
  var titoloOriginale = null;
  var finestraDocPip = null;
  // Stato proprio: vero dall'apertura riuscita alla chiusura,
  // senza dipendere solo da pictureInPictureElement/finestra.
  var pipAttivo = false;
  // Marcatore col nome assistente in testa: il programma
  // wake word lo legge da qui per rinominare la finestrella
  // da Windows con lo stesso nome (niente nome fisso).
  function marcatorePip() {
    return leggiNomeAssistente() + " | Avatar PiP attivo";
  }

  function segnaAttivo() {
    titoloPipInPreparazione = false;
    pipAttivo = true;
    applicaNomeMedia();
    var marcatore = marcatorePip();
    if (document.title !== marcatore) {
      if (titoloOriginale === null ||
          /Avatar PiP attivo/.test(titoloOriginale || ""))
        titoloOriginale = /Avatar PiP attivo/.test(document.title)
          ? titoloOriginale : document.title;
      document.title = marcatore;
    }
  }

  function segnaChiuso() {
    titoloPipInPreparazione = false;
    pipAttivo = false;
    if (titoloOriginale !== null) {
      document.title = titoloOriginale;
      titoloOriginale = null;
    }
    finestraDocPip = null;
    elementoFrontale = null;
    segnaSchedaMuse();
  }

  function pipAperto() {
    return pipAttivo || !!document.pictureInPictureElement ||
      (finestraDocPip && !finestraDocPip.closed);
  }

  document.addEventListener("leavepictureinpicture", segnaChiuso);

  // ---- Stato di attivita' per la nuvoletta (v2.1) ----
  // Legge SOLO gli indicatori di attivita' della pagina Muse:
  // zone di stato, aria-busy, spinner, pulsante stop
  // generazione e testi brevi di attivita' (es. "Verificando
  // l'assistente 2.5", l'esempio segnalato). MAI messaggi di chat o
  // risposte: in v1.9 le ultime righe della conversazione
  // finivano nella nuvoletta e frasi vecchie tipo "sto
  // cercando" la facevano comparire a riposo (prova sul campo
  // 26/12/2026). Struttura pagina non garantita: euristiche
  // strette, mai errori che blocchino l'avatar.
  var elementoFrontale = null;

  function impostaTitoloPip(win) {
    // Titolo Document PiP = nome assistente letto dalla
    // pagina, nel titolo vero della finestra: NIENTE
    // etichetta dentro la finestrella (l'utente 26/12/2026).
    // La barra nativa Brave puo' comunque mostrare
    // origine/link al posto del titolo (anti-spoofing):
    // per questo il programma wake word toglie la barra
    // del titolo da Windows e lascia la finestrella
    // pulita: solo avatar e nuvoletta, niente controlli
    // a comparsa (rimossi in v2.4 su richiesta dell'utente).
    try {
      var nome = leggiNomeAssistente();
      var doc = win.document;
      var t = doc.querySelector("title");
      if (!t) {
        t = doc.createElement("title");
        (doc.head || doc.documentElement).appendChild(t);
      }
      if (t.textContent !== nome) t.textContent = nome;
      if (doc.title !== nome) doc.title = nome;
    } catch (e) {}
  }

  function visibile(el) {
    if (!el || !el.getBoundingClientRect) return false;
    var r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return false;
    var s = getComputedStyle(el);
    return s.display !== "none" && s.visibility !== "hidden" &&
      s.opacity !== "0";
  }

  function testoVisibile(el) {
    if (!visibile(el)) return "";
    return (el.innerText || el.textContent || "").trim();
  }

  // Testo breve da stato di attivita': una riga sola, corta.
  // Un messaggio di chat o una risposta sono lunghi o su piu'
  // righe e vengono scartati qui.
  function testoBreve(el) {
    var t = testoVisibile(el);
    if (!t) return "";
    if (t.split("\n").filter(function (r) {
          return r.trim(); }).length > 2) return "";
    t = t.replace(/\s+/g, " ").trim();
    if (t.length < 3 || t.length > 90) return "";
    return t;
  }

  // Stato di attivita' vero: il testo deve INIZIARE con un
  // gerundio di attivita', italiano o inglese (es.
  // "Verificando programma 2.5", "Cercando..."). Una frase di
  // chat o un testo meta che contiene solo da qualche parte
  // parole tipo "attivita' in corso" NON combacia piu'
  // (v2.1, prova sul campo: "Rifocalizzo la nuvoletta per
  // mostrare l'attivita' in corso" compariva nella
  // nuvoletta anche senza lavoro vero).
  var RE_ATTIVITA = /^[^A-Za-zÀ-ÿ]{0,3}((sto|sta|stiamo) |i'?m |i am )?(facendo|lavorando|verificando|controllando|cercando|leggendo|scrivendo|creando|modificando|aggiornando|analizzando|elaborando|pensando|eseguendo|caricando|scaricando|installando|testando|correggendo|preparando|generando|compilando|salvando|inviando|applicando|riparando|sistemando|working|thinking|searching|checking|verifying|reading|writing|editing|creating|updating|running|loading|analy[sz]ing|preparing|generating|installing|testing|fixing|building|fetching|browsing)\b/i;

  // Testi meta/interni mai da mostrare: parlano della
  // nuvoletta/finestrella stessa o sono frasi generiche,
  // non lo stato di attivita' corrente.
  var RE_META = /(nuvoletta|rifocalizz|picture[- ]in[- ]picture|finestrella|avatar pip|mostrare l'attivit|thought bubble)/i;
  // Nelle zone di stato della pagina valgono anche testi
  // veri senza gerundio iniziale, es. "Ricerca in corso",
  // "Verifica in corso", "Attivita': controllo file".
  var RE_ATTIVITA_STATO = /(in corso|in progress|attivit[aà]\s*:|activity\s*:|working on|sto facendo|sta facendo)/i;

  var SEL_SPINNER = '[class*="spinner" i], [class*="animate-spin" i], ' +
    '[class*="loading" i], [role="progressbar"]';

  function haSpinnerVicino(el) {
    var nodo = el;
    for (var i = 0; i < 4 && nodo; i++) {
      try {
        if (nodo.querySelector && nodo.querySelector(SEL_SPINNER))
          return true;
        var s = getComputedStyle(nodo);
        if (s.animationName && s.animationName !== "none")
          return true;
      } catch (e) {}
      nodo = nodo.parentElement;
    }
    return false;
  }

  // Segnale strutturale "sta lavorando davvero": aria-busy,
  // progressbar/spinner visibile, o pulsante stop generazione.
  // Stretto di proposito: un generico pulsante "stop/annulla"
  // dei comandi chiamata non conta (in v1.9 la nuvoletta
  // restava anche a riposo).
  function segnaleLavoro() {
    try {
      var busy = document.querySelectorAll('[aria-busy="true"]');
      for (var i = 0; i < busy.length; i++)
        if (visibile(busy[i])) return "aria-busy";
      var spin = document.querySelectorAll(SEL_SPINNER);
      for (var j = 0; j < spin.length; j++)
        if (visibile(spin[j])) return "spinner";
      var bottoni = document.querySelectorAll(
        "button[aria-label], button[title]");
      for (var k = 0; k < bottoni.length; k++) {
        var etichetta = ((bottoni[k].getAttribute("aria-label") ||
          bottoni[k].getAttribute("title") || "")).trim();
        if (/^(stop|interrompi|ferma|annulla)(\s+(generazione|risposta|generating|response|attivit[aà]))?$/i
              .test(etichetta) ||
            /(stop generating|interrompi generazione|stop response)/i
              .test(etichetta)) {
          if (visibile(bottoni[k])) return "pulsante stop";
        }
      }
    } catch (e) {}
    return "";
  }

  // Stato di attivita' corrente: {occupato, testo}. testo e'
  // cosa sta facendo adesso secondo la pagina (es.
  // "Verificando programma 2.5", "Sto facendo questo").
  // v2.8: se la pagina non scrive nessun testo di attivita',
  // testo resta vuoto e la nuvoletta non compare: niente
  // testo generico/inventato. Mai testo di chat.
  function leggiAttivita() {
    var segnale = segnaleLavoro();
    // v2.1: senza segnale di lavoro vero niente nuvoletta a
    // riposo. v2.2: ma il segnale strutturale (spinner,
    // aria-busy, stop) puo' perdersi per qualche secondo a
    // meta' lavoro tra un passo e l'altro, e la nuvoletta
    // spariva mentre l'assistente stava ancora lavorando (prova
    // dell'utente). Quindi il testo di attivita' si cerca
    // comunque: conta come lavoro in corso se c'e' il
    // segnale OPPURE un testo di attivita' forte (zona di
    // stato, o gerundio con spinner vicino). Testi meta,
    // messaggi e frasi vecchie restano esclusi dai filtri
    // qui sotto, e chi nasconde la nuvoletta aspetta 6
    // secondi di fila senza attivita'.
    var candidati = []; // {testo, punteggio, ordine}
    var ordine = 0;
    function considera(el, punteggio, richiedeSpinner,
                        testoForzato) {
      if (!el || el.id === "avatar-muse-pip-btn") return;
      if (el.closest && el.closest("button, a")) return;
      // Foglia o quasi: un contenitore con tanti figli e' la
      // conversazione, non uno stato di attivita'.
      if (el.children && el.children.length > 3) return;
      var t = testoForzato || testoBreve(el);
      if (!t) return;
      if (!RE_ATTIVITA.test(t) &&
          !(punteggio >= 3 && RE_ATTIVITA_STATO.test(t))) return;
      if (RE_META.test(t)) return;
      if (/^Avatar PiP/.test(t)) return;
      var spinner = haSpinnerVicino(el);
      // Testo generico in pagina: solo se ha uno spinner
      // vicino, cioe' e' l'attivita' corrente e non una
      // frase vecchia rimasta nella conversazione.
      if (richiedeSpinner && !spinner) return;
      candidati.push({ testo: t,
        punteggio: punteggio + (spinner ? 2 : 0),
        ordine: ordine++ });
    }
    try {
      // Zone di stato / aria-busy: la fonte piu' affidabile.
      document.querySelectorAll(
        '[role="status"], [aria-live="polite"], ' +
        '[aria-live="assertive"], [aria-busy="true"]')
        .forEach(function (el) {
          considera(el, 3);
          var etichetta = (el.getAttribute("aria-label") ||
            el.getAttribute("title") || "").trim();
          if (etichetta && etichetta.length <= 110)
            considera(el, 3, false, etichetta);
          el.querySelectorAll("div, span, p").forEach(
            function (figlio) { considera(figlio, 3); });
        });
      // Elementi che si dichiarano attivita'/stato/tool.
      document.querySelectorAll(
        '[class*="activity" i], [class*="attivita" i], ' +
        '[class*="tool" i], [class*="status" i], ' +
        '[class*="working" i], [data-testid*="activity" i], ' +
        '[data-testid*="status" i], [data-testid*="tool" i]')
        .forEach(function (el) {
          considera(el, 2);
          el.querySelectorAll("div, span, p").forEach(
            function (figlio) { considera(figlio, 2); });
        });
      // Testo breve di attivita' generico: solo con uno
      // spinner vicino all'elemento (attivita' corrente),
      // cosi' una frase vecchia in chat non finisce nella
      // nuvoletta mentre un altro lavoro e' in corso.
      var radice = document.querySelector("main") || document.body;
      var tutte = radice.querySelectorAll("div, span, p");
      // L'attivita' corrente sta in fondo alla conversazione:
      // cerca tra gli ULTIMI elementi, non i primi (in una
      // chat lunga i primi 3000 sono messaggi vecchi e la
      // nuvoletta a volte non compariva, v2.8).
      var foglie = Array.prototype.slice.call(tutte, -3000);
      for (var i = 0; i < foglie.length; i++) {
        var el = foglie[i];
        if (el.children && el.children.length > 1) continue;
        considera(el, 1, true);
      }
    } catch (e) {}
    if (candidati.length) {
      candidati.sort(function (a, b) {
        return b.punteggio - a.punteggio || b.ordine - a.ordine;
      });
      // Senza segnale strutturale serve un candidato forte
      // (zona di stato o spinner vicino, punteggio >= 3):
      // un gerundio generico in pagina da solo non basta,
      // o la nuvoletta tornerebbe a riposo.
      if (segnale || candidati[0].punteggio >= 3)
        return { occupato: true, testo: candidati[0].testo,
                 segnale: segnale,
                 motivo: segnale || "testo attivita'" };
    }
    // v2.8: segnale di lavoro senza testo vero nella pagina
    // = NIENTE nuvoletta. Mai "Sta lavorando..." inventato:
    // se la pagina non lo dice, non si scrive niente. Il
    // segnale serve solo a tenere l'ultimo testo vero per
    // pochi secondi tra un passo e l'altro.
    return { occupato: false, testo: "", segnale: segnale,
             motivo: "" };
  }

  // Chiusura completa a fine chiamata: finestrella avatar
  // (Document PiP o PiP classica) e titolo ripristinato.
  // Idempotente: chiamarla due volte non fa danni.
  async function chiudiTutto(motivo) {
    if (!pipAperto()) return;
    console.warn("[Avatar PiP] chiudo la finestrella: " +
      motivo);
    try {
      if (document.pictureInPictureElement)
        await document.exitPictureInPicture();
    } catch (e) {}
    try {
      if (finestraDocPip && !finestraDocPip.closed)
        finestraDocPip.close();
    } catch (e) {}
    segnaChiuso();
    var btn = document.getElementById("avatar-muse-pip-btn");
    if (btn) btn.textContent = TESTO_PULSANTE;
  }

  // Comandi di chiamata presenti in pagina? (fine chiamata,
  // microfono, ecc.) Euristica: etichette dei pulsanti.
  function comandiChiamataPresenti() {
    try {
      var bottoni = document.querySelectorAll(
        "button[aria-label], button[title]");
      for (var i = 0; i < bottoni.length; i++) {
        var etichetta = (bottoni[i].getAttribute("aria-label") || "") +
          " " + (bottoni[i].getAttribute("title") || "");
        if (/(end call|hang up|chiudi chiamata|termina chiamata|fine chiamata|mute|unmute|silenzia|microfono|microphone)/i
            .test(etichetta) &&
            bottoni[i].getBoundingClientRect().width > 0)
          return true;
      }
    } catch (e) {}
    return false;
  }

  // Sorveglianza fine chiamata: attiva solo con PiP aperta.
  // Chiude se l'elemento avatar sparisce dalla pagina o il
  // video termina; oppure se i comandi di chiamata, visti
  // mentre la PiP era aperta, spariscono per 4 secondi di
  // fila (chiamata chiusa, pagina tornata alla chat). Mai
  // chiudere solo perche' i comandi non si sono mai visti:
  // la struttura della pagina non e' garantita.
  var comandiVistiConPip = false;
  var comandiSparitiDa = 0;
  setInterval(function () {
    if (!pipAttivo) {
      comandiVistiConPip = false;
      comandiSparitiDa = 0;
      return;
    }
    try {
      if (elementoFrontale && !elementoFrontale.isConnected) {
        chiudiTutto("elemento avatar rimosso dalla pagina " +
          "(chiamata finita)");
        return;
      }
      if (elementoFrontale && elementoFrontale.tagName === "VIDEO" &&
          elementoFrontale.ended) {
        chiudiTutto("video avatar terminato (chiamata finita)");
        return;
      }
      if (comandiChiamataPresenti()) {
        comandiVistiConPip = true;
        comandiSparitiDa = 0;
      } else if (comandiVistiConPip) {
        if (!comandiSparitiDa) comandiSparitiDa = Date.now();
        else if (Date.now() - comandiSparitiDa >= 4000) {
          comandiVistiConPip = false;
          comandiSparitiDa = 0;
          chiudiTutto("comandi di chiamata spariti da 4s " +
            "(chiamata finita)");
        }
      }
    } catch (e) {}
  }, 500);

  var aperturaInCorso = false;
  var apertaAlle = 0;

  async function attiva(btn) {
    // Click mentre un'apertura e' gia' in corso: ignoralo, o si
    // rischiano due finestrelle o un errore che blocca il flusso.
    if (aperturaInCorso) return;
    // Se la finestrella e' gia' aperta, il click la chiude (toggle),
    // MA non nei primi 6 secondi: il programma wake word riprova il
    // click ogni 3 secondi finche' non vede il marcatore nel titolo,
    // e se il titolo tarda ad aggiornarsi un click in piu' la
    // richiuderebbe subito (finestrella che si apre e si chiude =
    // avatar fermo). Per chiuderla a mano: X della finestrella, o
    // riclick dopo qualche secondo.
    if (pipAperto()) {
      if (Date.now() - apertaAlle < 6000) return;
      try {
        if (document.pictureInPictureElement) await document.exitPictureInPicture();
        if (finestraDocPip && !finestraDocPip.closed) finestraDocPip.close();
      } catch (e) {}
      segnaChiuso();
      btn.textContent = TESTO_PULSANTE;
      return;
    }
    aperturaInCorso = true;
    // Aspetta il video giusto e in movimento: se l'elemento viene
    // sostituito mentre aspettiamo (il flusso vero arriva dopo),
    // ricomincia sul nuovo elemento. Massimo ~3 secondi in tutto,
    // per non perdere il gesto utente del click.
    var el = null, vivo = false;
    btn.textContent = TESTI.aspetto;
    var inizioAttesa = Date.now();
    while (Date.now() - inizioAttesa < 3200) {
      el = trovaAvatar();
      if (!el) break;
      vivo = await aspettaAvatarVivo(el, 3200 - (Date.now() - inizioAttesa));
      if (vivo && el.isConnected) break;
      vivo = false;
      await dormi(200);
    }
    if (!el) {
      aperturaInCorso = false;
      btn.textContent = TESTI.nonTrovato;
      setTimeout(function () { btn.textContent = TESTO_PULSANTE; }, 2500);
      return;
    }
    if (!vivo) {
      // Video ancora fermo/non giusto: niente finestrella e niente
      // marcatore, cosi' il programma riprova il click tra poco.
      aperturaInCorso = false;
      btn.textContent = TESTI.nonPronto;
      setTimeout(function () { btn.textContent = TESTO_PULSANTE; }, 2500);
      return;
    }
    btn.textContent = TESTI.apro;
    elementoFrontale = el;
    // Nome assistente in titolo pagina + metadati media
    // PRIMA di aprire: Brave prende da li' il titolo vero
    // della finestrella (prima "Muse AI"/link del sito).
    preparaTitoloPip();
    // v1.9: prima Document PiP "il nome scelto" con nuvoletta (avatar
    // specchiato, originale intatto nella pagina). Se non va
    // (Document PiP assente, specchio senza fotogrammi), ripiego
    // alla PiP classica confermata v1.4/v1.8: stesso avatar,
    // senza nuvoletta e col titolo deciso da Brave. Una sola
    // finestrella in entrambi i casi, niente seconda finestra.
    try {
      finestraDocPip = await pipDocumento(el);
      segnaAttivo();
      apertaAlle = Date.now();
      if (el.tagName === "VIDEO" && el.paused) el.play().catch(function () {});
      btn.textContent = TESTO_PULSANTE + " ✓";
    } catch (e1) {
      finestraDocPip = null;
      console.warn("[Avatar PiP] Document PiP con " +
        "nuvoletta non riuscita, ripiego PiP classica:", e1);
      try {
        if (el.tagName !== "VIDEO") throw e1;
        preparaTitoloPip();
        await dormi(60); // Brave legge titolo/metadati ora
        await pipClassico(el);
        segnaAttivo();
        apertaAlle = Date.now();
        if (el.paused) el.play().catch(function () {});
        btn.textContent = TESTO_PULSANTE + " ✓";
      } catch (e2) {
        segnaChiuso(); // pipAttivo=false, titolo ripristinato
        btn.textContent = TESTI.nonRiuscito + (e2 && e2.message ? e2.message : e1.message);
        console.warn("[Avatar PiP]", e1, e2);
      }
    }
    aperturaInCorso = false;
    setTimeout(function () { btn.textContent = TESTO_PULSANTE; }, 4000);
  }

  function aggiungiPulsante() {
    if (document.getElementById("avatar-muse-pip-btn")) return;
    var btn = document.createElement("button");
    btn.id = "avatar-muse-pip-btn";
    btn.textContent = TESTO_PULSANTE;
    btn.title = TESTI.titolo;
    // Dimensioni fisse 140x44, 14px dal bordo: il programma
    // wake word calcola il centro dal rettangolo di Brave.
    btn.style.cssText = [
      "position:fixed", "right:14px", "bottom:14px",
      "z-index:2147483647",
      "width:140px", "height:44px", "box-sizing:border-box",
      "background:#111", "color:#fff", "border:1px solid #555",
      "border-radius:999px", "padding:0 10px", "font:13px sans-serif",
      "cursor:pointer", "opacity:.85", "white-space:nowrap",
      "overflow:hidden", "text-overflow:ellipsis"
    ].join(";");
    btn.addEventListener("click", function () { attiva(btn); });
    document.body.appendChild(btn);
  }

  segnaSchedaMuse();
  aggiungiPulsante();
  // La pagina Muse e' un'app: ricontrolla se il pulsante sparisce e
  // tieni il marcatore nel titolo finche' la finestrella e' aperta
  // (l'app potrebbe riscrivere il titolo della scheda: se il
  // marcatore si perde, il programma wake word non sa che puo'
  // nascondere Brave). Ricontrollo ogni 250ms + observer sul
  // titolo per riapplicarlo subito.
  setInterval(function () {
    osservaTitolo();
    segnaSchedaMuse();
    aggiungiPulsante();
    if (pipAperto()) { segnaAttivo(); applicaNomeMedia(); }
    else if (titoloOriginale !== null) segnaChiuso();
  }, 250);
  // Marcatore sempre presente (v2.8): observer sul <title>,
  // riagganciato se l'app sostituisce l'elemento titolo
  // (prima l'observer moriva e il marcatore poteva perdersi:
  // schede doppie non beccate). In piu' ricontrollo a ogni
  // ritorno di visibilita'/focus della scheda.
  var titoloElOsservato = null;
  function osservaTitolo() {
    try {
      var titoloEl = document.querySelector("title");
      if (!titoloEl || titoloEl === titoloElOsservato ||
          !window.MutationObserver) return;
      titoloElOsservato = titoloEl;
      new MutationObserver(function () {
        if (pipAttivo && document.title !== marcatorePip())
          segnaAttivo();
        else if (!pipAttivo) segnaSchedaMuse();
      }).observe(titoloEl, { childList: true, characterData: true,
                             subtree: true });
    } catch (e) {}
  }
  osservaTitolo();
  document.addEventListener("visibilitychange", function () {
    osservaTitolo();
    if (!pipAttivo) segnaSchedaMuse();
  });
  window.addEventListener("focus", function () {
    osservaTitolo();
    if (!pipAttivo) segnaSchedaMuse();
  });
})();

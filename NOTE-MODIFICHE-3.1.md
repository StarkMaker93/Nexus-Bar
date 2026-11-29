# RYGER NEXUS 3.1.0 — cosa è cambiato rispetto alla 3.0

Base, grafica e struttura sono quelle di RYGER NEXUS. Nessun file di PhoneBox è stato copiato:
dal suo comportamento sono state prese solo le soluzioni ai problemi di funzionamento.

## Collegamento e stabilità
- **Porte proprie (38765 HTTP, 38766 UDP).** Prima NEXUS usava la 8765, la stessa di PhoneBox: se PhoneBox era
  aperto, «Apri il pannello sul PC» apriva lui. Le vecchie impostazioni (8765) vengono migrate da sole.
- Il telefono ora controlla che sulla porta risponda davvero RYGER NEXUS (non un altro programma).
- Se la porta scelta è occupata, il server prova le successive (fino a +10) e la ricorda.
- Le connessioni ferme vengono chiuse dopo 60 s (niente accumulo di thread con cavo staccato / tablet in standby).

## Lag del PC
- **Modalità riposo:** se nessuno guarda il pannello da 20 s, campionamenti, processi e temperature rallentano.
- Temperatura CPU: PowerShell al massimo ogni 30 s e mai più dopo 2 tentativi falliti (prima ogni 6 s).
- Hardware (WMI) letto solo quando il pannello lo chiede, non più all'avvio.
- **Volume:** COM inizializzato una volta per thread (prima a ogni richiesta, senza mai chiuderlo), controllo audio
  in cache (rinnovato ogni 20 s e al cambio di dispositivo), letture ravvicinate condivise, lettura reale subito
  dopo i tasti volume.
- Finestre: nomi dei processi ricontrollati ogni minuto (i PID di Windows vengono riutilizzati); le app di Windows
  (Impostazioni, Calcolatrice…) non appaiono più come «ApplicationFrameHost».

## Finestra Windows ed exe
- La finestra non supera più lo schermo, si apre centrata, si ridimensiona e si ingrandisce.
- La build crea anche **RYGER-NEXUS-PANEL-veloce.zip**: cartella che si avvia subito, senza scompattare ogni volta
  (l'exe singolo resta, ora più leggero).

## Widget
- **Anelli (CPU, RAM, GPU, disco, batteria…):** il numero e la scritta sono proporzionati all'anello, non alla
  larghezza del widget: non escono più dal cerchio a nessuna dimensione.
- **Volume:** il cursore non viene più tagliato nei widget bassi.
- **Scorciatoie:** gli spazi vuoti del widget sono pulsanti «＋» che aprono la libreria.
- **Spostamento:** pressione lunga 0,6 s col dito e 0,25 s col mouse (prima 2 s).
- Il pannello si modifica comodamente anche dal PC: «Apri il pannello sul PC» (ora apre davvero NEXUS).

## Da verificare sul tuo PC e sul tablet
Provato qui: server, API, pannello e widget in un browser. **Non provati**: Windows (audio, finestre, firewall,
adb) e Android. Chiudi PhoneBox mentre provi, perché usa lo stesso adb.

---

# 3.2.0 — solo estetica e piccole migliorie (collegamento, video e prestazioni NON toccati)

- **Schermo intero (Android):** il pannello ora riempie tutto il display, anche sotto la barra di stato e ai lati della
  fotocamera (prima restava una fascia vuota in alto sul tablet e fasce vuote sul telefono). Pulsante «⛶» accanto
  all'ingranaggio per attivarlo/disattivarlo in qualsiasi momento.
- **Crash in Personalizza:** causa probabile = il motore web (WebView) del tablet datato che esaurisce la memoria; senza
  gestione l'app intera si chiudeva e ripartiva. Ora l'app lo rileva e ricrea la schermata e si ricollega da sola, e il
  ridimensionamento dei widget fa un solo ricalcolo per fotogramma (prima decine al secondo).
- **Scorciatoie nella Home** (opzioni del widget, ingranaggio): scegli quali mostrare (spunte), dimensione di pulsanti,
  icone e testo separatamente (50–220%), spaziatura. Gli spazi vuoti «＋» aprono la libreria.
- **Applicazioni installate su PC** (Tasti → Libreria): elenco dei programmi del menu Start, anche Microsoft Store
  (es. JW Library), con ricerca, icona originale, nome modificabile (o emoji a tua scelta). Si avviano con
  `shell:AppsFolder\<ID>`. L'elenco e le icone si leggono solo quando apri la categoria e restano in memoria.

# 3.2.1 — cronometro e scorciatoie sul tablet
- **Cronometro:** il nome della classe CSS del tempo era lo stesso dei riquadri colore delle impostazioni (28×28 px):
  il tempo veniva schiacciato e andava a capo cifra per cifra. Ora ha una classe sua e si legge bene.
- **Scorciatoie:** ogni pulsante adatta icona e testo alla propria cella e le righe si restringono per entrare
  nell'altezza del widget (prima avevano un minimo di 64 px e l'ultima riga veniva tagliata sugli schermi più bassi).
  Se la cella è molto bassa (<36 px) resta solo l'icona.

# 3.3.0 — icone, cestino, GPU integrata, scheda Media unica
- **Icone delle scorciatoie:** una regola del tema (più specifica della mia) fissava la dimensione in base alla larghezza
  del widget e ignorava la tua scelta: ora «Dimensione delle icone» funziona davvero (50–220%).
- **Cestino:** nelle opzioni del widget Scorciatoie ogni riga ha un 🗑 per rimuoverla; in alto «＋ Aggiungi scorciatoia»
  e «🖥 Programmi installati». Le spunte scelgono quali mostrare e in che ordine.
- **Tasto grande (Dashboard):** «Icona originale di un programma» → scegli dall'elenco dei programmi installati
  (nome, azione e icona si compilano da soli); «Usa l'emoji» per tornare all'emoji.
- **Scheda video integrata (Intel/AMD):** uso % e memoria video in uso dai contatori GPU di Windows (WMI, uguali in tutte
  le lingue); compare nel box Scheda video, in Stato e in Info PC. Con NVIDIA resta nvidia-smi (anche temperatura e
  memoria totale). Le integrate non espongono la temperatura: resta «non disponibile».
- **Scheda Media unica e personalizzabile:** Audio e Media sono unite. Volume a tutta riga, Musica (6 tasti su una riga),
  Video/YouTube/browser, Mixer per programma, Luminosità: ogni blocco si sposta e ridimensiona con «Personalizza».
- **Orologio analogico e calendario:** si adattano allo spazio (compressi, non tagliati).

# 3.3.1 — Tasto grande più compatto
- Il «Tasto grande» si aggiunge già in 2×2 (prima 3×3) e la dimensione minima è 2 colonne × 2 righe; icona e nome
  si adattano allo spazio (nome troncato con «…» se non entra).

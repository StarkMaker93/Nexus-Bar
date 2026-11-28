# RYGER NEXUS

<p align="center">
  <img src="RYGER_NEXUS_ICON.png" alt="RYGER NEXUS cyberpunk R logo" width="180">
</p>

<p align="center">
  <strong>RYGER NEXUS PANEL</strong> · Windows desktop<br>
  <strong>RYGER NEXUS MOBILE</strong> · Android
</p>

<p align="center">
  <em>A Starkmaker project · RYGER-93</em>
</p>

RYGER NEXUS è un progetto software personale pensato per offrire un centro di controllo desktop e un'applicazione Android collegata, con un'interfaccia ispirata all'estetica cyberpunk.

L'obiettivo è riunire in un'unica esperienza controlli, informazioni di sistema, widget e strumenti di interazione tra computer e dispositivo mobile.

> **Autore:** Starkmaker (RYGER-93)  
> **Progetto:** RYGER NEXUS  
> **Desktop:** RYGER NEXUS PANEL  
> **Android:** RYGER NEXUS MOBILE  
> **Licenza:** GNU General Public License v3.0 — GPL-3.0-only

## Identità visiva

L'interfaccia si ispira a un'estetica cyberpunk e tecnologica, con pannelli informativi, controlli multimediali e un linguaggio visivo futuristico. Il logo del progetto è una lettera R stilizzata con dettagli metallici e illuminazione neon.

L'obiettivo è conservare una grafica riconoscibile e funzionale, senza sacrificare la leggibilità.

## Funzionalità

Elenco di ciò che è presente **nel codice di questa versione** (v3.0). Le funzioni che dipendono dal computer, da Windows
o dall'app usata (ad esempio i tasti video) possono variare: dove un dato non è esposto dal sistema compare «non disponibile».

- **Home, Stato, Info PC e Dashboard** a widget: aggiungi, togli, sposta e **ridimensiona trascinando l'angolo** (larghezza e altezza su una griglia allineata). Più di 40 widget: orologi (digitale, analogico, mondiale, calendario, cronometro), prestazioni singole e combinate, rete, dischi, finestre aperte, volume, luminosità, tasti media, scorciatoie, blocco note e widget del telefono (batteria, temperature, RAM, archiviazione, rete).
- **Volume** con manopola circolare, muto e pulsanti − e + (Home e scheda Media).
- **Scorciatoie** con griglia a righe e colonne a scelta che si adatta al riquadro, e libreria di oltre 60 scorciatoie pronte (siti, impostazioni di Windows, programmi, tasti, alimentazione).
- **Informazioni PC** in stile scheda tecnica: Windows (edizione e build corrette, anche Windows 11), scheda madre, processore, RAM, scheda video, dischi; pagine personalizzabili.
- **Media:** tasti musica e video (le scorciatoie video usano la tastiera: dipendono dal lettore).
- **Collegamento Android:** USB (con installazione e aggiornamento automatico dell'app) e Wi-Fi locale con ricerca automatica del PC e codice di accesso.
- **Personalizzazione:** temi scuro, chiaro, automatico e **colori personalizzati**, effetto neon, dimensione del testo, schede visibili.
- **Programma Windows:** finestra scorrevole, icona nell'area di notifica con conferma alla chiusura, avvio con Windows.

## Dashboard, dock e pannello informativo

- **Dashboard** opzionale (si attiva e disattiva dalle Opzioni) con widget e grandi tasti per aprire programmi, siti e schede.
- **Dock inferiore** con da **1 a 10** icone/azioni a scelta; si nasconde da sola negli schermi molto bassi.
- **Pannello informativo** a più pagine (es. «Essenziale» e «Completo»), con modalità **statica** (sola visualizzazione, i widget non rispondono al tocco ma si cambia pagina) e **dinamica** (interattiva).
- **Solo visualizzazione a schermo intero:** nasconde menu e dock; il tasto Indietro di Android (o ✕ Esci) riporta all'interfaccia completa.

**In sviluppo / sospeso:** un widget che mostri sul tablet un'anteprima in tempo reale del video YouTube aperto sul PC è **in standby**, non fa parte di questa versione.

## Collegamento locale e privacy

Verificato leggendo il codice di questa versione:

- Il tablet parla **solo con il programma sul PC**, tramite USB (`adb reverse`) o rete locale (HTTP sulla porta 38765, ricerca automatica UDP sulla porta 38766: porte diverse da quelle di PhoneBox, così i due programmi possono convivere).
- Il collegamento è protetto da un **codice di accesso** di 8 caratteri, ma **non è cifrato** (HTTP semplice): usalo su reti di cui ti fidi. Con il Wi-Fi attivo, chi è sulla stessa rete e conosce il codice può comandare il PC (tasti, mouse, avvio di programmi).
- **Nessuna telemetria, nessun account, nessun servizio cloud, nessuna pubblicità.** Il pannello e l'app non caricano nulla da Internet (nessun font, script o immagine remoti).
- Connessioni esterne esistenti: solo (1) i siti che apri **tu** con una scorciatoia (es. Claude, ChatGPT, YouTube) e (2) la build su GitHub, che scarica `adb` e le librerie per creare i file.
- Le impostazioni (layout, colori, scorciatoie) sono salvate **sul PC** in `config.json`, accanto al programma.
- L'aggiornamento dell'app Android via cavo USB richiede il «debug USB» attivo sul telefono.

## Piattaforme e requisiti

- **Android (RYGER NEXUS MOBILE):** Android 7.0 o successivo (`minSdk 24`, dal codice).
- **Windows (RYGER NEXUS PANEL):** Windows 10/11 a 64 bit è l'obiettivo di sviluppo. Non è stato verificato su altre versioni.
- Tablet/telefono e PC sulla stessa rete Wi-Fi (oppure cavo USB con debug USB attivo).
- Le informazioni hardware e il firewall usano PowerShell e `netsh`, presenti in Windows.

## Installazione e compilazione

1. **Utente:** scarica `RYGER-NEXUS-PANEL.exe` dalle **Releases**, avvialo e collega il tablet con il cavo USB (debug USB attivo): l'app viene installata da sola. Per il Wi-Fi premi «Sblocca firewall» una volta e inserisci il codice mostrato nel programma.
2. **Aggiornamenti:** a ogni build l'APK è firmato con la **stessa chiave** e ha un numero di versione crescente; collegando il tablet via USB all'exe nuovo, l'app si aggiorna sopra quella installata. Senza cavo non è possibile aggiornarla.
3. **Compilazione:** su GitHub, tramite il workflow `.github/workflows/build.yml` (Windows + Android). Serve configurare una volta la chiave di firma: vedi [`docs/CONFIGURAZIONE-GITHUB.md`](docs/CONFIGURAZIONE-GITHUB.md).
4. **Sviluppo locale:** `pip install -r pc/requirements.txt` e `python pc/ryger_nexus_panel.py` (Windows); l'app Android si apre con Android Studio dalla cartella `android/`.
5. **Autorizzazioni dell'app Android:** Internet e stato della rete/Wi-Fi (per parlare con il PC); nessuna posizione, nessun microfono, nessuna fotocamera.

## Open source e licenza

RYGER NEXUS è distribuito sotto **GNU General Public License v3.0 (GPL-3.0)**. Il testo integrale è disponibile nel file [`LICENSE`](LICENSE).

La GPL-3.0 permette l'utilizzo, lo studio, la modifica e la ridistribuzione del software. Permette anche la distribuzione a pagamento: non è una licenza “non commerciale”. Chi distribuisce copie o versioni modificate deve rispettare le condizioni della GPL, incluse quelle relative alla disponibilità del codice sorgente corrispondente e alla conservazione delle libertà concesse ai destinatari.

Le dipendenze e le risorse di terze parti mantengono le rispettive licenze e i rispettivi avvisi. Prima della pubblicazione di una release deve essere verificata la compatibilità di tutte le dipendenze con la GPL-3.0.


Vedi anche [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) (componenti di terze parti) e [`COPYRIGHT-NOTICE.txt`](COPYRIGHT-NOTICE.txt). Il programma e l'app mostrano licenza e avvisi nella schermata «Informazioni». Le ispirazioni (Winstep Nexus Dock, tastierini tipo Stream Deck) non comportano alcun codice o risorsa copiati.

## Contributi e citazione

Segnalazioni, correzioni e proposte di miglioramento possono essere presentate tramite le funzionalità di GitHub, una volta pubblicato il repository.

Se utilizzi o modifichi il progetto, è gradita la citazione:

**RYGER NEXUS — by Starkmaker (RYGER-93)**

Repository previsto: `https://github.com/Starkmaker/ryger-nexus`

## Autore

**Starkmaker**  
Alias: **RYGER-93**  
GitHub: [github.com/Starkmaker](https://github.com/Starkmaker)

---

**RYGER NEXUS**  
*Local control. Personal technology. Built by Starkmaker.*

Copyright (C) 2026 Starkmaker (RYGER-93).  
Distribuito secondo i termini della GNU General Public License v3.0. Consultare il file `LICENSE`.


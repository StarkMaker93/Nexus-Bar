# RYGER NEXUS — Windows PC Control Panel & Android Dashboard

<p align="center">
  <img src="RYGER_NEXUS_ICON.png" alt="RYGER NEXUS logo" width="180">
</p>

<p align="center">
  <strong>RYGER NEXUS PANEL · Windows | RYGER NEXUS MOBILE · Android</strong>
</p>

<p align="center">
  <a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest"><img src="https://img.shields.io/github/v/release/StarkMaker93/Nexus-Bar?label=Release" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Android-7.0%2B-3DDC84" alt="Android 7.0 or later">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-blue" alt="GPL-3.0 license"></a>
</p>

<p align="center">
  <a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest"><img src="https://img.shields.io/badge/DOWNLOAD-RYGER%20NEXUS-00C853?style=for-the-badge" alt="Download RYGER NEXUS"></a>
</p>

**Local control. Personal technology. Built by Starkmaker.**

[English](#english) · [Italiano](#italiano) · [All releases](https://github.com/StarkMaker93/Nexus-Bar/releases) · [Report an issue](https://github.com/StarkMaker93/Nexus-Bar/issues)

## English

RYGER NEXUS is a free, open-source Windows PC control panel with an Android companion app. Turn a smartphone or tablet into a customizable desktop dashboard for hardware monitoring, application shortcuts, media controls and local PC interaction, with a futuristic cyberpunk design.

### Features

- Customizable dashboard with more than 40 widgets and over 60 predefined shortcuts.
- CPU, GPU, RAM, storage, network and device information, where supported.
- Resizable widgets, clocks, notes, media controls and a configurable dock.
- Local Wi-Fi or USB connection, with access-code protection for network control.
- Light, dark and custom themes, neon effects and adjustable text size.
- Windows notification-area integration and optional startup with Windows.
- No advertising, accounts, telemetry or cloud service, according to the project documentation.

### Download and setup

1. Download `RYGER-NEXUS-PANEL.exe` from the [latest GitHub release](https://github.com/StarkMaker93/Nexus-Bar/releases/latest).
2. Launch it on your Windows PC.
3. Enable USB debugging on your Android device and connect it by USB to install or update the companion app.
4. For Wi-Fi use, connect both devices to a trusted local network, enable the necessary firewall rule from the panel and enter the displayed access code.

**Requirements:** Android 7.0 or newer (API 24); Windows 10/11 64-bit is the development target. Compatibility with other Windows versions is not verified. Some hardware metrics and media actions depend on the computer and application.

**Security:** Local Wi-Fi traffic uses unencrypted HTTP. Use trusted networks only; do not expose the control ports to the Internet. See the Italian technical notes below for further details.

## Italiano

RYGER NEXUS trasforma un dispositivo Android in un pannello di controllo personalizzabile per PC Windows. Il progetto comprende RYGER NEXUS PANEL per desktop e RYGER NEXUS MOBILE per smartphone e tablet, con un'interfaccia cyberpunk e un logo a forma di R.

### Funzionalità e interfaccia

- Oltre 40 widget: orologi, calendario, cronometro, prestazioni, rete, dischi, finestre, volume, luminosità, note e informazioni del telefono.
- Layout modificabile tramite spostamento e ridimensionamento dei widget su griglia; schede Home, Stato, Info PC e Dashboard.
- Più di 60 scorciatoie predefinite, con griglia configurabile per programmi, siti, impostazioni, tastiera e alimentazione.
- Controlli audio con manopola, pulsanti e muto; comandi video dipendenti dal lettore utilizzato.
- Schede hardware personalizzabili con informazioni su sistema operativo, scheda madre, CPU, GPU, RAM e unità di archiviazione.
- Dashboard opzionale, dock da 1 a 10 azioni con scomparsa su schermi bassi e pannello informativo multipagina statico o interattivo.
- Modalità di sola visualizzazione a schermo intero, con uscita tramite Indietro o Esci.
- Temi chiaro, scuro e automatico, colori personalizzati, neon, dimensione del testo e visibilità delle schede.
- Finestra Windows scorrevole, icona nell'area di notifica, conferma di chiusura e avvio automatico opzionale.

Le funzioni dipendono dall'hardware e dalle applicazioni utilizzate; i dati non accessibili vengono indicati come non disponibili. L'anteprima video YouTube in tempo reale sul tablet è una funzionalità sospesa, non inclusa nella versione descritta dalla documentazione originale.

### Requisiti e installazione

Windows 10/11 a 64 bit costituisce il target di sviluppo; Android richiede almeno la versione 7.0 (`minSdk 24`). PowerShell e `netsh` sono utilizzati per informazioni hardware e configurazione del firewall.

1. Apri le [Releases](https://github.com/StarkMaker93/Nexus-Bar/releases/latest) e scarica `RYGER-NEXUS-PANEL.exe`.
2. Avvia il programma sul PC e collega via USB il dispositivo Android con debug USB abilitato: il pannello gestisce l'installazione dell'app.
3. Per il collegamento Wi-Fi usa la stessa rete locale, seleziona «Sblocca firewall» e inserisci il codice di accesso mostrato sul PC.
4. Per aggiornare l'app tramite il pannello, collega nuovamente il dispositivo via USB al nuovo eseguibile. Le build utilizzano la stessa chiave di firma e un numero di versione crescente, secondo la documentazione del progetto.

### Privacy e sicurezza

Il progetto documenta un collegamento diretto tra dispositivo Android e PC, mediante `adb reverse` su USB oppure HTTP sulla porta TCP 38765 e discovery UDP sulla porta 38766. Queste porte sono distinte da quelle di PhoneBox.

**Attenzione:** il codice di accesso di otto caratteri non cifra il traffico HTTP. Chi si trova sulla stessa rete e conosce il codice può inviare comandi al PC. Utilizzare esclusivamente reti affidabili, evitando l'esposizione delle porte su Internet.

Secondo la documentazione originale, non sono presenti account, pubblicità, telemetria, servizi cloud o risorse remote caricate dall'app. L'apertura volontaria di siti tramite scorciatoie e il download delle dipendenze durante la compilazione costituiscono eccezioni al funzionamento locale. I badge di questo README sono risorse della pagina GitHub, non dell'applicazione.

La configurazione è memorizzata sul PC nel file `config.json` accanto al programma. L'app Android richiede accesso a Internet e allo stato della rete/Wi-Fi per comunicare con il PC; la documentazione non indica permessi per posizione, microfono o fotocamera.

### Compilazione e sviluppo

Il workflow `.github/workflows/build.yml` gestisce la compilazione Windows e Android. Per configurare la firma consultare [CONFIGURAZIONE-GITHUB.md](docs/CONFIGURAZIONE-GITHUB.md).

Per lo sviluppo locale su Windows, dalla radice del repository:

```bash
pip install -r pc/requirements.txt
python pc/ryger_nexus_panel.py
```

Per Android, aprire la cartella `android/` con Android Studio.

## License / Licenza

RYGER NEXUS is licensed under GNU General Public License v3.0 only (GPL-3.0-only). See [LICENSE](LICENSE).

La GPL consente uso, studio, modifica e distribuzione, anche commerciale, nel rispetto delle sue condizioni, comprese quelle relative al codice sorgente corrispondente. I componenti di terze parti mantengono le proprie licenze; verificarne la compatibilità prima della distribuzione. Consultare [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) e [COPYRIGHT-NOTICE.txt](COPYRIGHT-NOTICE.txt). Gli avvisi sono disponibili anche nella schermata Informazioni del software, secondo la documentazione originale. Le ispirazioni grafiche includono Winstep Nexus Dock e dispositivi tipo Stream Deck; il progetto dichiara di non averne copiato codice o risorse.

## Contributions / Contributi

Segnalazioni e suggerimenti: [GitHub Issues](https://github.com/StarkMaker93/Nexus-Bar/issues). Le modifiche possono essere proposte tramite [Pull requests](https://github.com/StarkMaker93/Nexus-Bar/pulls).

## Author / Autore

**Starkmaker (RYGER-93)** · [GitHub](https://github.com/StarkMaker93)

Repository ufficiale: [StarkMaker93/Nexus-Bar](https://github.com/StarkMaker93/Nexus-Bar)

---

**RYGER NEXUS — Local control. Personal technology. Built by Starkmaker.**

Copyright (C) 2026 Starkmaker (RYGER-93). Distributed under the GNU General Public License v3.0.

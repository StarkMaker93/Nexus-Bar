# RYGER NEXUS

<p align="center"><img src="RYGER_NEXUS_ICON.png" alt="Logo RYGER NEXUS" width="180"></p>
<p align="center"><strong>RYGER NEXUS PANEL · Windows | RYGER NEXUS MOBILE · Android</strong><br><em>A Starkmaker project · RYGER-93</em></p>

**Lingua / Language:** [Italiano](#italiano) · [English](#english)

## Italiano

### Download — ultima versione

<p align="center">
<a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-PANEL.exe"><img alt="Scarica Windows EXE" src="https://img.shields.io/badge/Windows-Scarica_EXE-0078D4?style=for-the-badge"></a>
<a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-MOBILE.apk"><img alt="Scarica Android APK" src="https://img.shields.io/badge/Android-Scarica_APK-238636?style=for-the-badge"></a>
<a href="https://starkmaker93.github.io/Nexus-Bar/docs/RYGER-NEXUS-GUIDA-RAPIDA.pdf"><img alt="Guida rapida PDF" src="https://img.shields.io/badge/Guida_Rapida-PDF-D32F2F?style=for-the-badge"></a>
</p>

| Download | Destinazione |
| --- | --- |
| [Windows — EXE](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-PANEL.exe) | Windows 10/11 a 64 bit |
| [Android — APK](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-MOBILE.apk) | Android 7.0 o successivo |
| [Guida rapida — PDF](https://starkmaker93.github.io/Nexus-Bar/docs/RYGER-NEXUS-GUIDA-RAPIDA.pdf) | Istruzioni per iniziare |

[Sito ufficiale](https://starkmaker93.github.io/Nexus-Bar/) · [Note dell'ultima release](https://github.com/StarkMaker93/Nexus-Bar/releases/latest) · [Segnala un problema](https://github.com/StarkMaker93/Nexus-Bar/issues)

### Il progetto

RYGER NEXUS è un centro di controllo personale gratuito e open source che collega il PC Windows a uno smartphone o tablet Android, con una dashboard personalizzabile e un'identità visiva cyberpunk.

### Funzionalità

- Dashboard con oltre 40 widget, organizzabili e ridimensionabili: orologi, note, dati hardware, rete, dischi e informazioni del telefono.
- Controlli audio, luminosità e riproduzione multimediale; i comandi video dipendono dal lettore utilizzato.
- Libreria di oltre 60 scorciatoie per applicazioni, siti e impostazioni Windows.
- Schede hardware, dock configurabile da 1 a 10 azioni, pannelli informativi a più pagine e modalità a schermo intero.
- Temi chiari, scuri e automatici, colori personalizzati, effetti neon e dimensioni del testo regolabili.
- Connessione USB o Wi-Fi locale con ricerca del PC e codice di accesso; avvio con Windows e icona nell'area di notifica.

La disponibilità delle informazioni hardware dipende dal dispositivo. L'anteprima video YouTube in tempo reale è una funzione sospesa, non disponibile.

### Installazione e aggiornamenti

1. Scarica e avvia l'EXE sul PC Windows. È un eseguibile portabile; il primo avvio può richiedere più tempo.
2. Per l'installazione automatica dell'app, attiva il debug USB sul dispositivo Android e collegalo al PC. In alternativa scarica l'APK ufficiale e installalo manualmente, autorizzando la sorgente solo se necessario.
3. Per la connessione Wi-Fi, collega entrambi i dispositivi alla stessa rete affidabile, configura il firewall dal pannello e usa il codice di accesso.
4. Per aggiornare, scarica il nuovo EXE; il collegamento USB consente di aggiornare l'app integrata. L'APK firmato con la stessa chiave e con codice versione crescente può aggiornare l'app esistente.

Consulta la guida PDF per le istruzioni dettagliate. La guida è ospitata sul sito ufficiale; è prevista anche come [allegato della release](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-GUIDA-RAPIDA.pdf) nelle build generate dal nuovo workflow. Windows 10/11 a 64 bit è la piattaforma di sviluppo prevista; altre versioni non sono state verificate.

### Privacy e sicurezza

Il collegamento avviene localmente tramite USB (`adb reverse`) oppure Wi-Fi (HTTP 38765 e ricerca UDP 38766). Il codice di accesso di otto caratteri non sostituisce la cifratura: il traffico Wi-Fi non è cifrato. Utilizza reti fidate e non esporre le porte di controllo su Internet.

Il progetto non prevede account, telemetria, pubblicità o servizi cloud. Le scorciatoie verso siti esterni possono aprire connessioni Internet; anche la compilazione scarica dipendenze. Le impostazioni sono conservate sul PC in `config.json`. L'app richiede accesso a Internet e allo stato della rete/Wi-Fi per comunicare con il PC; non richiede microfono, fotocamera o posizione secondo la documentazione del progetto.

### Sicurezza dei download

L’APK è distribuito tramite GitHub, non tramite Google Play Store. Chrome o Android possono mostrare avvisi precauzionali; questi non equivalgono necessariamente a una rilevazione di malware. Scarica solo dai canali ufficiali e verifica l’app con [Google Play Protect](https://support.google.com/googleplay/answer/2812853?hl=it). Non ignorare eventuali rilevazioni di malware.

Il workflow verifica la firma digitale dell’APK; le nuove release prodotte dal workflow aggiornato riportano l’impronta del certificato e gli hash SHA-256 dei file. La firma e gli hash aiutano a verificare autenticità e integrità, ma non certificano l’assenza di malware. Il progetto non dichiara certificazioni di sicurezza rilasciate da Google.

### Compilazione e sviluppo

- GitHub Actions: [workflow Windows + Android](.github/workflows/build.yml).
- Firma Android: [configurazione GitHub](docs/CONFIGURAZIONE-GITHUB.md).
- Windows: `pip install -r pc/requirements.txt`, quindi `python pc/ryger_nexus_panel.py`.
- Android: apri la cartella `android/` con Android Studio.

### Licenza e contributi

Distribuito secondo la [GNU General Public License v3.0](LICENSE) (GPL-3.0-only), senza garanzia. È consentito usare, studiare, modificare e ridistribuire il software, anche commercialmente, nel rispetto della licenza e degli obblighi sul codice sorgente corrispondente. I componenti di terze parti mantengono le proprie licenze; la loro compatibilità deve essere verificata prima della distribuzione.

Consulta [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) e [COPYRIGHT-NOTICE.txt](COPYRIGHT-NOTICE.txt). Il codice sorgente della versione distribuita è disponibile attraverso il relativo tag nella pagina Releases.

Segnalazioni e proposte sono benvenute tramite [GitHub Issues](https://github.com/StarkMaker93/Nexus-Bar/issues).

**Autore:** [Starkmaker (RYGER-93)](https://github.com/StarkMaker93)


[↑ Torna alla scelta della lingua](#ryger-nexus)

---

## English

### Download — latest version

<p align="center">
<a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-PANEL.exe"><img alt="Download Windows EXE" src="https://img.shields.io/badge/Windows-Download_EXE-0078D4?style=for-the-badge"></a>
<a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-MOBILE.apk"><img alt="Download Android APK" src="https://img.shields.io/badge/Android-Download_APK-238636?style=for-the-badge"></a>
<a href="https://starkmaker93.github.io/Nexus-Bar/docs/RYGER-NEXUS-GUIDA-RAPIDA.pdf"><img alt="Quick start guide PDF" src="https://img.shields.io/badge/Quick_Start-PDF-D32F2F?style=for-the-badge"></a>
</p>

| Download | Platform |
| --- | --- |
| [Windows — EXE](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-PANEL.exe) | 64-bit Windows 10/11 |
| [Android — APK](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-MOBILE.apk) | Android 7.0 or later |
| [Quick start guide — PDF](https://starkmaker93.github.io/Nexus-Bar/docs/RYGER-NEXUS-GUIDA-RAPIDA.pdf) | Getting started (original guide; PDF language not verified) |

[Official website](https://starkmaker93.github.io/Nexus-Bar/) · [Latest release notes](https://github.com/StarkMaker93/Nexus-Bar/releases/latest) · [Report an issue](https://github.com/StarkMaker93/Nexus-Bar/issues)

### About the project

RYGER NEXUS is a free, open-source personal control center that connects a Windows PC to an Android smartphone or tablet through a customizable dashboard with a cyberpunk visual identity.

### Features

- Dashboard with over 40 rearrangeable and resizable widgets: clocks, notes, hardware data, network, storage and phone information.
- Audio, brightness and media playback controls; video commands depend on the player in use.
- Library of over 60 shortcuts for applications, websites and Windows settings.
- Hardware information cards, configurable dock with 1–10 actions, multi-page information panels and full-screen mode.
- Light, dark and automatic themes, custom colors, neon effects and adjustable text size.
- USB or local Wi-Fi connection with PC discovery and access code; Windows startup and system tray icon.

Hardware data availability depends on the device. Live YouTube video preview is a suspended feature and is not available.

### Installation and updates

1. Download and run the EXE on your Windows PC. It is a portable executable; the first launch may take longer.
2. For automatic app installation, enable USB debugging on your Android device and connect it to the PC. Alternatively, download the official APK and install it manually, authorizing the source only if necessary.
3. For Wi-Fi, connect both devices to the same trusted network, configure the firewall from the panel and use the access code.
4. To update, download the new EXE; the USB connection allows updating the bundled app. An APK signed with the same key and a higher version code can update the existing app.

Consult the PDF guide for detailed instructions. The guide is hosted on the official website and is also intended to be included as a [release asset](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-GUIDA-RAPIDA.pdf) in builds generated by the updated workflow. 64-bit Windows 10/11 is the intended development platform; other versions have not been verified.

### Privacy and security

The connection is local, via USB (`adb reverse`) or Wi-Fi (HTTP port 38765 and UDP discovery port 38766). The eight-character access code is not a substitute for encryption: Wi-Fi traffic is unencrypted. Use trusted networks and do not expose control ports to the Internet.

The project does not include accounts, telemetry, advertising or cloud services. Shortcuts to external websites may open Internet connections; the build process also downloads dependencies. Settings are stored on the PC in `config.json`. The app requires Internet and network/Wi-Fi state access to communicate with the PC; according to the project documentation, it does not require microphone, camera or location access.

### Download security

The APK is distributed through GitHub rather than the Google Play Store. Chrome or Android may display precautionary warnings; these do not necessarily indicate malware detection. Download only from official channels and check the app with [Google Play Protect](https://support.google.com/googleplay/answer/2812853?hl=en). Do not ignore actual malware detections.

The workflow verifies the APK's digital signature. New releases produced by the updated workflow include the certificate fingerprint and SHA-256 file hashes. Signatures and hashes help verify authenticity and integrity, but do not certify the absence of malware. The project does not claim Google-issued security certification.

### Building and development

- GitHub Actions: [Windows + Android workflow](.github/workflows/build.yml).
- Android signing: [GitHub configuration](docs/CONFIGURAZIONE-GITHUB.md) (Italian).
- Windows: `pip install -r pc/requirements.txt`, then `python pc/ryger_nexus_panel.py`.
- Android: open the `android/` directory in Android Studio.

### License and contributions

Distributed under the [GNU General Public License v3.0](LICENSE) (GPL-3.0-only), without warranty. You may use, study, modify and redistribute the software, including commercially, subject to the license and corresponding source code obligations. Third-party components retain their own licenses; compatibility must be verified before distribution.

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [COPYRIGHT-NOTICE.txt](COPYRIGHT-NOTICE.txt). The corresponding source code for the distributed version is available through its tag on the Releases page.

Bug reports and suggestions are welcome through [GitHub Issues](https://github.com/StarkMaker93/Nexus-Bar/issues).

**Author:** [Starkmaker (RYGER-93)](https://github.com/StarkMaker93)

[↑ Back to language selection](#ryger-nexus)

---

**RYGER NEXUS** — Local control. Personal technology. Built by Starkmaker.

Copyright (C) 2026 Starkmaker (RYGER-93).

# RYGER NEXUS

<p align="center"><img src="RYGER_NEXUS_ICON.png" alt="Logo RYGER NEXUS" width="180"></p>
<p align="center"><strong>RYGER NEXUS PANEL · Windows | RYGER NEXUS MOBILE · Android</strong><br><em>A Starkmaker project · RYGER-93</em></p>

## Download — ultima versione

<p align="center">
<a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-PANEL.exe"><img alt="Scarica Windows EXE" src="https://img.shields.io/badge/Windows-Scarica_EXE-0078D4?style=for-the-badge"></a>
<a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-MOBILE.apk"><img alt="Scarica Android APK" src="https://img.shields.io/badge/Android-Scarica_APK-238636?style=for-the-badge"></a>
<a href="https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-GUIDA-RAPIDA.pdf"><img alt="Guida rapida PDF" src="https://img.shields.io/badge/Guida_Rapida-PDF-D32F2F?style=for-the-badge"></a>
</p>

| Download | Destinazione |
| --- | --- |
| [Windows — EXE](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-PANEL.exe) | Windows 10/11 a 64 bit |
| [Android — APK](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-MOBILE.apk) | Android 7.0 o successivo |
| [Guida rapida — PDF](https://github.com/StarkMaker93/Nexus-Bar/releases/latest/download/RYGER-NEXUS-GUIDA-RAPIDA.pdf) | Istruzioni per iniziare |

[Sito ufficiale](https://starkmaker93.github.io/Nexus-Bar/) · [Note dell'ultima release](https://github.com/StarkMaker93/Nexus-Bar/releases/latest) · [Segnala un problema](https://github.com/StarkMaker93/Nexus-Bar/issues)

## Il progetto

RYGER NEXUS è un centro di controllo personale gratuito e open source che collega il PC Windows a uno smartphone o tablet Android, con una dashboard personalizzabile e un'identità visiva cyberpunk.

## Funzionalità

- Dashboard con oltre 40 widget, organizzabili e ridimensionabili: orologi, note, dati hardware, rete, dischi e informazioni del telefono.
- Controlli audio, luminosità e riproduzione multimediale; i comandi video dipendono dal lettore utilizzato.
- Libreria di oltre 60 scorciatoie per applicazioni, siti e impostazioni Windows.
- Schede hardware, dock configurabile da 1 a 10 azioni, pannelli informativi a più pagine e modalità a schermo intero.
- Temi chiari, scuri e automatici, colori personalizzati, effetti neon e dimensioni del testo regolabili.
- Connessione USB o Wi-Fi locale con ricerca del PC e codice di accesso; avvio con Windows e icona nell'area di notifica.

La disponibilità delle informazioni hardware dipende dal dispositivo. L'anteprima video YouTube in tempo reale è una funzione sospesa, non disponibile.

## Installazione e aggiornamenti

1. Scarica e avvia l'EXE sul PC Windows. È un eseguibile portabile; il primo avvio può richiedere più tempo.
2. Per l'installazione automatica dell'app, attiva il debug USB sul dispositivo Android e collegalo al PC. In alternativa scarica l'APK ufficiale e installalo manualmente, autorizzando la sorgente solo se necessario.
3. Per la connessione Wi-Fi, collega entrambi i dispositivi alla stessa rete affidabile, configura il firewall dal pannello e usa il codice di accesso.
4. Per aggiornare, scarica il nuovo EXE; il collegamento USB consente di aggiornare l'app integrata. L'APK firmato con la stessa chiave e con codice versione crescente può aggiornare l'app esistente.

Consulta la guida PDF per le istruzioni dettagliate. Windows 10/11 a 64 bit è la piattaforma di sviluppo prevista; altre versioni non sono state verificate.

## Privacy e sicurezza

Il collegamento avviene localmente tramite USB (`adb reverse`) oppure Wi-Fi (HTTP 38765 e ricerca UDP 38766). Il codice di accesso di otto caratteri non sostituisce la cifratura: il traffico Wi-Fi non è cifrato. Utilizza reti fidate e non esporre le porte di controllo su Internet.

Il progetto non prevede account, telemetria, pubblicità o servizi cloud. Le scorciatoie verso siti esterni possono aprire connessioni Internet; anche la compilazione scarica dipendenze. Le impostazioni sono conservate sul PC in `config.json`. L'app richiede accesso a Internet e allo stato della rete/Wi-Fi per comunicare con il PC; non richiede microfono, fotocamera o posizione secondo la documentazione del progetto.

## Compilazione e sviluppo

- GitHub Actions: [workflow Windows + Android](.github/workflows/build.yml).
- Firma Android: [configurazione GitHub](docs/CONFIGURAZIONE-GITHUB.md).
- Windows: `pip install -r pc/requirements.txt`, quindi `python pc/ryger_nexus_panel.py`.
- Android: apri la cartella `android/` con Android Studio.

## Licenza e contributi

Distribuito secondo la [GNU General Public License v3.0](LICENSE) (GPL-3.0-only), senza garanzia. È consentito usare, studiare, modificare e ridistribuire il software, anche commercialmente, nel rispetto della licenza e degli obblighi sul codice sorgente corrispondente. I componenti di terze parti mantengono le proprie licenze; la loro compatibilità deve essere verificata prima della distribuzione.

Consulta [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) e [COPYRIGHT-NOTICE.txt](COPYRIGHT-NOTICE.txt). Il codice sorgente della versione distribuita è disponibile attraverso il relativo tag nella pagina Releases.

Segnalazioni e proposte sono benvenute tramite [GitHub Issues](https://github.com/StarkMaker93/Nexus-Bar/issues).

**Autore:** [Starkmaker (RYGER-93)](https://github.com/StarkMaker93)

---

**RYGER NEXUS** — Local control. Personal technology. Built by Starkmaker.

Copyright (C) 2026 Starkmaker (RYGER-93).

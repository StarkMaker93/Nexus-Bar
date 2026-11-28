# Componenti di terze parti

RYGER NEXUS (Copyright (C) 2026 Starkmaker, RYGER-93) è distribuito con licenza **GNU GPL v3.0** (file `LICENSE`).
Questo elenco indica cosa viene usato o incluso e con quale licenza. È stato compilato leggendo il codice e le
dipendenze del progetto; per le librerie Python la build genera in fondo a questo file l'elenco completo e
aggiornato (comprese le dipendenze indirette). Non è un parere legale.

## RYGER NEXUS MOBILE (app Android)

| Componente | Uso | Licenza |
|---|---|---|
| Android SDK / API della piattaforma | l'app usa solo le API standard di Android | Android SDK License / Apache-2.0 (API di sistema, non incluse nell'APK) |
| Libreria standard di Kotlin (`kotlin-stdlib`) | inclusa nell'APK dal compilatore Kotlin | Apache-2.0 |
| Android Gradle Plugin, Kotlin Gradle Plugin | solo in fase di compilazione, non nell'APK | Apache-2.0 |

L'app non include altre librerie, SDK pubblicitari, di statistica o di rete.

## RYGER NEXUS PANEL (programma Windows)

| Componente | Uso | Licenza (da verificare nella build) |
|---|---|---|
| Python e libreria standard (`tkinter`, `http.server`, …) | motore del programma, incluso nell'exe | PSF License |
| Tcl/Tk | finestra del programma (tramite `tkinter`) | licenza Tcl/Tk (stile BSD) |
| psutil | lettura di CPU, RAM, dischi, rete, processi | BSD-3-Clause |
| pycaw, comtypes | controllo del volume di Windows | MIT |
| screen-brightness-control | luminosità dello schermo | MIT |
| pystray | icona nell'area di notifica | LGPL-3.0 (compatibile con GPL-3.0; la libreria resta sostituibile) |
| Pillow | immagine dell'icona nell'area di notifica | HPND |
| PyInstaller | crea il file .exe (strumento di build) | GPL-2.0-or-later con eccezione per i programmi creati |
| Android Debug Bridge (`adb.exe`, `AdbWinApi.dll`, `AdbWinUsbApi.dll`) | installa/aggiorna l'app via USB | codice AOSP Apache-2.0; il pacchetto «platform-tools» è distribuito da Google con i termini dell'Android SDK License — **da verificare prima di ridistribuire l'exe** |

## Interfaccia web (pannello)

Il pannello (`pc/panel.html`) e la schermata di collegamento (`connect.html`) sono scritti per questo progetto:
**nessuna libreria JavaScript/CSS di terze parti, nessun font incluso, nessuna risorsa caricata da Internet.**
I caratteri usati sono quelli di sistema; le emoji sono disegnate dal sistema operativo.

## Icona

`RYGER_NEXUS_ICON.png` è l'icona fornita dall'autore del progetto. La provenienza e i diritti dell'immagine vanno
confermati dall'autore (ad esempio se è stata creata con strumenti di terzi o con IA, controllarne i termini d'uso).

## Ispirazioni (nessun codice o risorsa copiati)

Le idee della dock e dei tasti-scorciatoia sono ispirate a programmi e dispositivi già esistenti (come Winstep Nexus
Dock e i tastierini con schermo tipo Stream Deck). Non è stato copiato né incluso nulla di loro: nomi, loghi e
marchi appartengono ai rispettivi proprietari.

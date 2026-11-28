# Configurazione di GitHub (una volta sola)

L'app Android deve essere firmata **sempre con la stessa chiave**, altrimenti Android non la aggiorna sopra la
versione già installata e bisogna disinstallarla. La chiave non sta nel repository (è pubblico): sta nei **Secrets**.

## 1) Crea i due Secrets
Nel repository: **Settings → Secrets and variables → Actions → New repository secret**.

| Nome (esatto) | Valore |
|---|---|
| `RYGER_KEYSTORE_PASSWORD` | la password |
| `RYGER_KEYSTORE_BASE64` | la stringa lunga (una sola riga) |

I valori sono nel file privato `RYGER_NEXUS_SEGRETI_FIRMA.txt` che ti è stato consegnato a parte.
**Non caricare quel file nel repository** e conservane una copia al sicuro: se perdi la chiave non potrai più
aggiornare l'app installata.

## 2) Carica il progetto e lascia partire la build
Carica il contenuto della cartella (compresa la cartella nascosta `.github`). In **Actions** parte
«Crea RYGER NEXUS (APK + EXE)»: dura 6-10 minuti. Se mancano i Secrets, la build si ferma con un errore che lo spiega.

## 3) Scarica i file
In **Releases** trovi `RYGER-NEXUS-PANEL.exe`, `RYGER-NEXUS-MOBILE.apk` e `SHA256SUMS.txt`.
Nel riepilogo della build compare l'**impronta SHA-256 del certificato**: deve essere identica a ogni build.

## Prima volta con la chiave fissa
Se sul tablet c'è già un'app firmata in modo diverso, Android rifiuta l'aggiornamento. Il programma lo riconosce e
mostra il pulsante **«Disinstalla e reinstalla l'app sul telefono (una volta)»**. Poi gli aggiornamenti andranno sopra.

## Come si aggiorna
1. Modifica il numero nel file `VERSION` (opzionale: il numero interno cresce da solo a ogni build).
2. Carica i file modificati: la build crea exe e APK nuovi.
3. Avvia il nuovo `RYGER-NEXUS-PANEL.exe` e collega il tablet con il cavo USB: se l'app sul tablet è più vecchia viene aggiornata.
   Senza cavo l'aggiornamento non è possibile (Android richiede conferma sul dispositivo).

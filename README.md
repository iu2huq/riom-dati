# riom-dati

Dati pubblici per l'app RIOM: l'elenco delle emittenti broadcast e la pagina sulla privacy.
*(English below)*

| Pagina | Indirizzo |
|---|---|
| Elenco | https://iu2huq.github.io/riom-dati/eibi.csv |
| Stagione, data, righe e SHA-256 dell'elenco | https://iu2huq.github.io/riom-dati/info.txt |
| Norme sulla privacy | https://iu2huq.github.io/riom-dati/privacy.html |

## Fonte

L'elenco è di **EiBi**, di Eike Bierwirth: http://www.eibispace.de/ (file `sked-<stagione>.csv`, copiato senza modifiche).
Condizioni d'uso, dal suo [README](http://www.eibispace.de/dx/README.TXT):

> All my frequency lists are free of cost, and any person is absolutely free to download, use, copy, or distribute
> these files or to use them within third-party software.

Errori nell'elenco vanno segnalati a EiBi. Questo repository non è gestito da EiBi.

## Nessuna garanzia

L'elenco è un programma, non quello che si riceve davvero: può essere sbagliato, incompleto o non aggiornato. È
fornito così com'è, senza nessuna garanzia.

## Aggiornamento

Una volta alla settimana `aggiorna.py` scarica l'elenco della stagione in corso e ne controlla dimensione, campi e numero
di righe. Lo pubblica solo se è valido ed è cambiato; altrimenti resta quello di prima.

---

# riom-dati (English)

Public data for the RIOM app: the list of broadcast stations and the privacy page.

**Source:** the list is by **EiBi**, Eike Bierwirth, http://www.eibispace.de/, copied unchanged under the terms quoted
above. Please report mistakes in the list to EiBi. This repository is not run by EiBi.

**No warranty:** the list is a schedule and may be wrong, incomplete or out of date. It is provided as is, without any
warranty.

**Updates:** once a week the current season's list is downloaded and checked. It is published only if it is valid and
has changed; otherwise the previous one stays.

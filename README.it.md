# Levoit Eleva X

Integrazione di Home Assistant per i purificatori d’aria Levoit, comandati tramite il cloud VeSync.

🇬🇧 [English](README.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md) · 🇳🇱 [Nederlands](README.nl.md) · 🇵🇹 [Português](README.pt.md)

> Provata su purificatori veri: **Eleva 300X** `LAP-C341S-WEU` ed **EverestAir** `LAP-EL551S-AEUR`. Per tutti gli altri modelli vedi [Purificatori supportati](docs/guides/compatibility.it.md). Home Assistant 2026.7.0 o successivo.

## Che cosa offre

- **Ventola**: accensione e spegnimento, velocità e modalità del tuo modello.
- **Misure**: PM 1.0, PM 2.5, PM 10, qualità dell’aria e durata dei filtri.
- **Impostazioni**: display, blocco display, rilevamento luce, audio muto, angolo bocchetta e le funzioni in più dell’Eleva.
- **Timer** del purificatore stesso: funziona anche quando Home Assistant è spento.
- **Mappatura funzioni**: aggiunge una funzione dell’app che l’integrazione non conosce ancora.

Quello che vedi dipende dalle funzioni del tuo modello: le elenca la [tabella dei modelli](docs/guides/compatibility.it.md).

## Che cosa puoi farci

- Far andare più forte il purificatore quando l’aria è cattiva, e in silenzio di notte.
- Spegnerlo dopo un certo tempo, anche quando Home Assistant è spento.
- Seguire nel tempo i valori PM e la qualità dell’aria, e confrontare le stanze.
- Ricevere un avviso prima che un filtro sia esaurito.
- Usare una sola plancia, e un solo assistente vocale, per il purificatore e per il resto della casa.

Trovi automazioni pronte in [Esempi di automazioni](docs/guides/automations.it.md#esempi-di-automazioni).

## Installare e aggiornare

Servono Home Assistant 2026.7.0 o successivo, una connessione a internet e un purificatore già aggiunto all’app VeSync, con un account con email e password. Prima di iniziare cerca il codice esatto del tuo purificatore nella [tabella dei modelli](docs/guides/compatibility.it.md#modelli-e-funzioni).

### 1. Scaricare l’integrazione

[![Levoit Eleva X](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=robertomarturano&repository=ha-levoit-eleva-x&category=integration)

**Home Assistant 2026.11 o successivo, con il Marketplace:**

1. Premi il pulsante qui sopra e conferma. Oppure apri Impostazioni → Marketplace → **Aggiungi dal collegamento** e inserisci `https://github.com/robertomarturano/ha-levoit-eleva-x`. Home Assistant può chiederti di collegare un account GitHub.
2. Apri **Levoit Eleva X** e premi **Installa**. La prima volta Home Assistant ti chiede di accettare un avviso sui rischi dei progetti della comunità.
3. Riavvia Home Assistant.

**Home Assistant dalla 2026.7 alla 2026.10, con HACS già installato:**

Usa lo stesso pulsante, oppure aggiungi `https://github.com/robertomarturano/ha-levoit-eleva-x` in HACS come repository personalizzato di tipo integrazione. Poi scarica **Levoit Eleva X** e riavvia Home Assistant.

**A mano, senza Marketplace né HACS:**

1. Scarica `levoit_eleva_x-X.Y.Z-install.zip` dall’[ultima versione](https://github.com/robertomarturano/ha-levoit-eleva-x/releases/latest).
2. Fai una copia della cartella `/config/custom_components/levoit_eleva_x`, se c’è già.
3. Estrai lo ZIP in modo che esista `/config/custom_components/levoit_eleva_x/manifest.json`.
4. Riavvia Home Assistant, poi aggiorna la pagina del browser (Ctrl+F5).

### 2. Collegare l’account VeSync

Apri Impostazioni → Dispositivi e servizi → **Aggiungi integrazione**, scegli **Levoit Eleva X** e inserisci questi tre valori:

- **Indirizzo email**: l’indirizzo del tuo account VeSync.
- **Password**: la password dello stesso account.
- **Paese**: il paese scelto nell’account VeSync. Viene proposto quello impostato in Home Assistant. Decide quale server VeSync viene usato.

I tuoi purificatori compaiono con le loro entità. Quali vedi, e a che cosa servono, è spiegato in [Comandi](docs/guides/controls.it.md). Se qualcosa non è disponibile, vedi [Problemi](docs/guides/problems.it.md).

Se il modulo mostra un errore:

- **«Accesso non riuscito»**: controlla indirizzo e password provando ad accedere all’app VeSync. La verifica in due passaggi non è supportata: se è attiva nel tuo account VeSync, disattivala.
- **«Impossibile connettersi a VeSync o limite di richieste raggiunto»**: la password può essere giusta. Aspetta qualche minuto e riprova.
- **«Nessun purificatore Levoit supportato trovato»**: controlla il paese, e che il purificatore sia in questo account e nella [tabella](docs/guides/compatibility.it.md#modelli-e-funzioni).

Home Assistant può anche trovare da solo il purificatore, quando entra nella stessa rete con un nome che comincia con `levoit-`. L’integrazione compare allora tra quelle rilevate; i tre valori vanno inseriti comunque. Non è ancora stato provato.

### Aggiornare

- **Con il Marketplace o HACS:** l’aggiornamento compare nelle Impostazioni. Installalo e riavvia Home Assistant.
- **A mano:** ripeti i passaggi con il nuovo file ZIP. In entrambi i casi leggi prima il [changelog](CHANGELOG.md).

**Perché un account GitHub:** questa integrazione si aggiunge dal suo indirizzo, quindi Home Assistant chiede a GitHub se c’è una versione nuova. Colleghi il tuo account gratuito una volta sola, e Home Assistant legge solo informazioni pubbliche. Se lo scolleghi, l’integrazione continua a funzionare, ma non ricevi più gli avvisi di aggiornamento. Con il file ZIP l’account non serve: è l’integrazione stessa a cercare una versione nuova una volta al giorno ([come](docs/guides/settings.it.md#nuove-versioni-dellintegrazione)).

Quando aggiorni, tieni la voce che hai già: nomi, ID delle entità e impostazioni restano. Un purificatore nuovo, aggiunto all’app VeSync, compare da solo in Home Assistant, di solito entro un minuto.

### Tornare a una versione precedente

- **Con il Marketplace:** apri **Levoit Eleva X**, scegli **Installa un’altra versione** dal menu, poi riavvia Home Assistant.
- **A mano:** rimetti la cartella che avevi salvato e riavvia Home Assistant.

### Rimuovere

1. Elimina la voce **Levoit Eleva X** in Impostazioni → Dispositivi e servizi.
2. Premi **Disinstalla** nel Marketplace, rimuovila da HACS oppure elimina la cartella `/config/custom_components/levoit_eleva_x`.
3. Riavvia Home Assistant. Il purificatore resta nel tuo account VeSync.

## Limiti conosciuti

- Funziona solo attraverso internet: se il cloud VeSync o la tua linea non funzionano, non puoi comandare il purificatore. Non esiste un controllo locale.
- VeSync non pubblica un’interfaccia ufficiale per questo. Una modifica da parte loro può fermare l’integrazione.
- Una modifica può comparire dopo qualche minuto ([perché](docs/guides/settings.it.md#aggiornamenti-e-finestra-di-conferma)).
- VeSync limita le richieste di ogni account; app e integrazione si dividono lo stesso limite.
- Sono supportati solo i purificatori d’aria. Umidificatori, ventilatori, prese e altri prodotti VeSync vengono ignorati; può darsi che li supporti l’integrazione ufficiale VeSync. Se usi entrambe con lo stesso account, ogni purificatore compare due volte e le richieste di tutte e due contano per lo stesso limite. Disabilitare un dispositivo in una delle due non riduce le richieste di quell’integrazione.
- Gli orari della fascia silenziosa e la pulizia automatica dei modelli Vital Pet sono solo nell’app.

## Documentazione

Tutte le pagine sono nell’[indice](docs/README.it.md): comandi, timer, impostazioni, Alexa, automazioni, mappatura funzioni, problemi e rimozione.

## Licenza

Uso gratuito per scopi non commerciali, anche per modificarla e condividerla, secondo la [PolyForm Noncommercial License 1.0.0](LICENSE). Per l’uso commerciale serve il permesso scritto dell’autore, Roberto Marturano. Il carattere delle bandiere in `frontend/assets` ha una licenza propria, la OFL.

## Ringraziamenti

Agli autori di [pyvesync](https://github.com/webdjoe/pyvesync) (licenza MIT), la libreria con cui questa integrazione comunica con VeSync. È un progetto separato: i problemi di questa integrazione si segnalano qui, non lì.

Progetto indipendente, non realizzato né supportato da Levoit o VeSync: vedi il [disclaimer](DISCLAIMER.md).

# Impostazioni

🇬🇧 [English](settings.md) · 🇪🇸 [Español](settings.es.md) · 🇫🇷 [Français](settings.fr.md) · 🇩🇪 [Deutsch](settings.de.md) · 🇳🇱 [Nederlands](settings.nl.md) · 🇵🇹 [Português](settings.pt.md)

Apri Impostazioni → Dispositivi e servizi → Levoit Eleva X → Configura. Ogni pagina ha il pulsante **Menu principale**: torna indietro senza salvare quella pagina.

Le pagine sono sette:

- **Registrazione sul cloud**: per fare un nuovo accesso a VeSync ([Account VeSync](#account-vesync)).
- **Conferma dal cloud**: per quanto tempo Home Assistant aspetta il cloud.
- **Velocità per Alexa**: per dire 1, 2, 3 invece di una percentuale.
- **Lingua**: la lingua di nomi, modalità e messaggi ([come si fa](automations.it.md)).
- **Nuove versioni**: un avviso quando ce n’è una ([come](#nuove-versioni-dellintegrazione)).
- **Supporto e discovery**: per registrare che cosa succede e trovare un problema.
- **Mappatura funzioni guidata**: per aggiungere una funzione dell’app ([come si fa](support.it.md#mappatura-funzioni)).

## Aggiornamenti e finestra di conferma

Apri Configura → **Conferma dal cloud**. C’è un solo valore da scegliere, la finestra di conferma:

- **Ogni 120 secondi** viene letto lo stato completo di ogni purificatore. Il tempo è fissato dall’integrazione e non si può cambiare.
- Sull’**Eleva** accensione, modalità, velocità, PM e indice di qualità dell’aria vengono letti anche ogni 30 secondi. Una modifica fatta nell’app si vede in circa 30 secondi. Le altre impostazioni e i filtri si aggiornano entro circa 120 secondi, più il ritardo del cloud.
- **Una volta al giorno** l’integrazione chiede a VeSync se c’è un firmware più recente, con una sola richiesta per tutti i purificatori. La prima richiesta viene inviata cinque minuti dopo l’avvio.
- **Finestra di conferma comandi (secondi, 150–600)**: all’inizio 240. Per quanto tempo Home Assistant continua a mostrare quello che hai chiesto, mentre il cloud si aggiorna. Se la finestra finisce prima, torni a vedere il valore del cloud. Una notifica elenca i controlli interessati e sparisce da sola se la modifica compare più tardi. Se cambi un’impostazione e la rimetti com’era prima che il cloud abbia mostrato il primo cambio, aspetta la fine della finestra: fino ad allora Home Assistant può non mostrare una modifica fatta nell’app e, sull’Eleva, **Attiva Display** può restare non disponibile per un po’ anche dopo che hai disattivato il rilevamento luce.

**Tieni la finestra più lunga del ritardo del tuo cloud.** Sull’EverestAir il cloud ha impiegato fino a 185 secondi per mostrare una modifica. Con una finestra di 150 secondi la modalità vecchia può ricomparire per un po’ sullo schermo, anche se il purificatore è già cambiato. Lascia 240 o scegli un valore più alto.

Se il cloud ha un problema breve, gli ultimi valori restano per al massimo 90 secondi. Poi le entità diventano non disponibili fino alla successiva lettura riuscita. Se VeSync risponde che le richieste sono troppe, diventano subito non disponibili: l’integrazione aspetta 1 minuto, poi sempre di più, fino a 15 minuti, e riprova da sola.

## Nuove versioni dell’integrazione

Apri Configura → **Nuove versioni**. **Verifica aggiornamenti automaticamente** all’inizio è attiva. Una volta al giorno Home Assistant chiede a GitHub se c’è una versione nuova, e l’entità **Aggiornamento Levoit Eleva X** lo dice: compare anche in Impostazioni → Sistema → Aggiornamenti, tra quelli che non si possono installare da lì. Non viene scaricato nulla: per aggiornare segui i passaggi del [README](../../README.it.md#aggiornare).

Serve a chi ha copiato i file a mano. Se usi il Marketplace o HACS, avvisano già loro e questa entità non esiste. Il primo controllo arriva cinque minuti dopo l’avvio. Se GitHub non risponde non succede nulla, e Home Assistant riprova il giorno dopo.

## Accesso scaduto

Ogni tanto VeSync fa scadere l’accesso. L’integrazione accede di nuovo da sola. Se succede proprio mentre usi il timer, l’audio muto, l’angolo della bocchetta, ECO, una funzione in più dell’Eleva, una funzione mappata o un qualsiasi comando di un Vital Pet, il comando non viene ripetuto e Home Assistant mostra: «L’accesso a VeSync era scaduto e il comando non è stato eseguito. Riprova.» Dai di nuovo il comando. Non devi inserire la password. Home Assistant ti chiede di accedere di nuovo solo se VeSync rifiuta il nuovo accesso.

## Account VeSync

Nell’app VeSync l’integrazione compare come un dispositivo chiamato `HA-` seguito dal nome dell’amministratore di Home Assistant. Per fare un nuovo accesso premi il pulsante **Riautentica cloud**, oppure apri Configura → **Registrazione sul cloud**, spunta **Registra di nuovo sul cloud adesso** e premi Invia. Il pulsante riguarda l’account: lo trovi tra le entità dell’integrazione, non nella pagina del purificatore. Un nuovo accesso non toglie le voci vecchie dall’elenco di VeSync. La password resta nella voce di configurazione di Home Assistant.

**Hai cambiato email, password o paese?** In Impostazioni → Dispositivi e servizi → Levoit Eleva X apri il menu a tre puntini della voce (si chiama **VeSync Cloud**) e scegli **Riconfigura**. L’account VeSync deve essere lo stesso. Entità, nomi, cronologia e impostazioni restano. Per un altro account aggiungi una nuova voce.

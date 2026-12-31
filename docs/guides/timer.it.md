# Timer

🇬🇧 [English](timer.md) · 🇪🇸 [Español](timer.es.md) · 🇫🇷 [Français](timer.fr.md) · 🇩🇪 [Deutsch](timer.de.md) · 🇳🇱 [Nederlands](timer.nl.md) · 🇵🇹 [Português](timer.pt.md)

Il timer spegne il purificatore. Funziona dentro il purificatore, quindi anche a Home Assistant spento. Lo hanno i modelli Eleva, EverestAir, Vital e Vital Pet; è stato provato solo sull’Eleva 300X (EU) e sull’EverestAir `LAP-EL551S-AEUR`.

Clicca **Timer nativo** nella pagina del purificatore per aprire la finestra del timer. Scegli ore e minuti, oppure una delle cinque durate rapide (30 min, 1 h, 2 h, 4 h, 8 h), poi premi **Avvia**. Le durate rapide si limitano a compilare ore e minuti. **Ferma timer** lo annulla. Per cambiare un timer in corso, fermalo e avviane uno nuovo. Il purificatore deve essere acceso.

- La finestra conta alla rovescia ogni secondo. **Fine timer nativo** mostra a che ora il purificatore si spegnerà. **Tempo residuo timer nativo** dà i secondi che mancano, come letti l’ultima volta dal purificatore, da usare nelle automazioni.
- In un’automazione usa `number.set_value` sull’entità del timer: **1–1439** minuti lo avvia, 0 lo annulla. Se c’è già un timer in corso, uno nuovo viene rifiutato: prima imposta 0.
- **Se manca la corrente, il timer va perso.** Quando la corrente torna, il purificatore resta spento. Provato sull’Eleva 300X (EU) e sull’EverestAir.
- Se la finestra non si apre, aggiorna la pagina (Ctrl+F5). Il comando numerico standard di Home Assistant continua a funzionare.
- Dopo **Avvia** o **Ferma timer** la finestra può mostrare «In attesa di conferma…». Se dice «Il timer non è stato confermato», guarda nell’app VeSync prima di riprovare: il purificatore può aver ricevuto il comando. Lo dice anche una notifica, pure quando il timer è stato avviato da un’automazione.

Su **EverestAir, Vital e Vital Pet** il tempo residuo viene dallo stato normale del purificatore, che può essere vecchio di alcuni minuti. Quindi:

- un timer avviato dall’app compare in Home Assistant dopo circa 3 minuti, a volte di più, e come durata totale mostra il primo tempo residuo visto;
- un timer molto breve (da 1 a 3 minuti) può finire prima che Home Assistant lo veda;
- un timer avviato da Home Assistant può sparire, se il cloud non lo ha mostrato entro la fine della finestra di conferma. Nel purificatore è ancora in corso, e ricompare quando il cloud lo mostra;
- un timer avviato dall’app si può annullare solo se il purificatore elenca un solo timer di spegnimento. Altrimenti non viene annullato nulla e un messaggio ti rimanda all’app.
- se l’avvio del timer non riesce subito dopo l’accensione del purificatore, aspetta qualche secondo e riprova: non è partito nulla.

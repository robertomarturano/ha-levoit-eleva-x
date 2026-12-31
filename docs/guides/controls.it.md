# Comandi

🇬🇧 [English](controls.md) · 🇪🇸 [Español](controls.es.md) · 🇫🇷 [Français](controls.fr.md) · 🇩🇪 [Deutsch](controls.de.md) · 🇳🇱 [Nederlands](controls.nl.md) · 🇵🇹 [Português](controls.pt.md)

Dopo un comando il cloud può metterci qualche minuto a mostrare il nuovo stato. Nel frattempo il controllo ha l’aspetto di sempre e mostra quello che hai chiesto ([Finestra di conferma](settings.it.md#aggiornamenti-e-finestra-di-conferma)). L’integrazione non ripete un comando da sola, con un’eccezione: se l’accesso a VeSync era scaduto, accede di nuovo e manda il comando ancora una volta. I comandi che non vengono mai ripetuti sono elencati in [Accesso scaduto](settings.it.md#accesso-scaduto).

## Velocità e modalità

- Se scegli una velocità, il purificatore passa a **Manuale**. Se l’Eleva è spento, scegliere una velocità o una modalità lo accende anche.
- **Velocità e Turbo**: sull’Eleva e sull’EverestAir il cursore ha le velocità 1, 2 e 3 (33, 66 e 100%), come nell’app. Turbo è una modalità, più forte della velocità 3, e non mostra una percentuale; sull’Eleva il sensore «Velocità ventola attuale» segna allora 4. «Diminuisci velocità» da Turbo passa alla velocità 3. Finché la velocità non è nota, per esempio per alcuni minuti dopo aver scelto Automatico o Sonno, «Diminuisci velocità» spegne il purificatore. Fino alla versione 0.9.0 il 100% sull’Eleva era Turbo: un’automazione che lo usava per Turbo deve ora scegliere la modalità `turbo`.
- Sui modelli a quattro velocità il cursore ha 25, 50, 75 e 100%. In Turbo, «Aumenta velocità» non ha effetto.
- **ECO** (solo EverestAir) è Automatico con il profilo a risparmio energetico dell’app. Si sceglie nell’elenco delle modalità del ventilatore. Se ECO viene rifiutato, il purificatore può restare in Automatico. Se poi scegli **Automatico**, esci da ECO. Un altro profilo scelto da te nell’app non viene toccato. Provato sull’EverestAir `LAP-EL551S-AEUR`.
- **Animali** (Vital) e le tre modalità scudo odori (Vital Pet, Vital Pet Pro) sono quelle dell’app. La pulizia automatica dei Vital Pet non è disponibile. Non provate su un purificatore.
- L’Eleva ha anche due sensori. **Modalità attuale** mostra Spento, Manuale, Automatico, Sonno o Turbo. **Velocità ventola attuale** è la velocità a cui la ventola gira davvero: da 1 a 3, 4 per Turbo; a purificatore spento è 0 o sconosciuta.

## Angolo bocchetta (EverestAir)

Scegli 45°, 60°, 75° o 90°. Il purificatore deve essere acceso: Home Assistant non lo accende al posto tuo e te lo dice. 45° e 90° sono stati provati sull’EverestAir `LAP-EL551S-AEUR`.

## Display e rilevamento luce

Con **Rilevamento luce** attivo è il purificatore a decidere del display. Per questo **Attiva Display** non si può usare finché il rilevamento luce non è spento. Sull’Eleva il comando resta non disponibile finché il cloud non lo conferma; su EverestAir e Vital il comando viene rifiutato con un messaggio. In Sonno il display dell’Eleva non si può cambiare in nessun caso, come nell’app. L’integrazione non spegne il rilevamento luce al posto tuo. **Blocco Display** blocca i tasti del purificatore.

Sui Vital Pet i comandi del display e del blocco vengono inviati insieme ad altre impostazioni, copiate dall’ultimo stato letto. Se il purificatore non le ha comunicate, non viene inviato nulla e un messaggio te lo dice. Riprova dopo il prossimo aggiornamento.

## Audio muto

Quando è attivo il purificatore non emette suoni. Il purificatore deve essere già acceso. Per qualche minuto dopo un cambio, finché il cloud non lo conferma, il cambio opposto viene rifiutato con un messaggio. Non tutti gli Eleva hanno questo comando: vedi la [tabella](compatibility.it.md#modelli-e-funzioni).

## Luce notturna (Core 200S)

La piccola luce del purificatore: accesa, attenuata o spenta. Non provata su un purificatore.

## Funzioni in più dell’Eleva

Queste sei funzioni dell’app non hanno più bisogno della mappatura: sono nella pagina del purificatore, tra le entità di configurazione. **Sul 300X (EU) sono state provate tutte e sei da Home Assistant**, Avvio adattivo con l’interruttore creato dalla mappatura; **A orario** della fascia silenziosa non è stato provato.

| Funzione | Che cosa puoi scegliere |
| --- | --- |
| **Profilo automatico** | Comfort giornaliero, Purificazione mirata, Cura avanzata |
| **Avvio adattivo** | acceso / spento |
| **Manuale dinamico** | acceso / spento |
| **Sonno dinamico** | acceso / spento |
| **Anello luminoso** (non su `LAP-C342S-WUSR`) | Luminoso, Attenuato |
| **Fascia silenziosa** | Disattivata, Segue la luce, A orario |

- **Gli orari di inizio e fine della fascia silenziosa si impostano nell’app VeSync.** Home Assistant non li mostra e li rimanda come sono. Se il purificatore non comunica orari validi, **A orario** viene rifiutato e un messaggio ti dice di impostarli nell’app. Anche **Disattivata** può essere rifiutata, quando nell’app la fascia è a orario ma senza orari validi.
- Il profilo e i tre interruttori viaggiano insieme. Prima di una modifica l’integrazione rilegge il purificatore e rimanda gli altri valori come sono. Se ne manca uno, non viene inviato nulla e un messaggio te lo dice.
- Dopo una modifica nell’app aspetta qualche minuto prima di cambiare una di queste funzioni da Home Assistant: il cloud può mostrare ancora i valori vecchi.
- **Il profilo automatico si può cambiare solo con il purificatore acceso in Automatico.** Nelle altre modalità e da spento non è disponibile: un’automazione deve prima scegliere Automatico.
- **«Manuale dinamico» si può cambiare solo con il purificatore acceso in Manuale (non in Turbo), «Sonno dinamico» solo con il purificatore acceso in Sonno.** Negli altri casi non sono disponibili: un’automazione deve prima scegliere la modalità. L’impostazione resta com’era.
- **In Sonno l’anello luminoso, il display e l’audio muto dell’Eleva non si possono cambiare**, come nell’app VeSync: i tre comandi non sono disponibili finché non scegli un’altra modalità.
- Se avevi già mappato una di queste funzioni, la tua entità resta, con nome e cronologia, e quella nuova non viene aggiunta.

## Misure

I sensori PM sono in µg/m³. **Indice qualità aria del dispositivo** (Eleva) è il numero dato dal purificatore. **Livello qualità aria** è il suo giudizio: sull’Eleva a parole (Ottimale, Discreta, Scarsa, Pessima), sugli altri modelli con un numero da 1 (il migliore) a 4 (il peggiore). Un valore mancante o impossibile risulta sconosciuto, mai un numero inventato. I sensori dei filtri danno la percentuale rimasta: **Vita residua filtro HEPA** e **Vita residua filtro carbone** sull’Eleva, **Vita residua filtro** sugli altri modelli. Ogni modello ha solo i sensori dei valori che comunica.

Ogni valore PM ha anche un sensore a parole: **PM 1.0 · Qualità**, **PM 2.5 · Qualità** e **PM 10 · Qualità**. Seguono le fasce qui sotto, che sono state scelte per questa integrazione e non sono un indice ufficiale di qualità dell’aria.

| PM | Ottima | Discreta | Scarsa | Pessima |
| --- | --- | --- | --- | --- |
| PM 1.0 | 0–4 | 5–42 | 43–76 | ≥77 |
| PM 2.5 | 0–5 | 6–50 | 51–90 | ≥91 |
| PM 10 | 0–15 | 16–120 | 121–195 | ≥196 |

## Prefiltro, luce e firmware

Questi sensori compaiono solo se il purificatore o VeSync comunica il valore. **Giorni residui filtro**, **Luce nella stanza** e **Firmware** sono stati provati sull’Eleva 300X (EU). L’app non mostra **Vita residua prefiltro**, quindi non è stato possibile confrontarla.

- **Vita residua prefiltro** (Eleva): la percentuale rimasta prima che il prefiltro richieda attenzione, secondo il calcolo di VeSync.
- **Giorni residui filtro** (Eleva): i giorni di utilizzo che restano secondo la stima di VeSync. Il numero cala con l’uso, non di uno ogni giorno.
- **Luce nella stanza** (Eleva, EverestAir e Vital): «Luce rilevata» quando il purificatore vede luce nella stanza, «Nessuna luce» quando la stanza è buia. Se **Rilevamento luce** è spento, il valore è sconosciuto, perché il purificatore non lo aggiorna più. Un cambiamento può richiedere qualche minuto per comparire e una luce accesa solo per pochi minuti può sfuggire. Sull’EverestAir provato questo sensore ha sempre indicato «Luce rilevata», anche al buio: su quel modello non farci affidamento.
- **Firmware**: ti avvisa quando VeSync offre un firmware più recente per il purificatore. Se il purificatore ha due firmware, la versione del secondo è tra parentesi, come nell’app. Non installa nulla: aggiorna il purificatore nell’app VeSync. Dopo l’aggiornamento l’avviso può restare fino a un giorno.

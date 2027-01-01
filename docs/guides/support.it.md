# Supporto, discovery e mappatura funzioni

🇬🇧 [English](support.md) · 🇪🇸 [Español](support.es.md) · 🇫🇷 [Français](support.fr.md) · 🇩🇪 [Deutsch](support.de.md) · 🇳🇱 [Nederlands](support.nl.md) · 🇵🇹 [Português](support.pt.md)

## Modalità supporto

Registra come risponde il cloud VeSync, per trovare la causa di un problema. Non invia comandi al purificatore.

1. Apri Configura → **Supporto e discovery** e attiva **Modalità supporto**.
2. Scegli dopo quanti minuti si spegne da sola: 60–240, all’inizio 60. Quando salvi, l’integrazione si ricarica. Per registrare più a lungo, disattiva la modalità e attivala di nuovo: se cambi i minuti mentre è attiva, l’ora di fine non si sposta.
3. Fai una volta quello che non funziona.
4. Apri il menu a tre puntini della voce dell’integrazione e scegli **Scarica la diagnostica**. Leggi il file prima di condividerlo.
5. Disattiva la modalità. Il report resta: puoi scaricarlo anche dopo la fine della modalità, finché non ne avvii una nuova.

**Attenzione:** VeSync limita le richieste di ogni account. Con un solo Eleva, una sessione di supporto o di discovery fa circa 360 richieste l’ora, invece di circa 180. Ogni altro Eleva ne aggiunge circa 240, ogni purificatore di altro tipo circa 120. In una prova il limite è stato raggiunto dopo circa 36 minuti e l’app VeSync ha mostrato «troppi tentativi» per circa 1 h 40 min. Fai sessioni brevi e nel frattempo usa l’app il meno possibile.

## Modalità discovery e purificatori sconosciuti

La **Modalità discovery** è nella stessa pagina e funziona come la modalità supporto. In più registra quali valori del cloud cambiano quando modifichi qualcosa nell’app. Finché è attiva, ogni purificatore ha un elenco, **Discovery: modifica fatta nell’app**, e un pulsante, **Discovery: segna la modifica**: cambia qualcosa nell’app, scegli che cosa hai cambiato, premi il pulsante. L’integrazione osserva per 5 minuti. Al purificatore non viene inviato nulla.

**Purificatori sconosciuti.** Un purificatore Levoit che non è in tabella compare con i soli sensori, per i valori che comunica davvero, e senza comandi. Una segnalazione tra le riparazioni te lo dice. Per aiutare ad aggiungerlo, usa la modalità discovery e manda il file di diagnostica. Puoi anche provare la [mappatura funzioni](#mappatura-funzioni).

## Mappatura funzioni

La mappatura insegna all’integrazione una funzione dell’app che non ha un comando in Home Assistant. Cambi la funzione nell’app; l’integrazione vede che cosa è cambiato e, con il tuo consenso, prova alcuni comandi. Quando uno va bene, nella pagina del purificatore resta un interruttore o un elenco per quella funzione.

Per cominciare disattiva le modalità supporto e discovery, apri Configura → **Mappatura funzioni guidata**, spunta la funzione e la casella del consenso, poi premi Invia. Durante la sessione la pagina del purificatore mostra **Funzione da mappare**, **Stato della mappatura** (dice che cosa fare in quel momento) e i pulsanti **Avvia mappatura**, **Sì, prova da HA**, **È la funzione giusta**, **Non è la funzione giusta** e **Annulla mappatura**. Spariscono quando la sessione finisce. Se non fai nulla per 10 minuti, la sessione finisce da sola.

- **Finora una sola funzione è stata mappata su un purificatore vero**: Avvio adattivo, su un Eleva 300X.
- Vale per i modelli Eleva, i Vital Pet e i purificatori sconosciuti. Le funzioni che hanno già una loro entità non vengono proposte.
- **Se scrivi tu il nome di una funzione, scegline uno neutro**, come «Luce notturna». Il nome compare nel registro della mappatura, e il registro è fatto per essere condiviso: non usare nomi di persone, stanze o reti. Leggi il registro prima di condividerlo.
- Mentre lavora, l’integrazione legge il cloud circa 4 volte al minuto, fino a 35 minuti per ogni funzione. Anche qui vale il limite di richieste di VeSync: non mappare per lunghi periodi. Se VeSync risponde che le richieste sono troppe, la sessione si ferma subito.
- Se intanto scade l’accesso a VeSync, la sessione si ferma e una notifica te lo dice. Avviala di nuovo.
- Se una sessione finisce e un’impostazione non è tornata com’era, una notifica elenca i valori da ripristinare nell’app.

**Mappature che hai già:** una mappatura confermata conserva la sua entità. C’è un’eccezione: una mappatura del display, del blocco del display, del rilevamento luce o dell’audio, su un modello che ora ha la sua entità per quella funzione. Non funziona più e la vecchia entità resta non disponibile: eliminala a mano. Se avevi mappato la fascia silenziosa come interruttore, l’interruttore resta e il nuovo elenco **Fascia silenziosa** non viene aggiunto.

**Guida passo per passo**, con figure, in sette lingue: [mappatura funzioni guidata](https://robertomarturano.github.io/ha-levoit-eleva-x/discovery-mapping.html?lang=it).

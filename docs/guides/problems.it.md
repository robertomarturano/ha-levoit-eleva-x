# Problemi, privacy e rimozione

🇬🇧 [English](problems.md) · 🇪🇸 [Español](problems.es.md) · 🇫🇷 [Français](problems.fr.md) · 🇩🇪 [Deutsch](problems.de.md) · 🇳🇱 [Nederlands](problems.nl.md) · 🇵🇹 [Português](problems.pt.md)

- **Un’impostazione torna al valore di prima.** Il cloud non ha confermato la modifica entro la finestra. Home Assistant te lo dice con una notifica. Guarda l’app o il purificatore prima di riprovare, e leggi [Finestra di conferma](settings.it.md#aggiornamenti-e-finestra-di-conferma).
- **Attiva Display non si può usare.** Spegni il rilevamento luce e aspetta qualche minuto che il cloud lo confermi. (VeSync risponde con l’errore 11017000 se si cambia il display con il rilevamento luce attivo.) Sull’Eleva non è disponibile nemmeno in Sonno: scegli un’altra modalità.
- **«Questa funzione non è ancora stata provata sul tuo modello».** Vedi [Funzioni non ancora provate sul tuo modello](compatibility.it.md#funzioni-non-ancora-provate-sul-tuo-modello).
- **«Comando non riuscito o purificatore non disponibile».** Il comando può essere arrivato oppure no. Guarda il purificatore o l’app, controlla che il purificatore sia acceso e connesso, aspetta un minuto, poi riprova una sola volta.
- **Tutte le entità sono non disponibili.** Controlla nell’app VeSync che il purificatore sia connesso. Se Home Assistant si avvia quando internet o VeSync non sono raggiungibili, l’integrazione aspetta e si collega da sola; la password è ancora giusta.
- **Dopo un’interruzione di corrente il purificatore è spento.** Quando la corrente torna, l’Eleva 300X (EU) e l’EverestAir restano spenti e il timer in corso va perso. L’Eleva conserva l’impostazione «Audio muto» com’era. L’EverestAir riattiva il display e, quando lo accendi, apre la bocchetta a 75°, anche se avevi scelto diversamente. Gli altri modelli non sono stati provati.
- **Un purificatore tolto dall’account VeSync è ancora in Home Assistant.** Le sue entità sono non disponibili. Apri la pagina del dispositivo ed eliminalo dal menu. Home Assistant rifiuta finché l’account elenca ancora il purificatore, anche se non è connesso. Se lo registri di nuovo, torna da solo.
- **L’app VeSync dice «troppi tentativi», oppure tutte le entità sono diventate non disponibili durante il supporto, la discovery o la mappatura.** Disattiva le modalità supporto e discovery, ferma la mappatura se è in corso e non usare l’app per un po’. L’integrazione riprova da sola: non ricaricarla e non rifare l’accesso.

**Privacy.** Condividi solo i file di diagnostica, e leggili prima. Non condividere mai password, token di accesso o identificativi dell’account e dei dispositivi.

**Rimozione.** Elimina la voce Levoit Eleva X in Impostazioni → Dispositivi e servizi, elimina la cartella `/config/custom_components/levoit_eleva_x` e riavvia Home Assistant. Il purificatore resta nel tuo account VeSync. Per tornare a una versione precedente, rimetti la cartella che avevi salvato e riavvia.

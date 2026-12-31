# Timer

🇬🇧 [English](timer.md) · 🇮🇹 [Italiano](timer.it.md) · 🇪🇸 [Español](timer.es.md) · 🇫🇷 [Français](timer.fr.md) · 🇳🇱 [Nederlands](timer.nl.md) · 🇵🇹 [Português](timer.pt.md)

Der Timer schaltet den Luftreiniger aus. Er läuft im Luftreiniger und wirkt deshalb auch, wenn Home Assistant aus ist. Eleva, EverestAir, Vital und Vital Pet haben ihn; erprobt wurde er nur am Eleva 300X (EU) und am EverestAir `LAP-EL551S-AEUR`.

Klicken Sie auf der Seite des Luftreinigers auf **Nativer Timer**, um das Timerfenster zu öffnen. Wählen Sie Stunden und Minuten oder eine der fünf Schnellauswahl-Zeiten (30 min, 1 h, 2 h, 4 h, 8 h) und drücken Sie **Start**. Die Schnellauswahl füllt nur die Zeit aus. **Timer stoppen** bricht ihn ab. Um einen laufenden Timer zu ändern, stoppen Sie ihn und starten einen neuen. Der Luftreiniger muss eingeschaltet sein.

- Das Fenster zählt jede Sekunde herunter. **Ende des nativen Timers** zeigt, wann sich der Luftreiniger ausschaltet. **Verbleibende Zeit des nativen Timers** nennt die restlichen Sekunden, wie zuletzt vom Luftreiniger gelesen, zur Verwendung in Automationen.
- In einer Automation verwenden Sie `number.set_value` für die Timer-Entität: **1–1439** Minuten startet ihn, 0 bricht ihn ab. Solange ein Timer läuft, wird ein neuer abgelehnt: Setzen Sie den Wert zuerst auf 0.
- **Bei einem Stromausfall geht der Timer verloren.** Wenn der Strom wieder da ist, bleibt der Luftreiniger aus. Erprobt am Eleva 300X (EU) und am EverestAir.
- Öffnet sich das Fenster nicht, laden Sie die Seite neu (Strg+F5). Die normale Zahleneingabe von Home Assistant funktioniert weiterhin.
- Nach **Start** oder **Timer stoppen** kann das Fenster „Bestätigung wird abgewartet…“ zeigen. Steht dort „Der Timer wurde nicht bestätigt“, sehen Sie in der VeSync-App nach, bevor Sie es noch einmal versuchen: Der Luftreiniger hat den Befehl vielleicht erhalten. Auch eine Benachrichtigung weist darauf hin, selbst wenn eine Automation den Timer gestartet hat.

Bei **EverestAir, Vital und Vital Pet** stammt die Restzeit aus dem normalen Status des Luftreinigers, der mehrere Minuten alt sein kann. Deshalb gilt:

- Ein in der App gestarteter Timer erscheint nach etwa 3 Minuten in Home Assistant, manchmal später. Als Gesamtdauer gilt die erste gesehene Restzeit.
- Ein sehr kurzer Timer (1 bis 3 Minuten) kann enden, bevor Home Assistant ihn überhaupt sieht.
- Ein in Home Assistant gestarteter Timer kann verschwinden, wenn die Cloud ihn bis zum Ende des Bestätigungszeitraums nicht gezeigt hat. Im Luftreiniger läuft er weiter, und er erscheint wieder, sobald die Cloud ihn zeigt.
- Ein in der App gestarteter Timer lässt sich nur abbrechen, wenn der Luftreiniger genau einen Ausschalttimer meldet. Sonst wird nichts abgebrochen und eine Meldung verweist Sie auf die App.
- Lässt sich der Timer direkt nach dem Einschalten des Luftreinigers nicht starten, warten Sie einige Sekunden und versuchen Sie es erneut: Es wurde nichts gestartet.

# Einstellungen

🇬🇧 [English](settings.md) · 🇮🇹 [Italiano](settings.it.md) · 🇪🇸 [Español](settings.es.md) · 🇫🇷 [Français](settings.fr.md) · 🇳🇱 [Nederlands](settings.nl.md) · 🇵🇹 [Português](settings.pt.md)

Öffnen Sie Einstellungen → Geräte & Dienste → Levoit Eleva X → Konfigurieren. Jede Seite hat die Schaltfläche **Hauptmenü**: Sie führt zurück, ohne diese Seite zu speichern.

Es gibt sieben Seiten:

- **Cloud-Registrierung**: sich neu bei VeSync anmelden ([VeSync-Konto](#vesync-konto)).
- **Cloud-Bestätigung**: wie lange Home Assistant auf die Cloud wartet.
- **Stufennummern für Alexa**: 1, 2, 3 statt eines Prozentwerts sagen.
- **Sprache**: die Sprache der Namen, Modi und Meldungen ([so geht es](automations.de.md)).
- **Neue Versionen**: ein Hinweis, wenn es eine gibt ([so geht es](#neue-versionen-der-integration)).
- **Support und Discovery**: aufzeichnen, was geschieht, um ein Problem zu finden.
- **Funktion zuordnen (geführt)**: eine Funktion der App hinzufügen ([so geht es](support.de.md#funktionszuordnung)).

## Aktualisierungen und Bestätigungszeitraum

Öffnen Sie Konfigurieren → **Cloud-Bestätigung**. Es gibt nur einen Wert zum Einstellen, den Bestätigungszeitraum:

- **Alle 120 Sekunden** wird der vollständige Status jedes Luftreinigers gelesen. Diese Zeit legt die Integration fest; sie lässt sich nicht ändern.
- Beim **Eleva** werden Ein/Aus, Modus, Stufe, PM und Luftqualitätsindex zusätzlich alle 30 Sekunden gelesen. Eine Änderung in der App ist innerhalb von etwa 30 Sekunden zu sehen. Die übrigen Einstellungen und die Filter werden innerhalb von etwa 120 Sekunden aktualisiert, zuzüglich der Verzögerung der Cloud.
- **Einmal am Tag** fragt die Integration bei VeSync nach, ob es eine neuere Firmware gibt, mit einer einzigen Anfrage für alle Luftreiniger. Die erste wird fünf Minuten nach dem Start gesendet.
- **Bestätigungszeitraum für Befehle (Sekunden, 150–600)**: standardmäßig 240. So lange zeigt Home Assistant, was Sie verlangt haben, während die Cloud nachzieht. Endet der Zeitraum vorher, sehen Sie wieder den Wert der Cloud. Eine Benachrichtigung nennt die betroffenen Steuerungen und verschwindet von selbst, wenn die Änderung später doch noch erscheint. Wenn Sie eine Steuerung ändern und zurückstellen, bevor die Cloud die erste Änderung gezeigt hat, warten Sie das Ende des Zeitraums ab: Bis dahin zeigt Home Assistant eine Änderung aus der App möglicherweise nicht an, und beim Eleva kann **Display aktivieren** noch eine Weile nicht verfügbar sein, nachdem Sie die Lichterkennung ausgeschaltet haben.

**Der Zeitraum sollte länger sein als die Verzögerung Ihrer Cloud.** Beim EverestAir brauchte die Cloud bis zu 185 Sekunden, um eine Änderung zu zeigen. Bei einem Zeitraum von 150 Sekunden kann der alte Modus für eine Weile wieder auf dem Bildschirm erscheinen, obwohl der Luftreiniger schon gewechselt hat. Lassen Sie 240 stehen oder wählen Sie einen höheren Wert.

Hat die Cloud eine kurze Störung, bleiben die letzten Werte bis zu 90 Sekunden stehen. Danach sind die Entitäten nicht verfügbar, bis wieder eine Abfrage gelingt. Meldet VeSync zu viele Anfragen, sind sie sofort nicht verfügbar: Die Integration wartet 1 Minute, danach länger, bis zu 15 Minuten, und versucht es von selbst wieder.

## Neue Versionen der Integration

Öffnen Sie Konfigurieren → **Neue Versionen**. **Automatisch nach Updates suchen** ist zu Beginn eingeschaltet. Einmal am Tag fragt Home Assistant bei GitHub nach, ob es eine neue Version gibt, und die Entität **Update für Levoit Eleva X** zeigt es an: Sie erscheint auch unter Einstellungen → System → Updates bei denen, die sich von dort nicht installieren lassen. Es wird nichts heruntergeladen: Zum Aktualisieren folgen Sie den Schritten in der [README](../../README.de.md#aktualisieren).

Sie ist für alle gedacht, die die Dateien von Hand kopiert haben. Wenn Sie den Marketplace oder HACS verwenden, geben diese bereits Bescheid und es gibt diese Entität nicht. Die erste Prüfung erfolgt fünf Minuten nach dem Start. Wenn GitHub nicht antwortet, geschieht nichts, und Home Assistant versucht es am nächsten Tag erneut.

## Abgelaufene Anmeldung

Von Zeit zu Zeit lässt VeSync die Anmeldung ablaufen. Die Integration meldet sich von selbst neu an. Geschieht das genau, während Sie den Timer, die Stummschaltung, den Luftauslasswinkel, ECO, eine zusätzliche Funktion des Eleva, eine zugeordnete Funktion oder irgendeine Steuerung eines Vital Pet verwenden, wird der Befehl nicht wiederholt und Home Assistant zeigt: „Die VeSync-Anmeldung war abgelaufen, der Befehl wurde nicht ausgeführt. Versuchen Sie es erneut.“ Geben Sie den Befehl noch einmal. Ihr Passwort brauchen Sie nicht einzugeben. Home Assistant bittet Sie nur dann, sich neu anzumelden, wenn VeSync die automatische Anmeldung ablehnt.

## VeSync-Konto

In der VeSync-App erscheint die Integration als Gerät mit dem Namen `HA-`, gefolgt vom Namen des Home-Assistant-Administrators. Um sich neu anzumelden, drücken Sie die Taste **Erneut bei der Cloud anmelden** oder öffnen Sie Konfigurieren → **Cloud-Registrierung**, kreuzen Sie **Jetzt erneut in der Cloud registrieren** an und bestätigen Sie mit „OK“. Die Taste gehört zum Konto: Sie finden sie bei den Entitäten der Integration, nicht auf der Seite des Luftreinigers. Alte Einträge verschwinden durch eine neue Anmeldung nicht aus der Liste von VeSync. Ihr Passwort bleibt im Konfigurationseintrag von Home Assistant.

**E-Mail-Adresse, Passwort oder Land geändert?** Öffnen Sie unter Einstellungen → Geräte & Dienste → Levoit Eleva X das Drei-Punkte-Menü des Eintrags (er heißt **VeSync Cloud**) und wählen Sie **Neu konfigurieren**. Es muss dasselbe VeSync-Konto sein. Entitäten, Namen, Verlauf und Einstellungen bleiben. Für ein anderes Konto fügen Sie einen neuen Eintrag hinzu.

# Support, Discovery und Funktionszuordnung

🇬🇧 [English](support.md) · 🇮🇹 [Italiano](support.it.md) · 🇪🇸 [Español](support.es.md) · 🇫🇷 [Français](support.fr.md) · 🇳🇱 [Nederlands](support.nl.md) · 🇵🇹 [Português](support.pt.md)

## Supportmodus

Er zeichnet auf, wie die VeSync-Cloud antwortet, um die Ursache eines Problems zu finden. Er sendet keine Befehle an den Luftreiniger.

1. Öffnen Sie Konfigurieren → **Support und Discovery** und schalten Sie **Supportmodus** ein.
2. Wählen Sie, nach wie vielen Minuten er sich selbst ausschaltet: 60–240, anfangs 60. Beim Speichern wird die Integration neu geladen. Um länger aufzuzeichnen, schalten Sie den Modus aus und wieder ein: Wenn Sie die Minuten ändern, während er eingeschaltet ist, verschiebt sich das Ende nicht.
3. Tun Sie einmal das, was nicht funktioniert.
4. Öffnen Sie das Drei-Punkte-Menü des Integrationseintrags und wählen Sie **Diagnosedaten herunterladen**. Lesen Sie die Datei, bevor Sie sie weitergeben.
5. Schalten Sie den Modus aus. Der Bericht bleibt erhalten: Sie können ihn auch nach dem Ende des Modus herunterladen, bis Sie eine neue Aufzeichnung starten.

**Achtung:** VeSync begrenzt die Anfragen jedes Kontos. Eine Support- oder Discovery-Sitzung stellt mit einem Eleva etwa 360 Anfragen pro Stunde statt etwa 180. Jeder weitere Eleva kommt mit etwa 240 hinzu, jeder andere Luftreiniger mit etwa 120. In einem Versuch war das Limit nach etwa 36 Minuten erreicht, und die VeSync-App zeigte etwa 1 Std. 40 Min. lang „zu viele Versuche“. Halten Sie die Sitzungen kurz und verwenden Sie die App währenddessen so wenig wie möglich.

## Discovery-Modus und unbekannte Luftreiniger

Der **Discovery-Modus** befindet sich im selben Schritt und funktioniert wie der Supportmodus. Zusätzlich zeichnet er auf, welche Cloud-Werte sich ändern, wenn Sie etwas in der App ändern. Solange er eingeschaltet ist, hat jeder Luftreiniger eine Liste, **Discovery: in der App vorgenommene Änderung**, und eine Taste, **Discovery: Änderung markieren**: Ändern Sie etwas in der App, wählen Sie, was Sie geändert haben, und drücken Sie die Taste. Die Integration beobachtet dann 5 Minuten lang. An den Luftreiniger wird nichts gesendet.

**Unbekannte Luftreiniger.** Ein Levoit-Luftreiniger, der nicht in der Tabelle steht, erscheint nur mit Sensoren für die Werte, die er wirklich meldet, und ohne Steuerung. Ein Reparaturhinweis macht Sie darauf aufmerksam. Um bei der Unterstützung dieses Modells zu helfen, verwenden Sie den Discovery-Modus und senden Sie die Diagnosedatei. Sie können auch die [Funktionszuordnung](#funktionszuordnung) versuchen.

## Funktionszuordnung

Mit der Funktionszuordnung lernt die Integration eine Funktion der App, die in Home Assistant keine Steuerung hat. Sie ändern die Funktion in der App; die Integration sieht, was sich geändert hat, und probiert mit Ihrer Zustimmung einige Befehle. Klappt einer, bleibt auf der Seite des Luftreinigers ein Schalter oder eine Liste für diese Funktion.

Schalten Sie zum Starten den Support- und Discovery-Modus aus, öffnen Sie Konfigurieren → **Funktion zuordnen (geführt)**, kreuzen Sie die Funktion und das Kästchen für die Zustimmung an und bestätigen Sie mit „OK“. Während der Sitzung zeigt die Seite des Luftreinigers **Zuzuordnende Funktion**, **Status der Zuordnung** (dort steht, was jetzt zu tun ist) und die Tasten **Zuordnung starten**, **Ja, von HA aus testen**, **Das ist die richtige Funktion**, **Das ist nicht die richtige Funktion** und **Zuordnung abbrechen**. Sie verschwinden, wenn die Sitzung endet. Wenn Sie 10 Minuten lang nichts tun, endet die Sitzung von selbst.

- **Bisher wurde nur eine Funktion an einem echten Luftreiniger zugeordnet**: Adaptiver Start, an einem Eleva 300X.
- Sie gilt für Eleva-Modelle, Vital-Pet-Modelle und unbekannte Luftreiniger. Funktionen, die schon eine eigene Entität haben, werden nicht angeboten.
- **Wenn Sie den Namen einer Funktion selbst eingeben, wählen Sie einen neutralen**, etwa „Nachtlicht“. Der Name steht im Zuordnungsprotokoll, und das Protokoll ist zum Weitergeben gedacht: Verwenden Sie keine Namen von Personen, Räumen oder Netzwerken. Lesen Sie das Protokoll, bevor Sie es weitergeben.
- Währenddessen fragt die Integration die Cloud etwa 4-mal pro Minute ab, bis zu 35 Minuten je Funktion. Auch hier gilt das Anfragelimit von VeSync: Lassen Sie die Zuordnung nicht über lange Zeit laufen. Meldet VeSync zu viele Anfragen, stoppt die Sitzung sofort.
- Läuft währenddessen die VeSync-Anmeldung ab, stoppt die Sitzung und eine Benachrichtigung weist darauf hin. Starten Sie sie erneut.
- Endet eine Sitzung, während eine Einstellung noch verändert ist, nennt eine Benachrichtigung die Werte, die Sie in der App wieder einstellen müssen.

**Zuordnungen, die Sie schon haben:** Eine bestätigte Zuordnung behält ihre Entität. Es gibt eine Ausnahme: eine Zuordnung von Display, Displaysperre, Lichterkennung oder Stummschaltung bei einem Modell, das dafür jetzt eine eigene Entität hat. Sie funktioniert nicht mehr, und die alte Entität ist dauerhaft nicht verfügbar: Löschen Sie sie von Hand. Haben Sie die Ruhezeit als Schalter zugeordnet, bleibt der Schalter, und die neue Liste **Ruhezeit** wird nicht hinzugefügt.

**Schritt-für-Schritt-Anleitung** mit Bildern in sieben Sprachen: [geführte Funktionszuordnung](https://robertomarturano.github.io/ha-levoit-eleva-x/discovery-mapping.html?lang=de).

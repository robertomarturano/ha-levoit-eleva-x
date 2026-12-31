# Levoit Eleva X

Home-Assistant-Integration für Luftreiniger von Levoit, die über die VeSync-Cloud gesteuert werden.

🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇳🇱 [Nederlands](README.nl.md) · 🇵🇹 [Português](README.pt.md)

> An echten Luftreinigern erprobt: **Eleva 300X** `LAP-C341S-WEU` und **EverestAir** `LAP-EL551S-AEUR`. Alle anderen Modelle finden Sie unter [Unterstützte Luftreiniger](docs/guides/compatibility.de.md). Home Assistant 2026.7.0 oder neuer.

## Was sie bietet

- **Lüfter**: Ein- und Ausschalten, Stufen und Modi Ihres Modells.
- **Messwerte**: PM 1.0, PM 2.5, PM 10, Luftqualität und Lebensdauer der Filter.
- **Einstellungen**: Display, Displaysperre, Lichterkennung, Stummschaltung, Luftauslasswinkel und die zusätzlichen Funktionen des Eleva.
- **Timer** des Luftreinigers selbst: Er funktioniert auch, wenn Home Assistant ausgeschaltet ist.
- **Funktionszuordnung**: ergänzt eine Funktion der App, die die Integration noch nicht kennt.

Was Sie sehen, hängt von den Funktionen Ihres Modells ab: Sie stehen in der [Modelltabelle](docs/guides/compatibility.de.md).

## Was Sie damit tun können

- Den Luftreiniger bei schlechter Luft schneller und nachts leise laufen lassen.
- Ihn nach einer bestimmten Zeit ausschalten, auch wenn Home Assistant aus ist.
- PM-Werte und Luftqualität über die Zeit verfolgen und Räume vergleichen.
- Einen Hinweis bekommen, bevor ein Filter verbraucht ist.
- Ein Dashboard und einen Sprachassistenten für den Luftreiniger und den Rest des Hauses verwenden.

Fertige Automationen stehen unter [Beispiele für Automationen](docs/guides/automations.de.md#beispiele-für-automationen).

## Installieren und aktualisieren

Sie brauchen Home Assistant 2026.7.0 oder neuer, eine Internetverbindung und einen Luftreiniger, der bereits in der VeSync-App hinzugefügt ist, über ein Konto mit E-Mail-Adresse und Passwort. Suchen Sie vor dem Start den genauen Code Ihres Luftreinigers in der [Modelltabelle](docs/guides/compatibility.de.md#modelle-und-funktionen).

### 1. Die Integration herunterladen

[![Levoit Eleva X](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=robertomarturano&repository=ha-levoit-eleva-x&category=integration)

**Home Assistant 2026.11 oder neuer, mit dem Marketplace:**

1. Drücken Sie die Schaltfläche oben und bestätigen Sie. Oder öffnen Sie Einstellungen → Marketplace → **Über Link hinzufügen** und geben Sie `https://github.com/robertomarturano/ha-levoit-eleva-x` ein. Home Assistant kann Sie auffordern, ein GitHub-Konto zu verbinden.
2. Öffnen Sie **Levoit Eleva X** und drücken Sie **Installieren**. Beim ersten Mal bittet Home Assistant Sie, einen Hinweis zu den Risiken von Community-Projekten zu akzeptieren.
3. Starten Sie Home Assistant neu.

**Home Assistant 2026.7 bis 2026.10, mit bereits installiertem HACS:**

Verwenden Sie dieselbe Schaltfläche oder fügen Sie `https://github.com/robertomarturano/ha-levoit-eleva-x` in HACS als benutzerdefiniertes Repository vom Typ Integration hinzu. Laden Sie dann **Levoit Eleva X** herunter und starten Sie Home Assistant neu.

**Von Hand, ohne Marketplace und HACS:**

1. Laden Sie `levoit_eleva_x-X.Y.Z-install.zip` aus der [neuesten Version](https://github.com/robertomarturano/ha-levoit-eleva-x/releases/latest) herunter.
2. Sichern Sie den Ordner `/config/custom_components/levoit_eleva_x`, falls er schon vorhanden ist.
3. Entpacken Sie das ZIP so, dass `/config/custom_components/levoit_eleva_x/manifest.json` vorhanden ist.
4. Starten Sie Home Assistant neu und laden Sie die Browserseite neu (Strg+F5).

### 2. Das VeSync-Konto verbinden

Öffnen Sie Einstellungen → Geräte & Dienste → **Integration hinzufügen**, wählen Sie **Levoit Eleva X** und geben Sie diese drei Werte ein:

- **E-Mail-Adresse**: die Adresse Ihres VeSync-Kontos.
- **Passwort**: das Passwort desselben Kontos.
- **Land**: das Land, das im VeSync-Konto gewählt ist. Vorgeschlagen wird das in Home Assistant eingestellte. Es bestimmt, welcher VeSync-Server verwendet wird.

Ihre Luftreiniger erscheinen mit ihren Entitäten. Welche Sie sehen und wozu sie dienen, steht unter [Steuerung](docs/guides/controls.de.md). Wenn etwas nicht verfügbar ist, lesen Sie [Probleme](docs/guides/problems.de.md).

Wenn das Formular einen Fehler zeigt:

- **„Authentifizierung fehlgeschlagen“**: Prüfen Sie Adresse und Passwort, indem Sie sich in der VeSync-App anmelden. Die Zwei-Faktor-Authentifizierung wird nicht unterstützt: Ist sie in Ihrem VeSync-Konto eingeschaltet, schalten Sie sie aus.
- **„Verbindung zu VeSync nicht möglich oder Anfragelimit der Cloud erreicht“**: Das Passwort kann trotzdem richtig sein. Warten Sie einige Minuten und versuchen Sie es erneut.
- **„Kein unterstützter Levoit-Luftreiniger gefunden“**: Prüfen Sie das Land und ob der Luftreiniger in diesem Konto und in der [Tabelle](docs/guides/compatibility.de.md#modelle-und-funktionen) steht.

Home Assistant kann den Luftreiniger auch selbst finden, wenn er mit einem Namen, der mit `levoit-` beginnt, demselben Netzwerk beitritt. Die Integration erscheint dann unter den gefundenen Integrationen; die drei Werte geben Sie trotzdem ein. Das wurde noch nicht erprobt.

### Aktualisieren

- **Mit dem Marketplace oder HACS:** Das Update erscheint in den Einstellungen. Installieren Sie es und starten Sie Home Assistant neu.
- **Von Hand:** Wiederholen Sie die Schritte mit der neuen ZIP-Datei. Lesen Sie in beiden Fällen zuerst das [Änderungsprotokoll](CHANGELOG.md).

**Warum ein GitHub-Konto:** Diese Integration wird über ihre Adresse hinzugefügt, deshalb fragt Home Assistant bei GitHub nach, ob es eine neue Version gibt. Sie verbinden Ihr kostenloses Konto nur einmal, und Home Assistant liest nur öffentliche Informationen. Wenn Sie die Verbindung trennen, funktioniert die Integration weiter, aber Sie erhalten keine Hinweise auf Updates mehr. Mit der ZIP-Datei ist kein Konto nötig: Die Integration sucht selbst einmal am Tag nach einer neuen Version ([so geht es](docs/guides/settings.de.md#neue-versionen-der-integration)).

Behalten Sie beim Aktualisieren den vorhandenen Eintrag: Namen, Entitäts-IDs und Einstellungen bleiben erhalten. Ein neuer Luftreiniger, den Sie in der VeSync-App hinzufügen, erscheint von selbst in Home Assistant, meist innerhalb einer Minute.

### Zu einer früheren Version zurückkehren

- **Mit dem Marketplace:** Öffnen Sie **Levoit Eleva X**, wählen Sie im Menü **Andere Version installieren** und starten Sie Home Assistant neu.
- **Von Hand:** Stellen Sie den gesicherten Ordner wieder her und starten Sie Home Assistant neu.

### Entfernen

1. Löschen Sie den Eintrag **Levoit Eleva X** unter Einstellungen → Geräte & Dienste.
2. Drücken Sie im Marketplace **Deinstallieren**, entfernen Sie sie aus HACS oder löschen Sie den Ordner `/config/custom_components/levoit_eleva_x`.
3. Starten Sie Home Assistant neu. Der Luftreiniger bleibt in Ihrem VeSync-Konto.

## Bekannte Einschränkungen

- Die Integration funktioniert nur über das Internet: Fällt die VeSync-Cloud oder Ihr Anschluss aus, ist keine Steuerung möglich. Eine lokale Steuerung gibt es nicht.
- VeSync veröffentlicht dafür keine offizielle Schnittstelle. Eine Änderung durch VeSync kann die Integration lahmlegen.
- Eine Änderung kann erst nach einigen Minuten erscheinen ([warum](docs/guides/settings.de.md#aktualisierungen-und-bestätigungszeitraum)).
- VeSync begrenzt die Anfragen jedes Kontos; App und Integration teilen sich diese Grenze.
- Nur Luftreiniger werden unterstützt. Luftbefeuchter, Ventilatoren, Steckdosen und andere VeSync-Produkte werden ignoriert; möglicherweise unterstützt sie die offizielle VeSync-Integration. Wenn Sie beide Integrationen mit demselben Konto verwenden, erscheint jeder Luftreiniger zweimal, und die Anfragen beider zählen für dasselbe Limit. Ein Gerät in einer der beiden zu deaktivieren, verringert die Anfragen dieser Integration nicht.
- Die Zeiten der Ruhezeit und die automatische Reinigung der Vital-Pet-Modelle gibt es nur in der App.

## Dokumentation

Alle Seiten stehen im [Inhaltsverzeichnis](docs/README.de.md): Steuerung, Timer, Einstellungen, Alexa, Automationen, Funktionszuordnung, Probleme und Entfernen.

## Lizenz

Kostenlose Nutzung für nicht kommerzielle Zwecke, auch zum Ändern und Weitergeben, gemäß der [PolyForm Noncommercial License 1.0.0](LICENSE). Für die kommerzielle Nutzung ist die schriftliche Genehmigung des Autors, Roberto Marturano, erforderlich. Die Schriftart der Flaggen in `frontend/assets` hat eine eigene Lizenz, die OFL.

## Danksagung

An die Autoren von [pyvesync](https://github.com/webdjoe/pyvesync) (MIT-Lizenz), der Bibliothek, über die diese Integration mit VeSync kommuniziert. Es ist ein eigenes Projekt: Probleme dieser Integration werden hier gemeldet, nicht dort.

Unabhängiges Projekt, weder von Levoit oder VeSync entwickelt noch unterstützt: siehe [Haftungsausschluss](DISCLAIMER.md).

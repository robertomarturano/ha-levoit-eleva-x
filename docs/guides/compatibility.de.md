# Unterstützte Luftreiniger

🇬🇧 [English](compatibility.md) · 🇮🇹 [Italiano](compatibility.it.md) · 🇪🇸 [Español](compatibility.es.md) · 🇫🇷 [Français](compatibility.fr.md) · 🇳🇱 [Nederlands](compatibility.nl.md) · 🇵🇹 [Português](compatibility.pt.md)

Die Integration arbeitet über die VeSync-Cloud, mit demselben Konto wie die VeSync-App. Sie erkennt einen Luftreiniger an seinem genauen Modellcode. Home Assistant zeigt den Code auf der Seite des Luftreinigers als Modell an.

## Modelle und Funktionen

<!-- supported models -->

| Modell | Stufen und Modi | Weitere Funktionen | Modellprüfung |
| --- | --- | --- | --- |
| **Eleva 300X** `LAP-C341S-WEU` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Stummschaltung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Geprüft. Erprobt: Ein/Aus, Modus, Lüfterstufe, Display aktivieren, Displaysperre, Lichterkennung, Stummschaltung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring |
| **Eleva 300X** `LAP-C341S-WUSZ` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **Eleva 300X** `LAP-C341S-WJP`, `LAP-C341S-WAAR` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Stummschaltung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **Eleva C312S** `LAP-C312S-WEUR` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Stummschaltung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **Eleva C312S** `LAP-C312S-WUSZ` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **Eleva C342S** `LAP-C342S-WUSR` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit | Nicht geprüft |
| **Eleva 500X** `LAP-C511S-WEU` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Stummschaltung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **Eleva 500X** `LAP-C511S-WUS`, `LAP-C512S-WUS` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **Eleva 500Z** `LAP-C541S-WEU` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Stummschaltung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **Eleva 500Z** `LAP-C542S-WUS` | 3 Stufen; Manuell, Automatisch, Schlafmodus, Turbo | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer, Automatikprofil, Adaptiver Start, Dynamisch manuell, Dynamischer Schlaf, Ruhezeit, Leuchtring | Nicht geprüft |
| **EverestAir** `LAP-EL551S-AEUR` | 3 Stufen; Schlafmodus, Manuell, Automatisch, Turbo, ECO | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer, Luftauslasswinkel | Geprüft. Erprobt: Ein/Aus, Modus, Lüfterstufe, Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer, Luftauslasswinkel, ECO |
| **EverestAir** `LAP-EL551S-AUS`, `LAP-EL551S-WEU`, `LAP-EL551S-WUS` | 3 Stufen; Schlafmodus, Manuell, Automatisch, Turbo, ECO | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer, Luftauslasswinkel | Nicht geprüft |
| **Vital 100S** `LAP-V102S-AASR`, `LAP-V102S-WUS`, `LAP-V102S-WEU`, `LAP-V102S-AUSR`, `LAP-V102S-WJP`, `LAP-V102S-AJPR`, `LAP-V102S-AEUR` | 4 Stufen; Schlafmodus, Manuell, Automatisch, Haustiere | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer | Nicht geprüft |
| **Vital 200S** `LAP-V201S-AASR`, `LAP-V201S-WJP`, `LAP-V201S-WEU`, `LAP-V201S-WUS`, `LAP-V201-AUSR`, `LAP-V201S-AUSR`, `LAP-V201S-AEUR` | 4 Stufen; Schlafmodus, Manuell, Automatisch, Haustiere | Display aktivieren, Displaysperre, Lichterkennung, Nativer Timer | Nicht geprüft |
| **Vital Pet** `LAP-P201S-WUS` | 3 Stufen; Manuell, Schlafmodus, Geruchsschutz leise, Geruchsschutz ausgewogen, Geruchsschutz stark | Display aktivieren, Displaysperre, Stummschaltung, Nativer Timer | Nicht geprüft |
| **Vital Pet Pro** `LAP-P501S-WUSR`, `LAP-P501S-AUSR`, `LAP-P501S-AUKR`, `LAP-P501S-AJPR`, `LAP-P501S-AASR` | 3 Stufen; Manuell, Schlafmodus, Geruchsschutz leise, Geruchsschutz ausgewogen, Geruchsschutz stark | Display aktivieren, Displaysperre, Stummschaltung, Nativer Timer | Nicht geprüft |
| **Core 200S** `Core200S`, `LAP-C201S-AUSR`, `LAP-C202S-WUSR` | 3 Stufen; Schlafmodus, Manuell | Display aktivieren, Displaysperre, Nachtlicht | Nicht geprüft |
| **Core 300S** `Core300S`, `LAP-C301S-WJP`, `LAP-C302S-WUSB`, `LAP-C301S-WAAA`, `LAP-C302S-WGC` | 3 Stufen; Schlafmodus, Manuell, Automatisch | Display aktivieren, Displaysperre | Nicht geprüft |
| **Core 400S** `Core400S`, `LAP-C401S-WJP`, `LAP-C401S-WUSR`, `LAP-C401S-WAAA`, `LAP-C401S-WAEA` | 4 Stufen; Schlafmodus, Manuell, Automatisch | Display aktivieren, Displaysperre | Nicht geprüft |
| **Core 600S** `Core600S`, `LAP-C601S-WUS`, `LAP-C601S-WUSR`, `LAP-C601S-WEU` | 4 Stufen; Schlafmodus, Manuell, Automatisch | Display aktivieren, Displaysperre | Nicht geprüft |
| **LV131S** `LV-PUR131S` | 3 Stufen; Schlafmodus, Manuell, Automatisch | Display aktivieren | Nicht geprüft |
| **LV131S** `LV-RH131S-WM`, `LV-RH131S` | 3 Stufen; Schlafmodus, Manuell, Automatisch | Display aktivieren, Displaysperre | Nicht geprüft |
| **Sprout Air** `LAP-B851S-WEU`, `LAP-B851S-WNA`, `LAP-B851S-AEUR`, `LAP-B851S-AUS`, `LAP-B851S-WUS`, `LAP-BAY-MAX01S` | 3 Stufen; Schlafmodus, Manuell, Automatisch | Display aktivieren, Displaysperre | Nicht geprüft |

<!-- end of supported models -->

- **Stufen und Modi** steuern Sie über die Ventilator-Entität. Die weiteren Funktionen sind eigene Entitäten auf der Seite des Luftreinigers.
- Messwerte und Filterlebensdauer erscheinen bei jedem Modell, das sie meldet. Fehlt ein Sensor, meldet der Luftreiniger diesen Wert nicht. Nur [Gemeldeter Einschaltzustand](#wozu-gemeldeter-einschaltzustand-dient) wird bei den Modellen der Tabelle deaktiviert angelegt.
- Ein Levoit-Luftreiniger, dessen Code nicht in der Tabelle steht, erscheint nur mit Sensoren: siehe [Unbekannte Luftreiniger](support.de.md#discovery-modus-und-unbekannte-luftreiniger).

## Was „Modellprüfung“ bedeutet

Jedes Modell der Tabelle hat einen Diagnosesensor namens **Modellprüfung**. Er sagt, wie viel von genau diesem Modell an einem echten Luftreiniger erprobt wurde:

- **Geprüft**: Jede Funktion der Tabelle wurde erprobt.
- **Teilweise geprüft**: Einige Funktionen wurden erprobt. Die Tabelle nennt sie nach „Erprobt“.
- **Nicht geprüft**: An diesem Modell wurde nichts erprobt. Die Befehle stammen aus der VeSync-App, aus der Bibliothek der Integration oder aus Aufzeichnungen anderer Personen. Vielleicht funktionieren sie, aber niemand hat es geprüft.

Heute sind zwei Modelle erprobt, beide sind geprüft:

- **Eleva 300X, `LAP-C341S-WEU`**: Erprobt wurden Ein/Aus, Modi, Stufen, Display, Displaysperre, Lichterkennung, Stummschaltung und Timer. Auch die sechs [zusätzlichen Funktionen des Eleva](controls.de.md#zusätzliche-funktionen-des-eleva) wurden erprobt, Adaptiver Start über die Zuordnung; die Ruhezeit wurde mit **Nach Umgebungslicht** und **Aus** erprobt, nicht mit **Nach Zeitplan**.
- **EverestAir, `LAP-EL551S-AEUR`**: Erprobt wurden Ein/Aus, die drei Stufen, der Schlafmodus, Turbo, Automatisch, Display, Lichterkennung, Timer, Luftauslasswinkel (45 und 90 Grad), ECO und Displaysperre. Alles, was in der Tabelle steht, wurde erprobt.

Zwei Luftreiniger mit gleichem Namen, aber verschiedenen Codes gelten als verschiedene Modelle.

**Von den Neuerungen der Version 0.9.0 wurden bisher nur der Timer, der Luftauslasswinkel und ECO des EverestAir `LAP-EL551S-AEUR` sowie die sechs zusätzlichen Funktionen des Eleva 300X `LAP-C341S-WEU` an einem Luftreiniger erprobt.** Neu sind die übrigen Eleva-Modelle, Vital Pet und Vital Pet Pro, ein Code des Core 400S (`LAP-C401S-WAEA`), die sechs zusätzlichen Funktionen des Eleva, ECO, der Luftauslasswinkel und der Timer bei anderen Modellen als dem Eleva.

## Wozu „Gemeldeter Einschaltzustand“ dient

Der Diagnosesensor **Gemeldeter Einschaltzustand** sagt nur, ob der Luftreiniger laut der letzten Cloud-Abfrage ein- oder ausgeschaltet ist; direkt nach einem Befehl aus Home Assistant zeigt er schon den neuen Zustand. Er steuert nichts und verursacht keine zusätzlichen Cloud-Anfragen. Gedacht ist er für unbekannte Luftreiniger, die keine Ventilator-Entität haben: Dort zeigt nur er, ob sie eingeschaltet sind. Bei den Modellen der Tabelle zeigt das schon der Ventilator, deshalb wird der Sensor deaktiviert angelegt. Sie können ihn in seinen Einstellungen aktivieren: Home Assistant lädt die Integration dann nach etwa 30 Sekunden neu.

## Funktionen, die an Ihrem Modell noch nicht erprobt wurden

Sie können sie wie die anderen verwenden. Lehnt VeSync oder der Luftreiniger den Befehl ab, zeigt Home Assistant: „Der Befehl ist fehlgeschlagen. Diese Funktion wurde an Ihrem Modell noch nicht erprobt: siehe Anleitung.“ Was zu tun ist:

1. Prüfen Sie, ob der Luftreiniger eingeschaltet und online ist und ob die VeSync-App dieselbe Funktion zeigt.
2. Versuchen Sie es nach einigen Minuten noch einmal. Wird der Befehl wieder abgelehnt, lassen Sie es dabei und verwenden Sie für diese Funktion die App.
3. Sehen Sie in der App oder am Luftreiniger nach, ob sich etwas geändert hat.

Wenn Sie helfen möchten, senden Sie einen Bericht. Melden Sie auch, wenn eine Funktion klappt: Nur so gilt sie später als geprüft.

1. Schalten Sie den **Supportmodus** für die kürzeste Zeit ein ([so geht es](support.de.md#supportmodus)) und geben Sie den Befehl noch einmal.
2. Öffnen Sie Einstellungen → Geräte & Dienste → Levoit Eleva X, öffnen Sie das Drei-Punkte-Menü des Integrationseintrags und wählen Sie **Diagnosedaten herunterladen**. Wenn Sie die [Funktionszuordnung](support.de.md#funktionszuordnung) verwendet haben, laden Sie auch die Diagnosedaten auf der Seite des Luftreinigers herunter: Diese Datei enthält das Zuordnungsprotokoll.
3. **Lesen Sie die Datei, bevor Sie sie weitergeben.** Sie enthält keine Passwörter, Kontodaten oder Gerätekennungen, aber Home Assistant fügt eigene Angaben hinzu, etwa die Zeitzone und die Liste der benutzerdefinierten Komponenten.
4. Schreiben Sie den Modellcode dazu, was Sie gedrückt haben und was App und Luftreiniger gezeigt haben.

Erstellen Sie danach eine Meldung mit einem der [Formulare des Projekts](https://github.com/robertomarturano/ha-levoit-eleva-x/issues/new/choose). Die Seite ist öffentlich: Hängen Sie nur eine Datei an, die Sie gelesen haben.

## Versionen von Home Assistant

Von 2026.7.0 bis zur aktuellen stabilen Version. Die vollständigen Tests mit einer simulierten Cloud bestehen mit 2026.7.0, 2026.7.4, 2026.8.3, 2026.9.4, 2026.10.4, 2026.11.3 und 2026.12.4 sowie mit pyvesync 3.4.2, 3.5.1, 3.6.0 und 3.7.0. Die Luftreiniger wurden mit Home Assistant 2026.12.3 und pyvesync 3.4.2 erprobt.

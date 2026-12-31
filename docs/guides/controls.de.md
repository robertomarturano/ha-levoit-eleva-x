# Steuerung

🇬🇧 [English](controls.md) · 🇮🇹 [Italiano](controls.it.md) · 🇪🇸 [Español](controls.es.md) · 🇫🇷 [Français](controls.fr.md) · 🇳🇱 [Nederlands](controls.nl.md) · 🇵🇹 [Português](controls.pt.md)

Nach einem Befehl kann die Cloud einige Minuten brauchen, bis sie den neuen Zustand zeigt. Bis dahin sieht das Bedienelement aus wie immer und zeigt, was Sie verlangt haben ([Bestätigungszeitraum](settings.de.md#aktualisierungen-und-bestätigungszeitraum)). Die Integration wiederholt einen Befehl nicht von selbst, mit einer Ausnahme: War die VeSync-Anmeldung abgelaufen, meldet sie sich neu an und sendet den Befehl noch einmal. Welche Befehle nie wiederholt werden, steht unter [Abgelaufene Anmeldung](settings.de.md#abgelaufene-anmeldung).

## Stufe und Modus

- Wenn Sie eine Stufe wählen, wechselt der Luftreiniger zu **Manuell**. Ist der Eleva ausgeschaltet, schaltet ihn die Wahl einer Stufe oder eines Modus auch ein.
- **Stufen und Turbo**: Beim Eleva und beim EverestAir hat der Schieberegler die Stufen 1, 2 und 3 (33, 66 und 100 %), wie in der App. Turbo ist ein Modus, stärker als Stufe 3, und zeigt keinen Prozentwert; beim Eleva zeigt der Sensor „Aktuelle Lüfterstufe“ dann 4. „Ventilatordrehzahl verringern“ führt von Turbo zu Stufe 3. Solange die Stufe unbekannt ist, zum Beispiel einige Minuten nach der Wahl von „Automatisch“ oder „Schlafmodus“, schaltet „Ventilatordrehzahl verringern“ den Luftreiniger aus. Bis Version 0.9.0 war 100 % beim Eleva Turbo: Eine Automation, die das für Turbo nutzte, muss jetzt den Modus `turbo` wählen.
- Bei Modellen mit vier Stufen hat der Schieberegler 25, 50, 75 und 100 %. Im Modus Turbo bewirkt „Ventilatordrehzahl erhöhen“ nichts.
- **ECO** (nur EverestAir) ist Automatisch mit dem Energiesparprofil der App. Sie wählen es in der Modusliste des Ventilators. Wird ECO abgelehnt, kann der Luftreiniger in Automatisch bleiben. Wenn Sie danach **Automatisch** wählen, wird ECO beendet. Ein anderes Profil, das Sie in der App gewählt haben, bleibt unberührt. Am EverestAir `LAP-EL551S-AEUR` erprobt.
- **Haustiere** (Vital) und die drei Geruchsschutz-Modi (Vital Pet, Vital Pet Pro) sind die der App. Die automatische Reinigung der Vital Pet ist nicht verfügbar. Nicht an einem Luftreiniger erprobt.
- Der Eleva hat außerdem zwei Sensoren. **Aktueller Modus** zeigt Aus, Manuell, Automatisch, Schlafmodus oder Turbo. **Aktuelle Lüfterstufe** ist die Stufe, auf der der Lüfter wirklich läuft: 1 bis 3, bei Turbo 4; ist der Luftreiniger ausgeschaltet, ist der Wert 0 oder unbekannt.

## Luftauslasswinkel (EverestAir)

Wählen Sie 45°, 60°, 75° oder 90°. Der Luftreiniger muss eingeschaltet sein: Home Assistant schaltet ihn nicht für Sie ein und weist Sie darauf hin. 45° und 90° wurden am EverestAir `LAP-EL551S-AEUR` erprobt.

## Display und Lichterkennung

Solange die **Lichterkennung** eingeschaltet ist, entscheidet der Luftreiniger selbst über das Display. Deshalb lässt sich **Display aktivieren** erst verwenden, wenn die Lichterkennung aus ist. Beim Eleva ist die Steuerung nicht verfügbar, bis die Cloud das bestätigt; bei EverestAir und Vital wird der Befehl mit einer Meldung abgelehnt. Im Schlafmodus lässt sich das Display des Eleva gar nicht ändern, wie in der App. Die Integration schaltet die Lichterkennung nicht für Sie aus. Die **Displaysperre** sperrt die Tasten am Luftreiniger.

Bei den Vital Pet werden Display und Sperre zusammen mit anderen Einstellungen gesendet, die aus dem letzten Status kopiert werden. Hat der Luftreiniger sie nicht gemeldet, wird nichts gesendet und eine Meldung weist darauf hin. Versuchen Sie es nach der nächsten Aktualisierung noch einmal.

## Stummschaltung

Ist sie eingeschaltet, gibt der Luftreiniger keine Töne aus. Der Luftreiniger muss bereits eingeschaltet sein. Einige Minuten nach einer Änderung, bis die Cloud sie bestätigt, wird die gegenteilige Änderung mit einer Meldung abgelehnt. Nicht jeder Eleva hat diese Steuerung: siehe [Tabelle](compatibility.de.md#modelle-und-funktionen).

## Nachtlicht (Core 200S)

Das kleine Licht des Luftreinigers: Ein, Gedimmt oder Aus. Nicht an einem Luftreiniger erprobt.

## Zusätzliche Funktionen des Eleva

Diese sechs Funktionen der App brauchen keine Zuordnung mehr: Sie stehen auf der Seite des Luftreinigers bei den Konfigurationsentitäten. **Am 300X (EU) wurden alle sechs von Home Assistant aus erprobt**, Adaptiver Start mit dem Schalter aus der Zuordnung; **Nach Zeitplan** bei der Ruhezeit wurde nicht erprobt.

| Funktion | Was Sie wählen können |
| --- | --- |
| **Automatikprofil** | Täglicher Komfort, Gezielte Luftreinigung, Erweiterte Pflege |
| **Adaptiver Start** | an / aus |
| **Dynamisch manuell** | an / aus |
| **Dynamischer Schlaf** | an / aus |
| **Leuchtring** (nicht bei `LAP-C342S-WUSR`) | Hell, Gedimmt |
| **Ruhezeit** | Aus, Nach Umgebungslicht, Nach Zeitplan |

- **Beginn und Ende der Ruhezeit stellen Sie in der VeSync-App ein.** Home Assistant zeigt die Zeiten nicht an und sendet sie unverändert zurück. Meldet der Luftreiniger keine gültigen Zeiten, wird **Nach Zeitplan** abgelehnt und eine Meldung fordert Sie auf, sie in der App einzustellen. Auch **Aus** kann abgelehnt werden, wenn in der App eine Ruhezeit nach Zeitplan ohne gültige Zeiten eingestellt ist.
- Das Profil und die drei Schalter werden immer gemeinsam gesendet. Vor einer Änderung liest die Integration den Luftreiniger neu und sendet die anderen Werte unverändert zurück. Fehlt einer, wird nichts gesendet und eine Meldung weist darauf hin.
- Warten Sie nach einer Änderung in der App einige Minuten, bevor Sie eine dieser Funktionen in Home Assistant ändern: Die Cloud zeigt vielleicht noch die alten Werte.
- **Das Automatikprofil lässt sich nur ändern, wenn der Luftreiniger im Modus Automatisch läuft.** In den anderen Modi und im ausgeschalteten Zustand ist es nicht verfügbar: Eine Automation muss zuerst Automatisch wählen.
- **„Dynamisch manuell“ lässt sich nur ändern, wenn der Luftreiniger im Modus Manuell läuft (nicht im Modus Turbo), „Dynamischer Schlaf“ nur, wenn er im Schlafmodus läuft.** In allen anderen Fällen ist die jeweilige Einstellung nicht verfügbar: Eine Automation muss zuerst den passenden Modus wählen. Die Einstellung selbst bleibt, wie sie war.
- **Im Schlafmodus lassen sich Leuchtring, Display und Stummschaltung des Eleva nicht ändern**, wie in der VeSync-App: Die drei Steuerungen sind nicht verfügbar, bis ein anderer Modus gewählt wird.
- Haben Sie eine dieser Funktionen schon zugeordnet, bleibt Ihre Entität mit Name und Verlauf erhalten, und die neue wird nicht hinzugefügt.

## Messwerte

Die PM-Sensoren messen in µg/m³. **Luftqualitätsindex des Geräts** (Eleva) ist die Zahl, die der Luftreiniger liefert. **Luftqualitätsstufe** ist seine Bewertung: beim Eleva in Worten (Optimal, Mäßig, Schlecht, Sehr schlecht), bei den anderen Modellen als Zahl von 1 (am besten) bis 4 (am schlechtesten). Ein fehlender oder unmöglicher Wert wird als unbekannt angezeigt, nie als erfundene Zahl. Die Filtersensoren zeigen, wie viel Prozent übrig sind: **HEPA-Filterlebensdauer** und **Aktivkohlefilter-Lebensdauer** beim Eleva, **Filterlebensdauer** bei den anderen Modellen. Jedes Modell hat nur die Sensoren für die Werte, die es meldet.

Zu jedem PM-Wert gibt es auch einen Sensor in Worten: **PM 1.0 · Qualität**, **PM 2.5 · Qualität** und **PM 10 · Qualität**. Sie folgen den Bereichen unten, die für diese Integration gewählt wurden und kein amtlicher Luftqualitätsindex sind.

| PM | Hervorragend | Mäßig | Schlecht | Sehr schlecht |
| --- | --- | --- | --- | --- |
| PM 1.0 | 0–4 | 5–42 | 43–76 | ≥77 |
| PM 2.5 | 0–5 | 6–50 | 51–90 | ≥91 |
| PM 10 | 0–15 | 16–120 | 121–195 | ≥196 |

## Vorfilter, Licht und Firmware

Diese Sensoren erscheinen nur, wenn der Luftreiniger oder VeSync den Wert meldet. **Verbleibende Filtertage**, **Umgebungslicht** und **Firmware** wurden am Eleva 300X (EU) erprobt. Die App zeigt **Vorfilter-Lebensdauer** nicht an, ein Vergleich war deshalb nicht möglich.

- **Vorfilter-Lebensdauer** (Eleva): wie viel Prozent nach der Berechnung von VeSync übrig sind, bis Sie sich um den Vorfilter kümmern müssen.
- **Verbleibende Filtertage** (Eleva): die Nutzungstage, die nach der Schätzung von VeSync übrig sind. Die Zahl sinkt mit der Nutzung, nicht jeden Tag um eins.
- **Umgebungslicht** (Eleva, EverestAir und Vital): „Licht erkannt“, wenn der Luftreiniger Licht im Raum erkennt, „Kein Licht“, wenn der Raum dunkel ist. Ist **Lichterkennung** ausgeschaltet, ist der Wert unbekannt, weil der Luftreiniger ihn nicht mehr aktualisiert. Bis eine Änderung zu sehen ist, können einige Minuten vergehen; Licht, das nur wenige Minuten brennt, wird möglicherweise nicht erkannt. Bei der Erprobung am EverestAir meldete dieser Sensor immer „Licht erkannt“, auch im Dunkeln: Verlassen Sie sich bei diesem Modell nicht darauf.
- **Firmware**: weist Sie darauf hin, wenn VeSync eine neuere Firmware für den Luftreiniger anbietet. Hat der Luftreiniger zwei Firmwares, steht die Version der zweiten in Klammern, wie in der App. Installiert wird nichts: Aktualisieren Sie den Luftreiniger in der VeSync-App. Danach kann der Hinweis noch bis zu einem Tag stehen bleiben.

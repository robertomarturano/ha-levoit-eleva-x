# Sprachen und Automationen

🇬🇧 [English](automations.md) · 🇮🇹 [Italiano](automations.it.md) · 🇪🇸 [Español](automations.es.md) · 🇫🇷 [Français](automations.fr.md) · 🇳🇱 [Nederlands](automations.nl.md) · 🇵🇹 [Português](automations.pt.md)

Öffnen Sie Konfigurieren → **Sprache**. Mit „Automatisch“ richtet sich die Integration nach der Sprache von Home Assistant. Wenn Sie English, Italiano, Español (España), Français, Deutsch, Nederlands oder Português (Portugal) wählen, verwenden Namen, Modi, Meldungen und Timerfenster der Integration diese Sprache. Die Menüs von Home Assistant behalten die Sprache Ihres Profils. Von Ihnen geänderte Namen und Entitäts-IDs bleiben unberührt.

Verwenden Sie in Automationen die internen Namen der Modi, die in jeder Sprache gleich sind: `manual`, `auto`, `sleep`, `turbo`, `eco`, `pet`, `odor_quiet`, `odor_balanced`, `odor_performance`. Für den Timer verwenden Sie `number.set_value`, in Minuten. Für ECO verwenden Sie `fan.set_preset_mode` mit `eco`. Für den Luftauslasswinkel verwenden Sie `select.select_option` mit `45`, `60`, `75` oder `90`. Für das Automatikprofil verwenden Sie `daily_comfort`, `focused_purification`, `advanced_care`, für den Leuchtring `bright`, `dimmed`, für die Ruhezeit `off`, `light`, `scheduled`, ebenfalls mit `select.select_option`. Bis Version 0.9.10 verwendeten Automatikprofil und Leuchtring die auf dem Bildschirm gezeigten Wörter: Automationen, Skripte, Szenen und Dashboard-Karten mit diesen Wörtern müssen geändert werden.

Verwenden Sie in Auslösern und Bedingungen diese Werte:

- **PM-Qualitätssensoren**: `excellent`, `fair`, `poor`, `very_poor`. **Luftqualitätsstufe**: `1`, `2`, `3`, `4`, von der besten zur schlechtesten.
- **Aktueller Modus** (Eleva): `off`, `manual`, `auto`, `sleep`, `turbo`. Bei jedem Modell steht der Modus auch im Attribut `preset_mode` des Ventilators.
- **Nativer Timer**: Das Attribut `timer_active` ist wahr, solange ein Timer läuft; `timer_ends_at` nennt sein Ende. **Verbleibende Zeit des nativen Timers** ist 0, wenn kein Timer läuft.
- **Nachtlicht** (Core 200S): `on`, `dim`, `off`, mit `select.select_option`.

Sehen Sie in der Sprachliste Buchstaben statt Flaggen, laden Sie die Seite neu (Strg+F5).

## Beispiele für Automationen

Erstellen Sie unter Einstellungen → Automationen & Szenen eine Automation, wählen Sie in ihrem Menü **In YAML bearbeiten** und fügen Sie ein Beispiel ein. Ersetzen Sie `fan.purifier` und die anderen Entitäts-IDs durch Ihre eigenen. Die Beispiele wurden nicht an einem Luftreiniger erprobt.

**Turbo, wenn PM 2.5 fünf Minuten lang hoch bleibt** (Eleva und EverestAir; bei anderen Modellen `fan.set_percentage` mit `percentage: 100` verwenden). Der Luftreiniger bleibt in Turbo, bis Sie oder eine andere Automation einen anderen Modus wählen:

```yaml
alias: Turbo bei schlechter Luft
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_pm_2_5
    above: 50
    for: "00:05:00"
conditions:
  - condition: state
    entity_id: fan.purifier
    state: "on"
actions:
  - action: fan.set_preset_mode
    target:
      entity_id: fan.purifier
    data:
      preset_mode: turbo
```

**Nachts Schlafmodus, morgens Automatisch**, nur wenn der Luftreiniger an ist:

```yaml
alias: Nachts leise, tagsüber automatisch
triggers:
  - trigger: time
    at: "22:30:00"
    id: sleep
  - trigger: time
    at: "07:00:00"
    id: auto
conditions:
  - condition: state
    entity_id: fan.purifier
    state: "on"
actions:
  - action: fan.set_preset_mode
    target:
      entity_id: fan.purifier
    data:
      preset_mode: "{{ trigger.id }}"
```

**Timer von zwei Stunden, wenn niemand zu Hause ist.** Der Luftreiniger muss an sein. Läuft schon ein Timer, schlägt die Aktion fehl und der alte Timer läuft weiter:

```yaml
alias: Aus zwei Stunden nach dem Weggehen
triggers:
  - trigger: numeric_state
    entity_id: zone.home
    below: 1
conditions:
  - condition: state
    entity_id: fan.purifier
    state: "on"
actions:
  - action: number.set_value
    target:
      entity_id: number.purifier_native_timer
    data:
      value: 120
```

**Hinweis, wenn der Filter fast verbraucht ist** (bei anderen Modellen als dem Eleva heißt der Sensor `sensor.purifier_filter_life`; für den Vorfilter des Eleva verwenden Sie `sensor.purifier_pre_filter_life`):

```yaml
alias: Filter fast verbraucht
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_hepa_filter_life
    below: 10
actions:
  - action: persistent_notification.create
    data:
      message: "Der Filter des Luftreinigers ist fast verbraucht."
```

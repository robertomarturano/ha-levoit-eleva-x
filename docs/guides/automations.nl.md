# Talen en automatiseringen

🇬🇧 [English](automations.md) · 🇮🇹 [Italiano](automations.it.md) · 🇪🇸 [Español](automations.es.md) · 🇫🇷 [Français](automations.fr.md) · 🇩🇪 [Deutsch](automations.de.md) · 🇵🇹 [Português](automations.pt.md)

Open Configureer → **Taal**. Automatisch volgt Home Assistant. Kiest u English, Italiano, Español (España), Français, Deutsch, Nederlands of Português (Portugal), dan gebruiken de namen, modi, meldingen en het timervenster van de integratie die taal. De menu’s van Home Assistant houden de taal van uw profiel. Namen die u zelf hebt gewijzigd en entiteits-ID’s blijven ongemoeid.

Gebruik in automatiseringen de interne namen van de modi, die in elke taal gelijk zijn: `manual`, `auto`, `sleep`, `turbo`, `eco`, `pet`, `odor_quiet`, `odor_balanced`, `odor_performance`. Gebruik voor de timer `number.set_value`, in minuten. Gebruik voor ECO `fan.set_preset_mode` met `eco`. Gebruik voor de hoek `select.select_option` met `45`, `60`, `75` of `90`. Gebruik voor het automatische profiel `daily_comfort`, `focused_purification`, `advanced_care`, voor de lichtring `bright`, `dimmed` en voor de stille periode `off`, `light`, `scheduled`, ook met `select.select_option`. Tot en met versie 0.9.10 gebruikten het automatische profiel en de lichtring de woorden op het scherm: automatiseringen, scripts, scènes en dashboardkaarten met die woorden moeten worden aangepast.

Gebruik in triggers en voorwaarden deze waarden:

- **PM-kwaliteitssensoren**: `excellent`, `fair`, `poor`, `very_poor`. **Luchtkwaliteitsniveau**: `1`, `2`, `3`, `4`, van best naar slechtst.
- **Huidige modus** (Eleva): `off`, `manual`, `auto`, `sleep`, `turbo`. Bij elk model staat de modus ook in het attribuut `preset_mode` van de ventilator.
- **Ingebouwde timer**: het attribuut `timer_active` heeft de waarde true zolang er een timer loopt; `timer_ends_at` is het tijdstip waarop die afloopt. **Resterende tijd ingebouwde timer** is 0 als er geen timer is.
- **Nachtlicht** (Core 200S): `on`, `dim`, `off`, met `select.select_option`.

Ziet u in de talenlijst letters in plaats van vlaggen, vernieuw dan de pagina (Ctrl+F5).

## Voorbeelden van automatiseringen

Maak bij Instellingen → Automatiseringen en scènes een automatisering, kies in het menu **Bewerken in YAML** en plak een voorbeeld. Vervang `fan.purifier` en de andere ID’s door die van u. De voorbeelden zijn niet op een luchtreiniger geprobeerd.

**Turbo als PM 2.5 vijf minuten hoog blijft** (Eleva en EverestAir; gebruik op andere modellen `fan.set_percentage` met `percentage: 100`). De luchtreiniger blijft in Turbo totdat u, of een andere automatisering, een andere modus kiest:

```yaml
alias: Turbo bij slechte lucht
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

**Slaapmodus ’s nachts, Automatisch ’s ochtends**, alleen als de luchtreiniger aan staat:

```yaml
alias: Stil tijdens de nacht, automatisch overdag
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

**Timer van twee uur als er niemand thuis is.** De luchtreiniger moet aan staan. Loopt er al een timer, dan mislukt de actie en loopt de oude timer door:

```yaml
alias: Uit twee uur nadat ik vertrek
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

**Melding als het filter bijna op is** (op andere modellen dan de Eleva is de sensor `sensor.purifier_filter_life`; gebruik voor het voorfilter van de Eleva `sensor.purifier_pre_filter_life`):

```yaml
alias: Filter bijna op
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_hepa_filter_life
    below: 10
actions:
  - action: persistent_notification.create
    data:
      message: "Het filter van de luchtreiniger is bijna op."
```

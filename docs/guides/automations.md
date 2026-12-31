# Languages and automations

🇮🇹 [Italiano](automations.it.md) · 🇪🇸 [Español](automations.es.md) · 🇫🇷 [Français](automations.fr.md) · 🇩🇪 [Deutsch](automations.de.md) · 🇳🇱 [Nederlands](automations.nl.md) · 🇵🇹 [Português](automations.pt.md)

Open Configure → **Language**. Automatic follows Home Assistant. If you choose English, Italiano, Español (España), Français, Deutsch, Nederlands or Português (Portugal), the integration's names, modes, messages and timer window use that language. The menus of Home Assistant keep the language of your profile. Names you changed yourself and entity IDs are not touched.

In automations use the internal names of the modes, which are the same in every language: `manual`, `auto`, `sleep`, `turbo`, `eco`, `pet`, `odor_quiet`, `odor_balanced`, `odor_performance`. For the timer use `number.set_value`, in minutes. For ECO use `fan.set_preset_mode` with `eco`. For the vent angle use `select.select_option` with `45`, `60`, `75` or `90`. For the auto profile use `daily_comfort`, `focused_purification`, `advanced_care`, for the light ring `bright`, `dimmed`, for the quiet period `off`, `light`, `scheduled`, also with `select.select_option`. Up to version 0.9.10 the auto profile and the light ring used the words shown on screen: an automation, script, scene or dashboard card with those words must be changed.

In triggers and conditions use these values:

- **PM quality sensors**: `excellent`, `fair`, `poor`, `very_poor`. **Air quality level**: `1`, `2`, `3`, `4`, from best to worst.
- **Current mode** (Eleva): `off`, `manual`, `auto`, `sleep`, `turbo`. On every model the mode is also the attribute `preset_mode` of the fan.
- **Native timer**: the attribute `timer_active` is true while a timer runs; `timer_ends_at` is when it ends. **Native timer remaining** is 0 when there is no timer.
- **Nightlight** (Core 200S): `on`, `dim`, `off`, with `select.select_option`.

If you see letters instead of flags in the language list, refresh the page (Ctrl+F5).

## Automation examples

In Settings → Automations & scenes, create an automation, choose **Edit in YAML** from its menu and paste an example. Replace `fan.purifier` and the other entity IDs with yours. The examples have not been tried on a purifier.

**Turbo when PM 2.5 stays high for five minutes** (Eleva and EverestAir; on other models use `fan.set_percentage` with `percentage: 100`). The purifier stays in Turbo until you, or another automation, choose another mode:

```yaml
alias: Turbo when the air is bad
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

**Sleep mode at night, Automatic in the morning**, only if the purifier is on:

```yaml
alias: Quiet at night, automatic by day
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

**Timer of two hours when nobody is home.** The purifier must be on. If a timer is already running, the action fails and the old timer goes on:

```yaml
alias: Off two hours after I leave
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

**Notice when the filter is almost used up** (on models other than the Eleva the sensor is `sensor.purifier_filter_life`; for the pre-filter of the Eleva use `sensor.purifier_pre_filter_life`):

```yaml
alias: Filter almost used up
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_hepa_filter_life
    below: 10
actions:
  - action: persistent_notification.create
    data:
      message: "The filter of the purifier is almost used up."
```

# Lingue e automazioni

🇬🇧 [English](automations.md) · 🇪🇸 [Español](automations.es.md) · 🇫🇷 [Français](automations.fr.md) · 🇩🇪 [Deutsch](automations.de.md) · 🇳🇱 [Nederlands](automations.nl.md) · 🇵🇹 [Português](automations.pt.md)

Apri Configura → **Lingua**. Automatico segue Home Assistant. Se scegli English, Italiano, Español (España), Français, Deutsch, Nederlands o Português (Portugal), i nomi, le modalità, i messaggi e la finestra del timer dell’integrazione usano quella lingua. I menu di Home Assistant restano nella lingua del tuo profilo. I nomi che hai cambiato tu e gli ID delle entità non vengono toccati.

Nelle automazioni usa i nomi interni delle modalità, uguali in ogni lingua: `manual`, `auto`, `sleep`, `turbo`, `eco`, `pet`, `odor_quiet`, `odor_balanced`, `odor_performance`. Per il timer usa `number.set_value`, in minuti. Per ECO usa `fan.set_preset_mode` con `eco`. Per l’angolo della bocchetta usa `select.select_option` con `45`, `60`, `75` o `90`. Per il profilo automatico usa `daily_comfort`, `focused_purification`, `advanced_care`, per l’anello luminoso `bright`, `dimmed`, per la fascia silenziosa `off`, `light`, `scheduled`, sempre con `select.select_option`. Fino alla versione 0.9.10 il profilo automatico e l’anello luminoso usavano le parole mostrate a schermo: un’automazione, uno script, una scena o una scheda della plancia con quelle parole vanno modificati.

Negli attivatori e nelle condizioni usa questi valori:

- **Sensori di qualità PM**: `excellent`, `fair`, `poor`, `very_poor`. **Livello qualità aria**: `1`, `2`, `3`, `4`, dal migliore al peggiore.
- **Modalità attuale** (Eleva): `off`, `manual`, `auto`, `sleep`, `turbo`. Su ogni modello la modalità è anche nell’attributo `preset_mode` del ventilatore.
- **Timer nativo**: l’attributo `timer_active` è vero mentre un timer è in corso; `timer_ends_at` indica quando finisce. **Tempo residuo timer nativo** è 0 quando non c’è un timer.
- **Luce notturna** (Core 200S): `on`, `dim`, `off`, con `select.select_option`.

Se nell’elenco delle lingue vedi lettere al posto delle bandiere, aggiorna la pagina (Ctrl+F5).

## Esempi di automazioni

In Impostazioni → Automazioni e scenari crea un’automazione, scegli dal suo menu **Modifica in YAML** e incolla un esempio. Sostituisci `fan.purifier` e gli altri ID con i tuoi. Gli esempi non sono stati provati su un purificatore.

**Turbo quando il PM 2.5 resta alto per cinque minuti** (Eleva ed EverestAir; sugli altri modelli usa `fan.set_percentage` con `percentage: 100`). Il purificatore resta in Turbo finché un’altra modalità non viene scelta da te o da un’altra automazione:

```yaml
alias: Turbo quando l’aria è cattiva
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

**Modalità Sonno di notte, Automatico al mattino**, solo se il purificatore è acceso:

```yaml
alias: Silenzioso di notte, automatico di giorno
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

**Timer di due ore quando non c’è nessuno in casa.** Il purificatore deve essere acceso. Se c’è già un timer in corso, l’azione non riesce e il timer di prima continua:

```yaml
alias: Spento due ore dopo che esco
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

**Avviso quando il filtro è quasi esaurito** (sui modelli diversi dall’Eleva il sensore è `sensor.purifier_filter_life`; per il prefiltro dell’Eleva usa `sensor.purifier_pre_filter_life`):

```yaml
alias: Filtro quasi esaurito
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_hepa_filter_life
    below: 10
actions:
  - action: persistent_notification.create
    data:
      message: "Il filtro del purificatore è quasi esaurito."
```

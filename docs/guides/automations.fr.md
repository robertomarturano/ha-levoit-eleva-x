# Langues et automatisations

🇬🇧 [English](automations.md) · 🇮🇹 [Italiano](automations.it.md) · 🇪🇸 [Español](automations.es.md) · 🇩🇪 [Deutsch](automations.de.md) · 🇳🇱 [Nederlands](automations.nl.md) · 🇵🇹 [Português](automations.pt.md)

Ouvrez Configurer → **Langue**. Automatique suit Home Assistant. Si vous choisissez English, Italiano, Español (España), Français, Deutsch, Nederlands ou Português (Portugal), les noms, les modes, les messages et la fenêtre de minuterie de l’intégration utilisent cette langue. Les menus de Home Assistant gardent la langue de votre profil. Les noms que vous avez changés et les ID d’entité ne sont pas modifiés.

Dans les automatisations, utilisez les noms internes des modes, identiques dans toutes les langues : `manual`, `auto`, `sleep`, `turbo`, `eco`, `pet`, `odor_quiet`, `odor_balanced`, `odor_performance`. Pour la minuterie, utilisez `number.set_value`, en minutes. Pour ECO, utilisez `fan.set_preset_mode` avec `eco`. Pour l’angle, utilisez `select.select_option` avec `45`, `60`, `75` ou `90`. Pour le profil automatique, utilisez `daily_comfort`, `focused_purification`, `advanced_care`, pour l’anneau lumineux `bright`, `dimmed`, pour la plage silencieuse `off`, `light`, `scheduled`, également avec `select.select_option`. Jusqu’à la version 0.9.10, le profil automatique et l’anneau lumineux utilisaient les mots affichés à l’écran : il faut modifier les automatisations, scripts, scènes et cartes de tableau de bord qui les contiennent.

Dans les déclencheurs et les conditions, utilisez ces valeurs :

- **Capteurs de qualité PM** : `excellent`, `fair`, `poor`, `very_poor`. **Niveau de qualité de l’air** : `1`, `2`, `3`, `4`, du meilleur au pire.
- **Mode actuel** (Eleva) : `off`, `manual`, `auto`, `sleep`, `turbo`. Sur tous les modèles, le mode est aussi l’attribut `preset_mode` du ventilateur.
- **Minuterie native** : l’attribut `timer_active` est vrai (true) tant qu’une minuterie est en cours ; `timer_ends_at` indique quand elle se termine. **Temps restant de la minuterie native** vaut 0 quand il n’y a pas de minuterie.
- **Veilleuse** (Core 200S) : `on`, `dim`, `off`, avec `select.select_option`.

Si vous voyez des lettres à la place des drapeaux dans la liste des langues, actualisez la page (Ctrl+F5).

## Exemples d’automatisations

Dans Paramètres → Automatisations et scènes, créez une automatisation, choisissez **Modifier en YAML** dans son menu et collez un exemple. Remplacez `fan.purifier` et les autres ID par les vôtres. Ces exemples n’ont pas été essayés sur un purificateur.

**Turbo quand le PM 2.5 reste élevé pendant cinq minutes** (Eleva et EverestAir ; sur les autres modèles, utilisez `fan.set_percentage` avec `percentage: 100`). Le purificateur reste en Turbo jusqu’à ce que vous, ou une autre automatisation, choisissiez un autre mode :

```yaml
alias: Turbo quand l’air est mauvais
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

**Mode Sommeil la nuit, Automatique le matin**, seulement si le purificateur est en marche :

```yaml
alias: Silencieux la nuit, automatique le jour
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

**Minuterie de deux heures quand il n’y a personne à la maison.** Le purificateur doit être en marche. Si une minuterie est déjà en cours, l’action échoue et l’ancienne minuterie continue :

```yaml
alias: Arrêt deux heures après mon départ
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

**Notification quand le filtre est presque usé** (sur les modèles autres que l’Eleva, le capteur est `sensor.purifier_filter_life` ; pour le préfiltre de l’Eleva, utilisez `sensor.purifier_pre_filter_life`) :

```yaml
alias: Filtre presque usé
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_hepa_filter_life
    below: 10
actions:
  - action: persistent_notification.create
    data:
      message: "Le filtre du purificateur est presque usé."
```

# Idiomas y automatizaciones

🇬🇧 [English](automations.md) · 🇮🇹 [Italiano](automations.it.md) · 🇫🇷 [Français](automations.fr.md) · 🇩🇪 [Deutsch](automations.de.md) · 🇳🇱 [Nederlands](automations.nl.md) · 🇵🇹 [Português](automations.pt.md)

Abre Configurar → **Idioma**. Automático usa el idioma de Home Assistant. Si eliges English, Italiano, Español (España), Français, Deutsch, Nederlands o Português (Portugal), los nombres, los modos, los mensajes y la ventana del temporizador de la integración usan ese idioma. Los menús de Home Assistant siguen en el idioma de tu perfil. Los nombres que has cambiado tú y los ID de entidad no se tocan.

En las automatizaciones usa los nombres internos de los modos, que son iguales en todos los idiomas: `manual`, `auto`, `sleep`, `turbo`, `eco`, `pet`, `odor_quiet`, `odor_balanced`, `odor_performance`. Para el temporizador usa `number.set_value`, en minutos. Para ECO usa `fan.set_preset_mode` con `eco`. Para el ángulo usa `select.select_option` con `45`, `60`, `75` o `90`. Para el perfil automático usa `daily_comfort`, `focused_purification`, `advanced_care`, para el anillo luminoso `bright`, `dimmed` y para la franja silenciosa `off`, `light`, `scheduled`, también con `select.select_option`. Hasta la versión 0.9.10 el perfil automático y el anillo luminoso usaban las palabras que se ven en pantalla: hay que cambiar las automatizaciones, los scripts, las escenas y las tarjetas del panel que las contengan.

En los disparadores y las condiciones usa estos valores:

- **Sensores de calidad PM**: `excellent`, `fair`, `poor`, `very_poor`. **Nivel de calidad del aire**: `1`, `2`, `3`, `4`, de mejor a peor.
- **Modo actual** (Eleva): `off`, `manual`, `auto`, `sleep`, `turbo`. En todos los modelos, el modo es también el atributo `preset_mode` del ventilador.
- **Temporizador nativo**: el atributo `timer_active` es verdadero mientras hay un temporizador en marcha; `timer_ends_at` indica cuándo termina. **Tiempo restante del temporizador nativo** es 0 cuando no hay temporizador.
- **Luz nocturna** (Core 200S): `on`, `dim`, `off`, con `select.select_option`.

Si en la lista de idiomas ves letras en lugar de banderas, actualiza la página (Ctrl+F5).

## Ejemplos de automatizaciones

En Configuración → Automatizaciones y escenas crea una automatización, elige **Editar en YAML** en su menú y pega un ejemplo. Sustituye `fan.purifier` y los demás ID por los tuyos. Los ejemplos no se han probado en un purificador.

**Turbo cuando el PM 2.5 sigue alto durante cinco minutos** (Eleva y EverestAir; en otros modelos usa `fan.set_percentage` con `percentage: 100`). El purificador permanece en Turbo hasta que tú u otra automatización elijáis otro modo:

```yaml
alias: Turbo cuando el aire es malo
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

**Modo Sueño por la noche, Automático por la mañana**, solo si el purificador está encendido:

```yaml
alias: Silencioso de noche, automático de día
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

**Temporizador de dos horas cuando no hay nadie en casa.** El purificador debe estar encendido. Si ya hay un temporizador en marcha, la acción falla y el temporizador anterior continúa:

```yaml
alias: Apagado dos horas después de salir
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

**Aviso cuando el filtro está casi agotado** (en los modelos que no son Eleva, el sensor es `sensor.purifier_filter_life`; para el prefiltro del Eleva, usa `sensor.purifier_pre_filter_life`):

```yaml
alias: Filtro casi agotado
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_hepa_filter_life
    below: 10
actions:
  - action: persistent_notification.create
    data:
      message: "El filtro del purificador está casi agotado."
```

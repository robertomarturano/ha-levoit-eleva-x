# Idiomas e automatizações

🇬🇧 [English](automations.md) · 🇮🇹 [Italiano](automations.it.md) · 🇪🇸 [Español](automations.es.md) · 🇫🇷 [Français](automations.fr.md) · 🇩🇪 [Deutsch](automations.de.md) · 🇳🇱 [Nederlands](automations.nl.md)

Abra Configurar → **Idioma**. Automático segue o Home Assistant. Se escolher English, Italiano, Español (España), Français, Deutsch, Nederlands ou Português (Portugal), os nomes, os modos, as mensagens e a janela do temporizador da integração usam esse idioma. Os menus do Home Assistant mantêm o idioma do seu perfil. Os nomes que alterou e os ID das entidades não são alterados.

Nas automatizações use os nomes internos dos modos, iguais em todos os idiomas: `manual`, `auto`, `sleep`, `turbo`, `eco`, `pet`, `odor_quiet`, `odor_balanced`, `odor_performance`. Para o temporizador use `number.set_value`, em minutos. Para o ECO use `fan.set_preset_mode` com `eco`. Para o ângulo use `select.select_option` com `45`, `60`, `75` ou `90`. Para o perfil automático use `daily_comfort`, `focused_purification`, `advanced_care`, para o anel luminoso `bright`, `dimmed` e para o período silencioso `off`, `light`, `scheduled`, também com `select.select_option`. Até à versão 0.9.10, o perfil automático e o anel luminoso usavam as palavras mostradas no ecrã: as automatizações, scripts, cenas e cartões do painel com essas palavras têm de ser alterados.

Nos gatilhos e nas condições, use estes valores:

- **Sensores de qualidade PM**: `excellent`, `fair`, `poor`, `very_poor`. **Nível de qualidade do ar**: `1`, `2`, `3`, `4`, do melhor para o pior.
- **Modo atual** (Eleva): `off`, `manual`, `auto`, `sleep`, `turbo`. Em todos os modelos, o modo é também o atributo `preset_mode` da ventoinha.
- **Temporizador nativo**: o atributo `timer_active` é verdadeiro enquanto houver um temporizador em curso; `timer_ends_at` indica quando termina. **Tempo restante do temporizador nativo** é 0 quando não há temporizador.
- **Luz noturna** (Core 200S): `on`, `dim`, `off`, com `select.select_option`.

Se na lista de idiomas vir letras em vez de bandeiras, atualize a página (Ctrl+F5).

## Exemplos de automatizações

Em Configuração → Automatizações & cenários, crie uma automatização, escolha **Editar em YAML** no menu dela e cole um exemplo. Substitua `fan.purifier` e os outros ID pelos seus. Os exemplos não foram experimentados num purificador.

**Turbo quando o PM 2.5 se mantém alto durante cinco minutos** (Eleva e EverestAir; noutros modelos use `fan.set_percentage` com `percentage: 100`). O purificador fica em Turbo até que o utilizador, ou outra automatização, escolha outro modo:

```yaml
alias: Turbo quando o ar está mau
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

**Modo Sono à noite, Automático de manhã**, só se o purificador estiver ligado:

```yaml
alias: Silencioso à noite, automático de dia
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

**Temporizador de duas horas quando não há ninguém em casa.** O purificador tem de estar ligado. Se já houver um temporizador em curso, a ação falha e o temporizador anterior continua:

```yaml
alias: Desligado duas horas depois de sair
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

**Aviso quando o filtro está quase esgotado** (nos modelos que não são Eleva, o sensor é `sensor.purifier_filter_life`; para o pré-filtro do Eleva, use `sensor.purifier_pre_filter_life`):

```yaml
alias: Filtro quase esgotado
triggers:
  - trigger: numeric_state
    entity_id: sensor.purifier_hepa_filter_life
    below: 10
actions:
  - action: persistent_notification.create
    data:
      message: "O filtro do purificador está quase esgotado."
```

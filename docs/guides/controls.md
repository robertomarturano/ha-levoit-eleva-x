# Controls

🇮🇹 [Italiano](controls.it.md) · 🇪🇸 [Español](controls.es.md) · 🇫🇷 [Français](controls.fr.md) · 🇩🇪 [Deutsch](controls.de.md) · 🇳🇱 [Nederlands](controls.nl.md) · 🇵🇹 [Português](controls.pt.md)

After a command the cloud can need some minutes to show the new state. Until then the control looks as usual and shows what you asked for ([Confirmation window](settings.md#updates-and-confirmation-window)). The integration does not repeat a command on its own, with one exception: if the VeSync sign-in had expired, it signs in and sends the command once more. The commands that are never repeated are listed under [Expired sign-in](settings.md#expired-sign-in).

## Speed and mode

- Choosing a speed switches the purifier to **Manual**. On the Eleva, choosing a speed or a mode while it is off also switches it on.
- **Speeds and Turbo**: on the Eleva and on the EverestAir the slider has speeds 1, 2 and 3 (33, 66 and 100 %), as in the app. Turbo is a mode, stronger than speed 3, and shows no percentage; on the Eleva the “Current fan level” sensor then shows 4. “Decrease speed” from Turbo goes to speed 3. While the speed is unknown, for example for a few minutes after you choose Automatic or Sleep, “Decrease speed” switches the purifier off. Up to version 0.9.0, 100 % on the Eleva was Turbo: an automation that used it for Turbo must now choose the `turbo` mode.
- On models with four speeds the slider has 25, 50, 75 and 100 %. In Turbo, “Increase speed” does nothing.
- **ECO** (EverestAir only) is Automatic with the energy-saving profile of the app. Choose it in the fan's list of modes. If ECO is refused, the purifier may stay in Automatic. Choosing **Automatic** afterwards leaves ECO. A different profile you chose in the app is left alone. Tried on the EverestAir `LAP-EL551S-AEUR`.
- **Pet** (Vital) and the three odor shield modes (Vital Pet, Vital Pet Pro) are the ones of the app. The automatic cleaning of the Vital Pet models is not available. Not tried on a purifier.
- The Eleva also has two sensors. **Current mode** shows Off, Manual, Automatic, Sleep or Turbo. **Current fan level** is the speed the fan is really running at: 1 to 3, 4 for Turbo; when the purifier is off it is 0 or unknown.

## Vent angle (EverestAir)

Choose 45°, 60°, 75° or 90°. The purifier must be on: Home Assistant does not turn it on for you, and says so. 45° and 90° were tried on the EverestAir `LAP-EL551S-AEUR`.

## Display and light detection

While **Light detection** is on, the purifier decides about the display by itself. For this reason **Enable display** cannot be used until light detection is off. On the Eleva the control is unavailable until the cloud confirms that; on the EverestAir and Vital the command is refused with a message. In Sleep the display of the Eleva cannot be changed at all, as in the app. The integration does not switch light detection off for you. **Display lock** locks the buttons on the purifier.

On the Vital Pet models the display and the lock are sent together with other settings, copied from the last status. If the purifier has not reported them, nothing is sent and a message says so. Try again after the next update.

## Audio mute

When it is on, the purifier makes no sounds. The purifier must already be on. For some minutes after a change, until the cloud confirms it, the opposite change is refused with a message. Not every Eleva has this control: see the [table](compatibility.md#models-and-functions).

## Nightlight (Core 200S)

The small light of the purifier: on, dim or off. Not tried on a purifier.

## Extra functions of the Eleva

These six functions of the app no longer need function mapping: they are on the purifier's page, among the configuration entities. **On the 300X (EU) all six have been tried from Home Assistant**, Adaptive start with the switch created by function mapping; **Scheduled** of the quiet period has not been tried.

| Function | What you can choose |
| --- | --- |
| **Auto profile** | Daily comfort, Focused purification, Advanced care |
| **Adaptive start** | on / off |
| **Dynamic manual** | on / off |
| **Dynamic sleep** | on / off |
| **Light ring** (not on `LAP-C342S-WUSR`) | Bright, Dimmed |
| **Quiet period** | Off, Follows the light, Scheduled |

- **Set the start and end times of the quiet period in the VeSync app.** Home Assistant does not show them and sends them back unchanged. If the purifier reports no valid times, **Scheduled** is refused and a message tells you to set them in the app. **Off** can be refused too, when the period set in the app is a scheduled one without valid times.
- The profile and the three switches travel together. Before a change the integration reads the purifier again and sends the other values back as they are. If one is missing, nothing is sent and a message says so.
- After a change in the app, wait a few minutes before you change one of these functions in Home Assistant: the cloud may still show the old values.
- **The auto profile can be changed only while the purifier is on in Automatic.** In the other modes and when it is off, it is unavailable: an automation has to choose Automatic first.
- **Dynamic manual can be changed only while the purifier is on in Manual (not in Turbo), Dynamic sleep only while it is on in Sleep.** At other times they are unavailable: an automation has to choose the mode first. The setting itself stays as it was.
- **In Sleep the light ring, the display and mute of the Eleva cannot be changed**, as in the VeSync app: the three controls are unavailable until another mode is chosen.
- If you had already mapped one of these functions, your entity stays with its name and history, and the built-in one is not added.

## Measurements

The PM sensors are in µg/m³. **Device air quality index** (Eleva) is the number the purifier gives. **Air quality level** is its judgement: on the Eleva in words (Optimal, Fair, Poor, Very poor), on the other models as a number from 1 (best) to 4 (worst). A missing or impossible value is shown as unknown, never as an invented number. The filter sensors give the percentage left: **HEPA filter life** and **Carbon filter life** on the Eleva, **Filter life** on the other models. A model has only the sensors for the values it reports.

Each PM value also has a sensor in words: **PM 1.0 · Quality**, **PM 2.5 · Quality** and **PM 10 · Quality**. They follow the bands below, which were chosen for this integration and are not an official air quality index.

| PM | Excellent | Fair | Poor | Very poor |
| --- | --- | --- | --- | --- |
| PM 1.0 | 0–4 | 5–42 | 43–76 | ≥77 |
| PM 2.5 | 0–5 | 6–50 | 51–90 | ≥91 |
| PM 10 | 0–15 | 16–120 | 121–195 | ≥196 |

## Pre-filter, light and firmware

These sensors appear only if the purifier or VeSync gives the value. **Filter days remaining**, **Ambient light** and **Firmware** were tried on the Eleva 300X (EU). The app does not show **Pre-filter life**, so it could not be compared.

- **Pre-filter life** (Eleva): the percentage left before the pre-filter needs attention, as VeSync works it out.
- **Filter days remaining** (Eleva): the days of use that VeSync estimates are left. The number goes down with use, not by one every day.
- **Ambient light** (Eleva, EverestAir and Vital): “Light detected” when the purifier sees light in the room, “No light” when the room is dark. When **Light detection** is off it is unknown, because the purifier no longer updates it. A change can take a few minutes to show, and a light switched on for only a few minutes may not be seen. On the EverestAir we tried, this sensor always said “Light detected”, even in the dark: do not rely on it on that model.
- **Firmware**: tells you when VeSync offers a newer firmware for the purifier. If the purifier has two firmwares, the version of the second one is in brackets, as in the app. It installs nothing: update the purifier in the VeSync app. After that, the notice can stay for up to a day.

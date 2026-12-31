# Timer

🇮🇹 [Italiano](timer.it.md) · 🇪🇸 [Español](timer.es.md) · 🇫🇷 [Français](timer.fr.md) · 🇩🇪 [Deutsch](timer.de.md) · 🇳🇱 [Nederlands](timer.nl.md) · 🇵🇹 [Português](timer.pt.md)

The timer switches the purifier off. It runs in the purifier, so it also works when Home Assistant is off. Eleva, EverestAir, Vital and Vital Pet models have it; it was tried only on the Eleva 300X (EU) and the EverestAir `LAP-EL551S-AEUR`.

Click **Native timer** on the purifier's page to open the timer window. Choose hours and minutes, or one of the five quick durations (30 min, 1 h, 2 h, 4 h, 8 h), then press **Start**. The quick durations only fill in the time. **Stop timer** cancels it. To change a running timer, stop it and start a new one. The purifier must be on.

- The window counts down every second. **Native timer end** shows when the purifier will switch off. **Native timer remaining** gives the seconds left, as last read from the purifier, for use in automations.
- In an automation use `number.set_value` on the timer entity: **1–1439** minutes starts it, 0 cancels it. While a timer is running a new one is refused: set 0 first.
- **If the power goes out, the timer is lost.** When the power comes back, the purifier stays off. Tried on the Eleva 300X (EU) and on the EverestAir.
- If the window does not open, refresh the page (Ctrl+F5). Home Assistant's own control for the number keeps working.
- After **Start** or **Stop timer** the window can show “Waiting for confirmation…”. If it says “The timer could not be confirmed”, look at the VeSync app before you try again: the purifier may have received the command. A notification says it too, also when the timer was started by an automation.

On **EverestAir, Vital and Vital Pet** the remaining time comes from the purifier's normal status, which can be several minutes old. So:

- a timer started in the app appears in Home Assistant after about 3 minutes, sometimes more, and its total is the first remaining time seen;
- a very short timer (1 to 3 minutes) can end before Home Assistant ever sees it;
- a timer you started from Home Assistant can disappear if the cloud has not shown it by the end of the confirmation window. It is still running in the purifier, and comes back when the cloud shows it;
- cancelling a timer started in the app works only if the purifier lists exactly one off timer. Otherwise nothing is cancelled and a message sends you to the app.
- if starting the timer fails just after switching the purifier on, wait a few seconds and try again: nothing was started.

# Problems, privacy and removal

🇮🇹 [Italiano](problems.it.md) · 🇪🇸 [Español](problems.es.md) · 🇫🇷 [Français](problems.fr.md) · 🇩🇪 [Deutsch](problems.de.md) · 🇳🇱 [Nederlands](problems.nl.md) · 🇵🇹 [Português](problems.pt.md)

- **A control returns to its old value.** The cloud did not confirm the change within the window. A notification of Home Assistant tells you so. Look at the app or at the purifier before you try again, and see [Confirmation window](settings.md#updates-and-confirmation-window).
- **Enable display cannot be used.** Switch light detection off and wait a few minutes for the cloud to confirm it. (VeSync answers with error 11017000 if the display is changed while light detection is on.) On the Eleva it is also unavailable in Sleep: choose another mode.
- **“This function has not been tried yet on your model”.** See [Functions not yet tried on your model](compatibility.md#functions-not-yet-tried-on-your-model).
- **“The command failed or the purifier is unavailable”.** The command may or may not have arrived. Look at the purifier or at the app, check that it is on and online, wait a minute, then try once more.
- **All entities are unavailable.** Check that the purifier is online in the VeSync app. If Home Assistant starts while the internet or VeSync is not reachable, the integration waits and connects by itself; the password is still right.
- **The purifier is off after a power cut.** When the power comes back, the Eleva 300X (EU) and the EverestAir stay off, and a running timer is lost. The Eleva keeps mute as it was. The EverestAir enables its display again and, when you switch it on, opens its vent at 75°, even if you had chosen something else. Other models have not been tried.
- **A purifier you removed from the VeSync account is still in Home Assistant.** Its entities are unavailable. Open its device page and delete the device from the menu. Home Assistant refuses while the account still lists the purifier, even if it is offline. If you register it again, it comes back by itself.
- **The VeSync app says “too many attempts”, or all entities became unavailable during support, discovery or mapping.** Switch off support and discovery mode, stop any mapping, and leave the app alone for a while. The integration tries again by itself: do not reload it and do not sign in again.

**Privacy.** Share only the diagnostics files, and read them first. Never share passwords, access tokens, account or device identifiers.

**Removal.** Delete the Levoit Eleva X entry in Settings → Devices & services, delete the folder `/config/custom_components/levoit_eleva_x` and restart Home Assistant. The purifier stays in your VeSync account. To go back to an earlier version, put back the folder you saved and restart.

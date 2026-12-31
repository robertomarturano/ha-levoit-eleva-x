# Settings

🇮🇹 [Italiano](settings.it.md) · 🇪🇸 [Español](settings.es.md) · 🇫🇷 [Français](settings.fr.md) · 🇩🇪 [Deutsch](settings.de.md) · 🇳🇱 [Nederlands](settings.nl.md) · 🇵🇹 [Português](settings.pt.md)

Open Settings → Devices & services → Levoit Eleva X → Configure. Each page has a **Main menu** button: it goes back without saving that page.

There are seven pages:

- **Cloud registration**: make a new sign-in to VeSync ([VeSync account](#vesync-account)).
- **Cloud confirmation**: how long Home Assistant waits for the cloud.
- **Speed numbers for Alexa**: say 1, 2, 3 instead of a percentage.
- **Language**: the language of names, modes and messages ([how](automations.md)).
- **New versions**: a notice when there is one ([how](#new-versions-of-the-integration)).
- **Support and discovery**: record what happens, to find a problem.
- **Map a function (guided)**: add a function of the app ([how](support.md#function-mapping)).

## Updates and confirmation window

Open Configure → **Cloud confirmation**. There is one value to choose, the confirmation window:

- **Every 120 seconds** the full status of each purifier is read. The integration sets this time; it cannot be changed.
- On the **Eleva**, on/off, mode, speed, PM and air quality index are also read every 30 seconds. A change made in the app shows within about 30 seconds. The other settings and the filters show within about 120 seconds, plus the delay of the cloud.
- **Once a day** the integration asks VeSync whether there is a newer firmware, with one request for all the purifiers. The first one is sent five minutes after the start.
- **Command confirmation window (seconds, 150–600)**: 240 at first. How long Home Assistant keeps showing what you asked for while the cloud catches up. If the window ends first, you see the cloud's value again. A notification names the controls concerned, and goes away by itself if the change shows up later. If you change a control and change it back before the cloud has shown the first change, wait for the end of the window: until then Home Assistant may not show a change made in the app, and on the Eleva **Enable display** may stay unavailable for a while after you switch light detection off.

**Keep the window longer than the delay of your cloud.** On the EverestAir the cloud needed up to 185 seconds to show a change. With a window of 150 seconds the old mode can come back on screen for a while, although the purifier has already changed. Leave 240, or choose a higher value.

If the cloud has a short problem, the last values stay for up to 90 seconds. Then the entities become unavailable until the next good reading. If VeSync says there are too many requests, they become unavailable at once: the integration waits 1 minute, then longer, up to 15 minutes, and tries again by itself.

## New versions of the integration

Open Configure → **New versions**. **Check for updates automatically** is on at first. Once a day Home Assistant asks GitHub whether there is a new version, and the entity **Levoit Eleva X update** says so: it also appears in Settings → System → Updates, among those that cannot be installed from there. Nothing is downloaded: to update, follow the steps in the [README](../../README.md#updating).

It is for those who copied the files by hand. If you use the Marketplace or HACS, they tell you already and this entity does not exist. The first check comes five minutes after the start. If GitHub does not answer, nothing happens and Home Assistant tries again the next day.

## Expired sign-in

VeSync ends the sign-in from time to time. The integration signs in again by itself. If this happens just while you use the timer, mute, the vent angle, ECO, an extra function of the Eleva, a mapped function or any control of a Vital Pet, the command is not repeated and Home Assistant shows: “The VeSync sign-in had expired, so the command was not carried out. Try again.” Give the command again. You do not need to enter your password. Home Assistant asks you to sign in again only if VeSync refuses the new sign-in.

## VeSync account

In the VeSync app the integration appears as a device named `HA-` followed by the name of the Home Assistant administrator. To make a new sign-in, press the button **Reauthenticate cloud**, or open Configure → **Cloud registration**, tick **Register with cloud again now** and submit. The button belongs to the account: you find it among the entities of the integration, not on the purifier’s page. A new sign-in does not remove old entries from the VeSync list. Your password stays in the Home Assistant configuration entry.

**Changed e-mail, password or country?** In Settings → Devices & services → Levoit Eleva X, open the three-dot menu of the entry (it is called **VeSync Cloud**) and choose **Reconfigure**. It must be the same VeSync account. Entities, names, history and settings stay. For another account, add a new entry.

# Support, discovery and function mapping

🇮🇹 [Italiano](support.it.md) · 🇪🇸 [Español](support.es.md) · 🇫🇷 [Français](support.fr.md) · 🇩🇪 [Deutsch](support.de.md) · 🇳🇱 [Nederlands](support.nl.md) · 🇵🇹 [Português](support.pt.md)

## Support mode

It records how the VeSync cloud answers, to find the cause of a problem. It sends no commands to the purifier.

1. Open Configure → **Support and discovery** and switch on **Support mode**.
2. Choose after how many minutes it switches off by itself: 60–240, 60 at first. Saving reloads the integration. To record for longer, switch the mode off and on again: changing the minutes while it is on does not move the end.
3. Do what does not work, once.
4. Open the three-dot menu of the integration entry and choose **Download diagnostics**. Read the file before you share it.
5. Switch the mode off. The report stays: you can download it also after the mode has ended, until you start a new one.

**Warning:** VeSync limits the requests of each account. A support or discovery session makes about 360 requests an hour with one Eleva, instead of about 180. Each further Eleva adds about 240, each other purifier about 120. In one test the limit was reached after about 36 minutes, and the VeSync app showed “too many attempts” for about 1 h 40 min. Keep sessions short and use the app as little as possible meanwhile.

## Discovery mode and unknown purifiers

**Discovery mode** is on the same page and works like support mode. It also records which cloud values change when you change something in the app. While it is on, each purifier has a list, **Discovery: change made in the app**, and a button, **Discovery: mark change**: change something in the app, choose what you changed, press the button. The integration then watches for 5 minutes. Nothing is sent to the purifier.

**Unknown purifiers.** A Levoit purifier that is not in the table appears with sensors only, for the values it really reports, and without controls. A repair notice tells you so. To help add it, use discovery mode and send the diagnostics file. You can also try [function mapping](#function-mapping).

## Function mapping

Function mapping teaches the integration a function of the app that has no control in Home Assistant. You change the function in the app; the integration sees what changed and, with your consent, tries a few commands. When one works, a switch or a list for that function stays on the purifier's page.

To start, switch support and discovery mode off, open Configure → **Map a function (guided)**, tick the function and the consent box, and submit. During the session the purifier’s page shows **Function to map**, **Mapping status** (it says what to do now) and the buttons **Start mapping**, **Yes, try from HA**, **It is the right function**, **Not the right function** and **Cancel mapping**. They disappear when the session ends. If you do nothing for 10 minutes, it ends by itself.

- **Only one function has been mapped on a real purifier so far**: Adaptive start, on an Eleva 300X.
- It is for Eleva models, Vital Pet models and unknown purifiers. Functions that already have their own entity are not offered.
- **If you type the name of a function yourself, choose a neutral one**, such as “Night light”. The name appears in the mapping log, and the log is meant to be shared: do not use names of people, rooms or networks. Read the log before you share it.
- While it works, the integration reads the cloud about 4 times a minute, for up to 35 minutes for each function. The VeSync request limit applies here too: do not map for long stretches. If VeSync says there are too many requests, the session stops at once.
- If the VeSync sign-in expires meanwhile, the session stops and a notification says so. Start it again.
- If a session ends while a setting is still changed, a notification lists the values to put back in the app.

**Mappings you already have:** a confirmed mapping keeps its entity. There is one exception: a mapping of the display, the display lock, light detection or mute, on a model that now has its own entity for it. It no longer works, and its old entity stays unavailable: delete it by hand. If you had mapped the quiet period as a switch, the switch stays and the new **Quiet period** list is not added.

**Step-by-step guide**, with pictures, in seven languages: [guided function mapping](https://robertomarturano.github.io/ha-levoit-eleva-x/discovery-mapping.html?lang=en).

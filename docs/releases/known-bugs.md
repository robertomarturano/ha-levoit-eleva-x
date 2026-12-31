# Known bugs

The bugs known in each version. "Known limit": it is there and no correction is planned. This page is generated.

What was never tried on a real purifier is not listed here: see [Supported purifiers](../guides/compatibility.md).

## 1.0.0

- **BUG-012** (low, known limit): Old sign-ins to your VeSync account cannot be listed or ended from Home Assistant: VeSync offers no way that we know.
- **BUG-014** (medium, open): The state can lag behind the purifier for some minutes. Display, display lock, light detection and mute are read from a slow part of the VeSync cloud, on every model. After a command Home Assistant shows what you asked for and waits for the confirmation; a change made in the app can take minutes to appear. On the Eleva, on/off, mode, speed and PM values are not affected.
- **BUG-026** (low, known limit): On the Eleva, the timer entities are unavailable for about two seconds after each timer command.
- **BUG-077** (medium, open): On an EverestAir, Vital or pet model, if you start a timer just after another one has ended and the confirmation window is shorter than the delay of the VeSync cloud, Home Assistant can hide the second timer for some minutes, or show it as still running after the purifier has switched off. The purifier does the right thing. Keep the window at 240 seconds or more.
- **BUG-081** (medium, open): On the EverestAir we tried, the ambient light sensor always says that there is light, even in the dark. The cause is not known: do not rely on it on that model.

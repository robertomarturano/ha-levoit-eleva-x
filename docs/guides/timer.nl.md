# Timer

🇬🇧 [English](timer.md) · 🇮🇹 [Italiano](timer.it.md) · 🇪🇸 [Español](timer.es.md) · 🇫🇷 [Français](timer.fr.md) · 🇩🇪 [Deutsch](timer.de.md) · 🇵🇹 [Português](timer.pt.md)

De timer schakelt de luchtreiniger uit. Hij loopt in de luchtreiniger en werkt dus ook als Home Assistant uit staat. De modellen Eleva, EverestAir, Vital en Vital Pet hebben hem; hij is alleen op de Eleva 300X (EU) en de EverestAir `LAP-EL551S-AEUR` geprobeerd.

Klik op de pagina van de luchtreiniger op **Ingebouwde timer** om het timervenster te openen. Kies uren en minuten, of een van de vijf snelle keuzes (30 min, 1 h, 2 h, 4 h, 8 h), en druk op **Start**. De snelle keuzes vullen alleen de tijd in. **Timer stoppen** annuleert hem. Wilt u een lopende timer wijzigen, stop hem dan en start een nieuwe. De luchtreiniger moet aan staan.

- Het venster telt elke seconde af. **Einde ingebouwde timer** toont wanneer de luchtreiniger uitschakelt. **Resterende tijd ingebouwde timer** geeft de resterende seconden, zoals het laatst van de luchtreiniger gelezen, voor gebruik in automatiseringen.
- Gebruik in een automatisering `number.set_value` op de timerentiteit: **1–1439** minuten start hem, 0 annuleert hem. Zolang er een timer loopt, wordt een nieuwe geweigerd: stel eerst 0 in.
- **Als de stroom uitvalt, gaat de timer verloren.** Als de stroom terug is, blijft de luchtreiniger uit. Geprobeerd op de Eleva 300X (EU) en op de EverestAir.
- Gaat het venster niet open, vernieuw dan de pagina (Ctrl+F5). De gewone getalbediening van Home Assistant blijft werken.
- Na **Start** of **Timer stoppen** kan het venster “Wachten op bevestiging…” tonen. Staat er “De timer is niet bevestigd”, kijk dan in de VeSync-app voordat u het opnieuw probeert: misschien heeft de luchtreiniger de opdracht wel ontvangen. U krijgt hierover ook een melding, zelfs als een automatisering de timer heeft gestart.

Op **EverestAir, Vital en Vital Pet** komt de resterende tijd uit de gewone status van de luchtreiniger, die enkele minuten oud kan zijn. Daarom:

- een timer die in de app is gestart, verschijnt na ongeveer 3 minuten in Home Assistant, soms later, en de totale duur is de eerste resterende tijd die is gezien;
- een heel korte timer (1 tot 3 minuten) kan aflopen voordat Home Assistant hem ziet;
- een timer die u in Home Assistant hebt gestart, kan verdwijnen als de cloud hem aan het einde van de bevestigingstermijn nog niet heeft getoond. In de luchtreiniger loopt hij door, en hij komt terug zodra de cloud hem toont;
- een timer die in de app is gestart, kunt u alleen annuleren als de luchtreiniger precies één uitschakeltimer meldt. Anders wordt er niets geannuleerd en verwijst een melding u naar de app.
- lukt het starten van de timer niet direct na het inschakelen van de luchtreiniger, wacht dan enkele seconden en probeer het opnieuw: er is niets gestart.

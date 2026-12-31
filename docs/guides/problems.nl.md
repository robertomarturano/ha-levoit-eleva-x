# Problemen, privacy en verwijderen

🇬🇧 [English](problems.md) · 🇮🇹 [Italiano](problems.it.md) · 🇪🇸 [Español](problems.es.md) · 🇫🇷 [Français](problems.fr.md) · 🇩🇪 [Deutsch](problems.de.md) · 🇵🇹 [Português](problems.pt.md)

- **Een bediening springt terug naar de oude waarde.** De cloud heeft de wijziging niet binnen de termijn bevestigd. Home Assistant laat u dat met een melding weten. Kijk in de app of op de luchtreiniger voordat u het opnieuw probeert, en lees [Bevestigingstermijn](settings.nl.md#updates-en-bevestigingstermijn).
- **Display inschakelen is niet te gebruiken.** Zet lichtdetectie uit en wacht een paar minuten tot de cloud het bevestigt. (VeSync antwoordt met fout 11017000 als het display wordt gewijzigd terwijl lichtdetectie aan staat.) Op de Eleva is het ook in de modus Slaap niet beschikbaar: kies een andere modus.
- **“Deze functie is nog niet op uw model geprobeerd”.** Zie [Functies die op uw model nog niet zijn geprobeerd](compatibility.nl.md#functies-die-op-uw-model-nog-niet-zijn-geprobeerd).
- **“De opdracht is mislukt of de luchtreiniger is niet beschikbaar”.** Het is niet zeker of de opdracht is aangekomen. Kijk op de luchtreiniger of in de app, controleer of de luchtreiniger aan en online is, wacht een minuut en probeer het dan nog één keer.
- **Geen enkele entiteit is beschikbaar.** Controleer in de VeSync-app of de luchtreiniger online is. Als Home Assistant start terwijl internet of VeSync niet bereikbaar is, wacht de integratie en maakt ze vanzelf verbinding; het wachtwoord klopt nog steeds.
- **Na een stroomstoring staat de luchtreiniger uit.** Als de stroom terug is, blijven de Eleva 300X (EU) en de EverestAir uit en gaat een lopende timer verloren. Bij de Eleva blijft “Geluid dempen” aan of uit staan, zoals het was. De EverestAir schakelt zijn display weer in. Zodra u de luchtreiniger inschakelt, gaat de luchtuitlaat open op 75°, ook als u iets anders had gekozen. Andere modellen zijn niet geprobeerd.
- **Een luchtreiniger die u uit het VeSync-account hebt verwijderd, staat nog in Home Assistant.** De entiteiten zijn niet beschikbaar. Open de apparaatpagina en verwijder het apparaat via het menu. Home Assistant weigert dit zolang de luchtreiniger nog in het account staat, ook als hij offline is. Registreert u hem opnieuw, dan komt hij vanzelf terug.
- **De VeSync-app zegt “te veel pogingen”, of alle entiteiten zijn tijdens ondersteuning, discovery of koppelen niet meer beschikbaar.** Zet de ondersteunings- en discoverymodus uit, stop een lopende koppeling en gebruik de app een tijdje niet. Herlaad de integratie niet en meld u niet opnieuw aan: ze probeert het vanzelf opnieuw.

**Privacy.** Deel alleen de diagnosebestanden en lees ze eerst. Deel nooit wachtwoorden, toegangstokens of account- en apparaat-ID’s.

**Verwijderen.** Verwijder de vermelding Levoit Eleva X in Instellingen → Apparaten en diensten, verwijder de map `/config/custom_components/levoit_eleva_x` en herstart Home Assistant. De luchtreiniger blijft in uw VeSync-account. Wilt u terug naar een eerdere versie, zet dan de bewaarde map terug en herstart.

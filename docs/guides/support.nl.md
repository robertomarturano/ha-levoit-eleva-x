# Ondersteuning, discovery en functies koppelen

🇬🇧 [English](support.md) · 🇮🇹 [Italiano](support.it.md) · 🇪🇸 [Español](support.es.md) · 🇫🇷 [Français](support.fr.md) · 🇩🇪 [Deutsch](support.de.md) · 🇵🇹 [Português](support.pt.md)

## Ondersteuningsmodus

Deze legt vast hoe de VeSync-cloud antwoordt, om de oorzaak van een probleem te vinden. Er gaan geen opdrachten naar de luchtreiniger.

1. Open Configureer → **Ondersteuning en discovery** en zet **Ondersteuningsmodus** aan.
2. Kies na hoeveel minuten hij zichzelf uitschakelt: 60–240, standaard 60. Bij het opslaan wordt de integratie herladen. Wilt u langer vastleggen, zet de modus dan uit en weer aan: als u de minuten wijzigt terwijl hij aan staat, verschuift het einde niet.
3. Doe één keer wat niet werkt.
4. Open het menu met drie puntjes van de integratievermelding en kies **Download diagnostieken**. Lees het bestand voordat u het deelt.
5. Zet de modus uit. Het rapport blijft bewaard: u kunt het ook na afloop nog downloaden, totdat u een nieuwe sessie start.

**Let op:** VeSync beperkt de verzoeken van elk account. Een ondersteunings- of discoverysessie doet met één Eleva ongeveer 360 verzoeken per uur, in plaats van ongeveer 180. Elke extra Eleva voegt er ongeveer 240 toe, elke andere luchtreiniger ongeveer 120. In een proef werd de limiet na ongeveer 36 minuten bereikt en toonde de VeSync-app ongeveer 1 u 40 min lang “te veel pogingen”. Houd sessies kort en gebruik de app intussen zo weinig mogelijk.

## Discoverymodus en onbekende luchtreinigers

De **Discoverymodus** staat in dezelfde stap en werkt als de ondersteuningsmodus. Hij legt ook vast welke cloudwaarden veranderen als u iets in de app wijzigt. Zolang hij aan staat, heeft elke luchtreiniger een keuzelijst, **Discovery: wijziging gemaakt in de app**, en een knop, **Discovery: wijziging markeren**: wijzig iets in de app, kies wat u hebt gewijzigd en druk op de knop. De integratie kijkt dan 5 minuten mee. Er wordt niets naar de luchtreiniger gestuurd.

**Onbekende luchtreinigers.** Een Levoit-luchtreiniger die niet in de tabel staat, verschijnt alleen met sensoren, voor de waarden die hij echt meldt, en zonder bediening. Een reparatiemelding vertelt u dat. Wilt u helpen hem toe te voegen, gebruik dan de discoverymodus en stuur het diagnosebestand. U kunt ook [functies koppelen](#functies-koppelen) proberen.

## Functies koppelen

Met koppelen leert u de integratie een functie van de app die in Home Assistant niet te bedienen is. U wijzigt de functie in de app; de integratie ziet wat er is veranderd en probeert met uw toestemming enkele opdrachten. Werkt er één, dan blijft op de pagina van de luchtreiniger een schakelaar of keuzelijst voor die functie staan.

Zet om te beginnen de ondersteunings- en discoverymodus uit, open Configureer → **Functie koppelen (begeleid)**, vink de functie en het vakje voor uw toestemming aan en verzend het formulier. Tijdens de sessie staan op de pagina van de luchtreiniger **Te koppelen functie**, **Status van de koppeling** (daar leest u wat u nu moet doen) en de knoppen **Koppeling starten**, **Ja, probeer vanuit HA**, **Dit is de juiste functie**, **Dit is niet de juiste functie** en **Koppeling annuleren**. Ze verdwijnen als de sessie eindigt. Doet u 10 minuten niets, dan stopt de sessie vanzelf.

- **Tot nu toe is slechts één functie op een echte luchtreiniger gekoppeld**: Adaptieve start, op een Eleva 300X.
- Het is bedoeld voor Eleva-modellen, Vital Pet-modellen en onbekende luchtreinigers. Functies die al een eigen entiteit hebben, worden niet aangeboden.
- **Typt u zelf de naam van een functie, kies dan een neutrale**, zoals “Nachtlicht”. De naam staat in het koppelingslogboek, en dat logboek is bedoeld om te delen: gebruik geen namen van personen, kamers of netwerken. Lees het logboek voordat u het deelt.
- Tijdens het koppelen leest de integratie de cloud ongeveer 4 keer per minuut, maximaal 35 minuten per functie. Ook hier geldt de verzoeklimiet van VeSync: koppel niet lang achter elkaar. Meldt VeSync te veel verzoeken, dan stopt de sessie meteen.
- Verloopt intussen de aanmelding bij VeSync, dan stopt de sessie en zegt een melding dat. Start haar opnieuw.
- Eindigt een sessie terwijl een instelling nog gewijzigd is, dan noemt een melding de waarden die u in de app moet terugzetten.

**Koppelingen die u al hebt:** een bevestigde koppeling houdt haar entiteit. Er is één uitzondering: een koppeling van het display, de schermvergrendeling, lichtdetectie of het dempen van het geluid, op een model dat daar nu een eigen entiteit voor heeft. Die werkt niet meer en de oude entiteit blijft “Niet beschikbaar”: verwijder die zelf. Had u de stille periode als schakelaar gekoppeld, dan blijft de schakelaar en wordt de nieuwe keuzelijst **Stille periode** niet toegevoegd.

**Stap-voor-staphandleiding**, met afbeeldingen, in zeven talen: [functies koppelen met begeleiding](https://robertomarturano.github.io/ha-levoit-eleva-x/discovery-mapping.html?lang=nl).

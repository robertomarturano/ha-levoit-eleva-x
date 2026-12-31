# Minuterie

🇬🇧 [English](timer.md) · 🇮🇹 [Italiano](timer.it.md) · 🇪🇸 [Español](timer.es.md) · 🇩🇪 [Deutsch](timer.de.md) · 🇳🇱 [Nederlands](timer.nl.md) · 🇵🇹 [Português](timer.pt.md)

La minuterie éteint le purificateur. Elle fonctionne dans le purificateur, donc aussi quand Home Assistant est arrêté. Les modèles Eleva, EverestAir, Vital et Vital Pet en ont une ; elle n’a été essayée que sur l’Eleva 300X (EU) et l’EverestAir `LAP-EL551S-AEUR`.

Cliquez sur **Minuterie native** sur la page du purificateur pour ouvrir la fenêtre de la minuterie. Choisissez les heures et les minutes, ou l’une des cinq durées rapides (30 min, 1 h, 2 h, 4 h, 8 h), puis appuyez sur **Démarrer**. Les durées rapides ne font que préremplir les heures et les minutes. **Arrêter la minuterie** l’annule. Pour modifier une minuterie en cours, arrêtez-la et démarrez-en une autre. Le purificateur doit être allumé.

- La fenêtre décompte chaque seconde. **Fin de la minuterie native** indique l’heure à laquelle le purificateur s’éteindra. **Temps restant de la minuterie native** donne les secondes restantes, selon la dernière lecture du purificateur, à utiliser dans les automatisations.
- Dans une automatisation, utilisez `number.set_value` sur l’entité de la minuterie : une valeur de **1–1439** minutes la démarre, 0 l’annule. Tant qu’une minuterie est en cours, une nouvelle est refusée : envoyez d’abord 0.
- **En cas de coupure de courant, la minuterie est perdue.** Quand le courant revient, le purificateur reste éteint. Cela a été essayé sur l’Eleva 300X (EU) et sur l’EverestAir.
- Si la fenêtre ne s’ouvre pas, actualisez la page (Ctrl+F5). Le champ numérique habituel de Home Assistant continue de fonctionner.
- Après **Démarrer** ou **Arrêter la minuterie**, la fenêtre peut afficher « En attente de confirmation… ». Si elle indique « La minuterie n’a pas été confirmée », regardez dans l’application VeSync avant de réessayer : le purificateur a peut-être reçu la commande. Une notification l’indique aussi, même quand la minuterie a été démarrée par une automatisation.

Sur **EverestAir, Vital et Vital Pet**, le temps restant vient de l’état normal du purificateur, qui peut dater de plusieurs minutes. Ainsi :

- une minuterie démarrée dans l’application apparaît dans Home Assistant après environ 3 minutes, parfois plus, et sa durée totale est le premier temps restant vu ;
- une minuterie très courte (1 à 3 minutes) peut se terminer avant que Home Assistant ne la voie ;
- une minuterie démarrée depuis Home Assistant peut disparaître si le cloud ne l’a pas montrée à la fin du délai de confirmation. Elle continue dans le purificateur et réapparaît quand le cloud la montre ;
- une minuterie démarrée dans l’application ne peut être annulée que si le purificateur indique une seule minuterie d’arrêt. Sinon, rien n’est annulé et un message vous renvoie à l’application.
- si le démarrage de la minuterie échoue juste après la mise en marche du purificateur, attendez quelques secondes et réessayez : rien n’a été lancé.

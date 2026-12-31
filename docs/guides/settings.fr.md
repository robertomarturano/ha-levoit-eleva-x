# Réglages

🇬🇧 [English](settings.md) · 🇮🇹 [Italiano](settings.it.md) · 🇪🇸 [Español](settings.es.md) · 🇩🇪 [Deutsch](settings.de.md) · 🇳🇱 [Nederlands](settings.nl.md) · 🇵🇹 [Português](settings.pt.md)

Ouvrez Paramètres → Appareils et services → Levoit Eleva X → Configurer. Chaque page a un bouton **Menu principal** : il revient en arrière sans enregistrer cette page.

Il y a sept pages :

- **Enregistrement cloud** : pour effectuer une nouvelle connexion à VeSync ([Compte VeSync](#compte-vesync)).
- **Confirmation du cloud** : combien de temps Home Assistant attend le cloud.
- **Vitesses pour Alexa** : pour dire 1, 2, 3 au lieu d’un pourcentage.
- **Langue** : la langue des noms, des modes et des messages ([comment faire](automations.fr.md)).
- **Nouvelles versions** : une notification lorsqu’il y en a une ([comment](#nouvelles-versions-de-lintégration)).
- **Assistance et découverte** : pour enregistrer ce qui se passe et trouver la cause d’un problème.
- **Mapper une fonction (guidé)** : pour ajouter une fonction de l’application ([comment faire](support.fr.md#mappage-de-fonctions)).

## Actualisations et délai de confirmation

Ouvrez Configurer → **Confirmation du cloud**. Il n’y a qu’une valeur à choisir, le délai de confirmation :

- **Toutes les 120 secondes**, l’état complet de chaque purificateur est lu. Cette durée est fixée par l’intégration et ne peut pas être modifiée.
- Sur l’**Eleva**, l’état marche/arrêt, le mode, la vitesse, les PM et l’indice de qualité de l’air sont aussi lus toutes les 30 secondes. Une modification faite dans l’application se voit en 30 secondes environ. Les autres réglages et les filtres s’actualisent en 120 secondes environ, plus le retard du cloud.
- **Une fois par jour**, l’intégration demande à VeSync s’il existe un micrologiciel plus récent, avec une seule requête pour tous les purificateurs. La première est envoyée cinq minutes après le démarrage.
- **Délai de confirmation des commandes (secondes, 150–600)** : 240 par défaut. C’est la durée pendant laquelle Home Assistant continue d’afficher ce que vous avez demandé, pendant que le cloud se met à jour. Si le délai se termine avant cette mise à jour, vous revoyez la valeur du cloud. Une notification indique les commandes concernées et disparaît d’elle-même si la modification apparaît plus tard. Si vous modifiez un réglage puis lui redonnez son ancienne valeur alors que le cloud n’a pas encore montré la première modification, attendez la fin du délai : jusque-là, Home Assistant peut ne pas afficher un changement fait dans l’application et, sur l’Eleva, **Activer l’écran** peut rester indisponible un moment après la désactivation de la détection de lumière.

**Gardez un délai plus long que le retard de votre cloud.** Sur l’EverestAir, le cloud a mis jusqu’à 185 secondes pour montrer une modification. Avec un délai de 150 secondes, l’ancien mode peut réapparaître un moment à l’écran alors que le purificateur a déjà changé. Laissez 240 ou choisissez une valeur plus élevée.

Si le cloud a un bref problème, les dernières valeurs restent affichées 90 secondes au plus. Ensuite, les entités deviennent indisponibles jusqu’à la prochaine lecture correcte. Si VeSync répond qu’il y a trop de requêtes, elles deviennent indisponibles aussitôt : l’intégration attend 1 minute, puis de plus en plus longtemps, jusqu’à 15 minutes, et réessaie d’elle-même.

## Nouvelles versions de l’intégration

Ouvrez Configurer → **Nouvelles versions**. **Vérifier les mises à jour automatiquement** est activé au départ. Une fois par jour, Home Assistant demande à GitHub s’il existe une nouvelle version, et l’entité **Mise à jour de Levoit Eleva X** l’indique : elle apparaît aussi dans Paramètres → Système → Mises à jour, parmi celles qui ne peuvent pas être installées de là. Rien n’est téléchargé : pour mettre à jour, suivez les étapes du [README](../../README.fr.md#mettre-à-jour).

Elle s’adresse à ceux qui ont copié les fichiers à la main. Si vous utilisez le Marketplace ou HACS, ils vous préviennent déjà et cette entité n’existe pas. La première vérification a lieu cinq minutes après le démarrage. Si GitHub ne répond pas, il ne se passe rien et Home Assistant réessaie le lendemain.

## Connexion expirée

De temps en temps, VeSync met fin à la connexion. L’intégration se reconnecte d’elle-même. Si cela arrive juste au moment où vous utilisez la minuterie, la coupure du son, l’angle de sortie d’air, ECO, une fonction supplémentaire de l’Eleva, une fonction mappée ou n’importe quelle commande d’un Vital Pet, la commande n’est pas répétée et Home Assistant affiche : « La connexion à VeSync avait expiré et la commande n’a pas été exécutée. Réessayez. » Envoyez la commande de nouveau. Vous n’avez pas à saisir votre mot de passe. Home Assistant ne vous demande de vous reconnecter que si VeSync refuse la nouvelle connexion.

## Compte VeSync

Dans l’application VeSync, l’intégration apparaît comme un appareil nommé `HA-` suivi du nom de l’administrateur de Home Assistant. Pour effectuer une nouvelle connexion, appuyez sur le bouton **Se réauthentifier auprès du cloud**, ou ouvrez Configurer → **Enregistrement cloud**, cochez **Se réenregistrer dans le cloud maintenant** et validez. Le bouton est lié au compte : il se trouve parmi les entités de l’intégration, pas sur la page du purificateur. Une nouvelle connexion ne retire pas les anciennes entrées de la liste de VeSync. Le mot de passe reste dans l’entrée de configuration de Home Assistant.

**Vous avez changé d’adresse e-mail, de mot de passe ou de pays ?** Dans Paramètres → Appareils et services → Levoit Eleva X, ouvrez le menu à trois points de l’entrée (elle s’appelle **VeSync Cloud**) et choisissez **Reconfigurer**. Il doit s’agir du même compte VeSync. Les entités, les noms, l’historique et les réglages sont conservés. Pour un autre compte, ajoutez une nouvelle entrée.

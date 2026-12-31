# Levoit Eleva X

Intégration Home Assistant pour les purificateurs d’air Levoit, commandés par le cloud VeSync.

🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇩🇪 [Deutsch](README.de.md) · 🇳🇱 [Nederlands](README.nl.md) · 🇵🇹 [Português](README.pt.md)

> Essayée sur de vrais purificateurs : **Eleva 300X** `LAP-C341S-WEU` et **EverestAir** `LAP-EL551S-AEUR`. Pour tous les autres modèles, consultez [Purificateurs pris en charge](docs/guides/compatibility.fr.md). Home Assistant 2026.7.0 ou version ultérieure.

## Ce qu’elle apporte

- **Ventilateur** : marche et arrêt, vitesses et modes de votre modèle.
- **Mesures** : PM 1.0, PM 2.5, PM 10, qualité de l’air et durée de vie des filtres.
- **Réglages** : écran, verrouillage de l’écran, détection de lumière, coupure du son, angle de sortie d’air et fonctions supplémentaires de l’Eleva.
- **Minuterie** du purificateur lui-même : elle fonctionne même quand Home Assistant est arrêté.
- **Mappage de fonctions** : ajoute une fonction de l’application que l’intégration ne connaît pas encore.

Ce que vous voyez dépend des fonctions de votre modèle : elles figurent dans le [tableau des modèles](docs/guides/compatibility.fr.md).

## Ce que vous pouvez en faire

- Faire tourner le purificateur plus vite quand l’air est mauvais, et en silence la nuit.
- L’arrêter après un certain temps, même quand Home Assistant est éteint.
- Suivre dans le temps les valeurs PM et la qualité de l’air, et comparer les pièces.
- Recevoir une notification avant qu’un filtre soit usé.
- Utiliser un seul tableau de bord, et un seul assistant vocal, pour le purificateur et le reste de la maison.

Des automatisations prêtes se trouvent dans [Exemples d’automatisations](docs/guides/automations.fr.md#exemples-dautomatisations).

## Installer et mettre à jour

Il faut Home Assistant 2026.7.0 ou plus récent, une connexion internet et un purificateur déjà ajouté à l’application VeSync, avec un compte utilisant une adresse e-mail et un mot de passe. Avant de commencer, cherchez le code exact de votre purificateur dans le [tableau des modèles](docs/guides/compatibility.fr.md#modèles-et-fonctions).

### 1. Télécharger l’intégration

[![Levoit Eleva X](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=robertomarturano&repository=ha-levoit-eleva-x&category=integration)

**Home Assistant 2026.11 ou version ultérieure, avec le Marketplace :**

1. Appuyez sur le bouton ci-dessus et confirmez. Ou ouvrez Paramètres → Marketplace → **Ajouter grâce à un lien** et saisissez `https://github.com/robertomarturano/ha-levoit-eleva-x`. Home Assistant peut vous demander de connecter un compte GitHub.
2. Ouvrez **Levoit Eleva X** et appuyez sur **Installer**. La première fois, Home Assistant vous demande d’accepter un avertissement sur les risques des projets de la communauté.
3. Redémarrez Home Assistant.

**Home Assistant de la 2026.7 à la 2026.10, avec HACS déjà installé :**

Utilisez le même bouton, ou ajoutez `https://github.com/robertomarturano/ha-levoit-eleva-x` dans HACS comme dépôt personnalisé de type intégration. Téléchargez ensuite **Levoit Eleva X** et redémarrez Home Assistant.

**À la main, sans le Marketplace ni HACS :**

1. Téléchargez `levoit_eleva_x-X.Y.Z-install.zip` depuis la [dernière version](https://github.com/robertomarturano/ha-levoit-eleva-x/releases/latest).
2. Faites une copie du dossier `/config/custom_components/levoit_eleva_x`, s’il existe déjà.
3. Extrayez le ZIP de sorte que `/config/custom_components/levoit_eleva_x/manifest.json` existe.
4. Redémarrez Home Assistant, puis actualisez la page du navigateur (Ctrl+F5).

### 2. Connecter le compte VeSync

Ouvrez Paramètres → Appareils et services → **Ajouter une intégration**, choisissez **Levoit Eleva X** et saisissez ces trois valeurs :

- **Adresse e-mail** : l’adresse de votre compte VeSync.
- **Mot de passe** : le mot de passe du même compte.
- **Pays** : le pays choisi dans le compte VeSync. Celui défini dans Home Assistant est proposé. Il détermine le serveur VeSync utilisé.

Vos purificateurs apparaissent avec leurs entités. Celles que vous voyez, et ce que fait chacune, sont expliquées dans [Commandes](docs/guides/controls.fr.md). Si quelque chose est indisponible, consultez [Problèmes](docs/guides/problems.fr.md).

Si le formulaire affiche une erreur :

- **« Échec de l’authentification »** : vérifiez l’adresse et le mot de passe en vous connectant à l’application VeSync. La validation en deux étapes n’est pas prise en charge : si elle est activée dans votre compte VeSync, désactivez-la.
- **« Impossible de se connecter à VeSync ou limite de requêtes du cloud atteinte »** : le mot de passe est peut-être correct. Attendez quelques minutes et réessayez.
- **« Aucun purificateur Levoit pris en charge n’a été trouvé »** : vérifiez le pays, et que le purificateur figure bien dans ce compte et dans le [tableau](docs/guides/compatibility.fr.md#modèles-et-fonctions).

Home Assistant peut aussi trouver lui-même le purificateur, quand celui-ci rejoint le même réseau avec un nom qui commence par `levoit-`. L’intégration apparaît alors parmi celles découvertes ; les trois valeurs sont tout de même à saisir. Cela n’a pas encore été essayé.

### Mettre à jour

- **Avec le Marketplace ou HACS :** la mise à jour apparaît dans les Paramètres. Installez-la et redémarrez Home Assistant.
- **À la main :** répétez les étapes avec le nouveau fichier ZIP. Dans les deux cas, lisez d’abord le [journal des modifications](CHANGELOG.md).

**Pourquoi un compte GitHub :** cette intégration s’ajoute à partir de son adresse ; Home Assistant demande donc à GitHub s’il existe une nouvelle version. Vous connectez votre compte gratuit une seule fois, et Home Assistant ne lit que des informations publiques. Si vous le déconnectez, l’intégration continue de fonctionner, mais vous ne recevez plus les notifications de mise à jour. Avec le fichier ZIP, aucun compte n’est nécessaire : l’intégration cherche elle-même une nouvelle version une fois par jour ([comment](docs/guides/settings.fr.md#nouvelles-versions-de-lintégration)).

Lors d’une mise à jour, gardez l’entrée existante : les noms, les ID d’entité et les réglages sont conservés. Un nouveau purificateur ajouté à l’application VeSync apparaît tout seul dans Home Assistant, en général en moins d’une minute.

### Revenir à une version antérieure

- **Avec le Marketplace :** ouvrez **Levoit Eleva X**, choisissez **Installer une autre version** dans le menu, puis redémarrez Home Assistant.
- **À la main :** restaurez le dossier que vous aviez sauvegardé et redémarrez Home Assistant.

### Supprimer

1. Supprimez l’entrée **Levoit Eleva X** dans Paramètres → Appareils et services.
2. Appuyez sur **Désinstaller** dans le Marketplace, retirez-la de HACS ou supprimez le dossier `/config/custom_components/levoit_eleva_x`.
3. Redémarrez Home Assistant. Le purificateur reste dans votre compte VeSync.

## Limites connues

- L’intégration ne fonctionne que par internet : si le cloud VeSync ou votre ligne est en panne, vous ne pouvez rien commander. Il n’existe pas de contrôle local.
- VeSync ne publie pas d’interface officielle pour cela. Un changement de son côté peut arrêter l’intégration.
- Un changement peut mettre quelques minutes à apparaître ([pourquoi](docs/guides/settings.fr.md#actualisations-et-délai-de-confirmation)).
- VeSync limite les requêtes de chaque compte ; l’application et l’intégration partagent cette limite.
- Seuls les purificateurs d’air sont pris en charge. Les humidificateurs, ventilateurs, prises et autres produits VeSync sont ignorés ; l’intégration officielle VeSync les prend peut-être en charge. Si vous utilisez les deux avec le même compte, chaque purificateur apparaît deux fois et les requêtes des deux comptent pour la même limite. Désactiver un appareil dans l’une des deux ne réduit pas les requêtes de cette intégration.
- Les heures de la plage silencieuse et le nettoyage automatique des modèles Vital Pet sont seulement dans l’application.

## Documentation

Toutes les pages se trouvent dans l’[index](docs/README.fr.md) : commandes, minuterie, réglages, Alexa, automatisations, mappage de fonctions, problèmes et suppression.

## Licence

Utilisation gratuite à des fins non commerciales, y compris pour la modifier et la partager, selon la [PolyForm Noncommercial License 1.0.0](LICENSE). L’utilisation commerciale nécessite l’autorisation écrite de l’auteur, Roberto Marturano. La police des drapeaux dans `frontend/assets` a sa propre licence, l’OFL.

## Remerciements

Aux auteurs de [pyvesync](https://github.com/webdjoe/pyvesync) (licence MIT), la bibliothèque avec laquelle cette intégration communique avec VeSync. C’est un projet distinct : les problèmes de cette intégration se signalent ici, pas là-bas.

Projet indépendant, ni réalisé ni pris en charge par Levoit ou VeSync : consultez l’[avertissement](DISCLAIMER.md).

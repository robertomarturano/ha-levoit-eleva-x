# Assistance, découverte et mappage de fonctions

🇬🇧 [English](support.md) · 🇮🇹 [Italiano](support.it.md) · 🇪🇸 [Español](support.es.md) · 🇩🇪 [Deutsch](support.de.md) · 🇳🇱 [Nederlands](support.nl.md) · 🇵🇹 [Português](support.pt.md)

## Mode assistance

Il enregistre comment le cloud VeSync répond, pour trouver la cause d’un problème. Il n’envoie aucune commande au purificateur.

1. Ouvrez Configurer → **Assistance et découverte** et activez **Mode assistance**.
2. Choisissez après combien de minutes il s’arrête tout seul : 60–240, 60 par défaut. L’enregistrement de ce réglage recharge l’intégration. Pour prolonger une session, désactivez le mode puis réactivez-le : modifier le nombre de minutes pendant qu’il est actif ne change pas l’heure de fin.
3. Faites une fois ce qui ne fonctionne pas.
4. Ouvrez le menu à trois points de l’entrée de l’intégration et choisissez **Télécharger les diagnostics**. Lisez le fichier avant de le partager.
5. Désactivez le mode. Le rapport est conservé : vous pouvez encore le télécharger une fois le mode terminé, jusqu’à ce que vous en commenciez un nouveau.

**Attention :** VeSync limite les requêtes de chaque compte. Avec un seul Eleva, une session d’assistance ou de découverte fait environ 360 requêtes par heure, au lieu d’environ 180. Chaque Eleva supplémentaire en ajoute environ 240, chaque autre purificateur environ 120. Lors d’un essai, la limite a été atteinte après environ 36 minutes et l’application VeSync a affiché « trop de tentatives » pendant environ 1 h 40. Faites des sessions courtes et utilisez l’application le moins possible pendant ce temps.

## Mode découverte et purificateurs inconnus

Le **Mode découverte** se trouve à la même étape et fonctionne comme le mode assistance. Il enregistre aussi quelles valeurs du cloud changent quand vous modifiez quelque chose dans l’application. Tant qu’il est actif, chaque purificateur a une liste, **Découverte : modification faite dans l’application**, et un bouton, **Découverte : marquer la modification** : modifiez quelque chose dans l’application, choisissez ce que vous avez modifié, appuyez sur le bouton. L’intégration observe pendant 5 minutes. Rien n’est envoyé au purificateur.

**Purificateurs inconnus.** Un purificateur Levoit absent du tableau apparaît avec des capteurs seulement, pour les valeurs qu’il communique vraiment, et sans commandes. Une notification dans Corrections vous le signale. Pour aider à l’ajouter, utilisez le mode découverte et envoyez le fichier de diagnostic. Vous pouvez aussi essayer le [mappage de fonctions](#mappage-de-fonctions).

## Mappage de fonctions

Le mappage apprend à l’intégration une fonction de l’application qui n’a pas de commande dans Home Assistant. Vous modifiez la fonction dans l’application ; l’intégration voit ce qui a changé et, avec votre consentement, essaie quelques commandes. Quand l’une d’elles marche, un interrupteur ou une liste pour cette fonction reste sur la page du purificateur.

Pour commencer, désactivez les modes assistance et découverte, ouvrez Configurer → **Mapper une fonction (guidé)**, cochez la fonction et la case de consentement, puis validez. Pendant la session, la page du purificateur affiche **Fonction à mapper**, **État du mappage** (qui vous dit quoi faire à chaque étape) et les boutons **Démarrer le mappage**, **Oui, essayer depuis HA**, **C’est la bonne fonction**, **Ce n’est pas la bonne fonction** et **Annuler le mappage**. Ces éléments disparaissent à la fin de la session. Si vous ne faites rien pendant 10 minutes, la session se termine toute seule.

- **Une seule fonction a été mappée jusqu’ici sur un vrai purificateur** : Démarrage adaptatif, sur un Eleva 300X.
- Le mappage concerne les modèles Eleva, les Vital Pet et les purificateurs inconnus. Les fonctions qui ont déjà leur propre entité ne sont pas proposées.
- **Si vous saisissez vous-même le nom d’une fonction, choisissez un nom neutre**, comme « Veilleuse ». Le nom apparaît dans le journal du mappage, et ce journal est fait pour être partagé : n’utilisez pas de nom de personne, de pièce ou de réseau. Lisez le journal avant de le partager.
- Pendant le mappage, l’intégration lit le cloud environ 4 fois par minute, jusqu’à 35 minutes par fonction. La limite de requêtes de VeSync s’applique ici aussi : ne mappez pas pendant de longues périodes. Si VeSync répond qu’il y a trop de requêtes, la session s’arrête aussitôt.
- Si la connexion à VeSync expire entre-temps, la session s’arrête et une notification l’indique. Relancez-la.
- Si une session se termine alors qu’un réglage est encore modifié, une notification indique les valeurs à rétablir dans l’application.

**Mappages que vous avez déjà :** un mappage confirmé garde son entité. Il y a une exception : un mappage de l’écran, de son verrouillage, de la détection de lumière ou du son, sur un modèle qui a maintenant sa propre entité pour cette fonction. Il ne fonctionne plus et son ancienne entité reste indisponible : supprimez-la à la main. Si vous aviez mappé la plage silencieuse comme interrupteur, l’interrupteur reste et la nouvelle liste **Plage silencieuse** n’est pas ajoutée.

**Guide étape par étape**, avec des illustrations, en sept langues : [mappage de fonctions guidé](https://robertomarturano.github.io/ha-levoit-eleva-x/discovery-mapping.html?lang=fr).

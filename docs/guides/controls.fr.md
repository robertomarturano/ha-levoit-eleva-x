# Commandes

🇬🇧 [English](controls.md) · 🇮🇹 [Italiano](controls.it.md) · 🇪🇸 [Español](controls.es.md) · 🇩🇪 [Deutsch](controls.de.md) · 🇳🇱 [Nederlands](controls.nl.md) · 🇵🇹 [Português](controls.pt.md)

Après une commande, le cloud peut mettre quelques minutes à montrer le nouvel état. En attendant, le bouton, le curseur ou la liste garde son aspect habituel et affiche ce que vous avez demandé ([Délai de confirmation](settings.fr.md#actualisations-et-délai-de-confirmation)). L’intégration ne répète pas une commande d’elle-même, à une exception près : si la connexion à VeSync avait expiré, elle se reconnecte et envoie la commande une fois de plus. Les commandes qui ne sont jamais répétées sont indiquées dans [Connexion expirée](settings.fr.md#connexion-expirée).

## Vitesse et mode

- Choisir une vitesse fait passer le purificateur en **Manuel**. Sur l’Eleva, choisir une vitesse ou un mode quand le purificateur est éteint l’allume aussi.
- **Vitesses et Turbo** : sur l’Eleva et sur l’EverestAir, le curseur a les vitesses 1, 2 et 3 (33, 66 et 100 %), comme dans l’application. Turbo est un mode, plus fort que la vitesse 3, et n’affiche pas de pourcentage ; sur l’Eleva, le capteur « Vitesse actuelle du ventilateur » indique alors 4. « Diminuer la vitesse » depuis Turbo passe à la vitesse 3. Tant que la vitesse est inconnue, par exemple pendant quelques minutes après le choix d’Automatique ou de Sommeil, « Diminuer la vitesse » éteint le purificateur. Jusqu’à la version 0.9.0, 100 % sur l’Eleva correspondait à Turbo : une automatisation qui l’utilisait pour Turbo doit maintenant choisir le mode `turbo`.
- Sur les modèles à quatre vitesses, le curseur a les positions 25, 50, 75 et 100 %. En Turbo, « Augmenter la vitesse » n’a aucun effet.
- **ECO** (EverestAir seulement) est le mode Automatique avec le profil économe en énergie de l’application. Il se choisit dans la liste des modes du ventilateur. Si ECO est refusé, le purificateur peut rester en Automatique. Choisir ensuite **Automatique** quitte ECO. Un autre profil choisi dans l’application n’est pas modifié. Essayé sur l’EverestAir `LAP-EL551S-AEUR`.
- **Animaux** (Vital) et les trois modes de bouclier anti-odeurs (Vital Pet, Vital Pet Pro) sont ceux de l’application. Le nettoyage automatique des Vital Pet n’est pas disponible. Pas essayés sur un purificateur.
- L’Eleva a aussi deux capteurs. **Mode actuel** indique Éteint, Manuel, Automatique, Sommeil ou Turbo. **Vitesse actuelle du ventilateur** donne la vitesse à laquelle le ventilateur tourne réellement : de 1 à 3, ou 4 pour Turbo ; quand le purificateur est éteint, la valeur est 0 ou inconnue.

## Angle de sortie d’air (EverestAir)

Choisissez 45°, 60°, 75° ou 90°. Le purificateur doit être allumé : Home Assistant ne l’allume pas à votre place et vous le signale. 45° et 90° ont été essayés sur l’EverestAir `LAP-EL551S-AEUR`.

## Écran et détection de lumière

Quand **Détection de lumière** est activée, c’est le purificateur qui gère l’écran. C’est pourquoi **Activer l’écran** ne peut pas être utilisé tant que la détection de lumière n’est pas désactivée. Sur l’Eleva, la commande reste indisponible jusqu’à ce que le cloud le confirme ; sur l’EverestAir et le Vital, la commande est refusée avec un message. En mode Sommeil, l’écran de l’Eleva ne peut en aucun cas être changé, comme dans l’application. L’intégration ne désactive pas la détection de lumière à votre place. **Verrouillage de l’écran** bloque les touches du purificateur.

Sur les Vital Pet, l’écran et le verrouillage sont envoyés avec d’autres réglages, copiés du dernier état. Si le purificateur ne les a pas communiqués, rien n’est envoyé et un message l’indique. Réessayez après la prochaine actualisation.

## Couper le son

Quand cette option est activée, le purificateur n’émet aucun son. Le purificateur doit déjà être allumé. Pendant quelques minutes après un changement, jusqu’à sa confirmation par le cloud, le changement inverse est refusé avec un message. Cette commande n’existe pas sur tous les Eleva : voir le [tableau](compatibility.fr.md#modèles-et-fonctions).

## Veilleuse (Core 200S)

La petite lumière du purificateur : allumée, tamisée ou éteinte. Elle n’a pas été essayée sur un purificateur.

## Fonctions supplémentaires de l’Eleva

Ces six fonctions de l’application n’ont plus besoin du mappage : elles se trouvent sur la page du purificateur, parmi les entités de configuration. **Sur le 300X (EU), les six ont été essayées depuis Home Assistant**, Démarrage adaptatif avec l’interrupteur créé par le mappage ; l’option **Programmée** de la plage silencieuse n’a pas été essayée.

| Fonction | Ce que vous pouvez choisir |
| --- | --- |
| **Profil automatique** | Confort quotidien, Purification ciblée, Soin avancé |
| **Démarrage adaptatif** | activé / désactivé |
| **Manuel dynamique** | activé / désactivé |
| **Sommeil dynamique** | activé / désactivé |
| **Anneau lumineux** (pas sur `LAP-C342S-WUSR`) | Lumineux, Atténué |
| **Plage silencieuse** | Désactivée, Selon la lumière, Programmée |

- **Les heures de début et de fin de la plage silencieuse se règlent dans l’application VeSync.** Home Assistant ne les affiche pas et les renvoie telles quelles. Si le purificateur ne communique pas d’horaires valides, l’option **Programmée** est refusée et un message vous demande de les régler dans l’application. L’option **Désactivée** peut aussi être refusée, quand la plage réglée dans l’application est programmée mais sans horaires valides.
- Le profil et les trois interrupteurs vont ensemble. Avant une modification, l’intégration relit le purificateur et renvoie les autres valeurs telles quelles. S’il en manque une, rien n’est envoyé et un message l’indique.
- Après une modification dans l’application, attendez quelques minutes avant de changer l’une de ces fonctions depuis Home Assistant : le cloud peut encore montrer les anciennes valeurs.
- **Le profil automatique ne peut être changé que lorsque le purificateur est allumé en mode Automatique.** Dans les autres modes et à l’arrêt, il est indisponible : une automatisation doit d’abord choisir Automatique.
- **« Manuel dynamique » ne peut être changé que lorsque le purificateur est allumé en mode Manuel (pas en Turbo), et « Sommeil dynamique » que lorsque le purificateur est allumé en mode Sommeil.** Le reste du temps, ils sont indisponibles : une automatisation doit d’abord choisir le mode. Le réglage, lui, reste tel quel.
- **En mode Sommeil, l’anneau lumineux, l’écran et le son de l’Eleva ne peuvent pas être changés**, comme dans l’application VeSync : les trois commandes sont indisponibles tant qu’un autre mode n’est pas choisi.
- Si vous aviez déjà mappé l’une de ces fonctions, votre entité reste, avec son nom et son historique, et la nouvelle n’est pas ajoutée.

## Mesures

Les capteurs PM sont en µg/m³. **Indice de qualité de l’air de l’appareil** (Eleva) est le nombre donné par le purificateur. **Niveau de qualité de l’air** est son appréciation : en mots sur l’Eleva (Optimale, Moyenne, Mauvaise, Très mauvaise), sous forme de nombre de 1 (meilleur) à 4 (pire) sur les autres modèles. Une valeur absente ou impossible s’affiche comme inconnue, jamais comme un nombre inventé. Les capteurs de filtre donnent le pourcentage restant : **Durée de vie du filtre HEPA** et **Durée de vie du filtre à charbon** sur l’Eleva, **Durée de vie du filtre** sur les autres modèles. Un modèle n’a que les capteurs des valeurs qu’il communique.

Chaque valeur PM a aussi un capteur qui l’exprime en mots : **PM 1.0 · Qualité**, **PM 2.5 · Qualité** et **PM 10 · Qualité**. Ces capteurs suivent les plages ci-dessous, choisies pour cette intégration ; elles ne sont pas un indice officiel de qualité de l’air.

| PM | Excellente | Moyenne | Mauvaise | Très mauvaise |
| --- | --- | --- | --- | --- |
| PM 1.0 | 0–4 | 5–42 | 43–76 | ≥77 |
| PM 2.5 | 0–5 | 6–50 | 51–90 | ≥91 |
| PM 10 | 0–15 | 16–120 | 121–195 | ≥196 |

## Préfiltre, lumière et micrologiciel

Ces capteurs n’apparaissent que si le purificateur ou VeSync communique la valeur. **Jours restants du filtre**, **Lumière ambiante** et **Firmware** ont été essayés sur l’Eleva 300X (EU). L’application n’affiche pas **Durée de vie du préfiltre** : la comparaison n’a pas été possible.

- **Durée de vie du préfiltre** (Eleva) : le pourcentage restant avant que le préfiltre demande votre attention, selon le calcul de VeSync.
- **Jours restants du filtre** (Eleva) : les jours d’utilisation restants selon l’estimation de VeSync. Le nombre baisse avec l’utilisation, et non d’une unité par jour.
- **Lumière ambiante** (Eleva, EverestAir et Vital) : « Lumière détectée » quand le purificateur voit de la lumière dans la pièce, « Pas de lumière » quand la pièce est sombre. Si **Détection de lumière** est désactivée, la valeur est inconnue, car le purificateur ne l’actualise plus. Un changement peut mettre quelques minutes à apparaître, et une lumière allumée quelques minutes seulement peut passer inaperçue. Sur l’EverestAir essayé, ce capteur a toujours indiqué « Lumière détectée », même dans le noir : ne vous y fiez pas sur ce modèle.
- **Firmware** : vous signale que VeSync propose un micrologiciel plus récent pour le purificateur. Si le purificateur a deux micrologiciels, la version du second est entre parenthèses, comme dans l’application. Rien n’est installé : mettez le purificateur à jour dans l’application VeSync. Après la mise à jour, la notification peut rester affichée jusqu’à un jour.

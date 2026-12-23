# La méthode de travail, pour Claude

À lire en entier avant de toucher à un scan. `CLAUDE.md` donne les étapes et les commandes. Ce fichier explique **comment bien travailler** : quoi regarder, d'où viennent les défauts, comment les corriger, quand s'arrêter.

Le but : un client pose le plat sur sa table en 3D et croit voir le vrai. Seulement le plat et son assiette, nets, bien éclairés, à la vraie taille.

## Les 6 règles qui font la différence

1. **Utilisez `outils/detourer.py`. N'écrivez pas votre propre script Blender** et ne découpez pas à la main. L'outil a été réglé sur de vrais scans du café. Un script refait de zéro prend des heures et donne moins bien.
2. **`git pull --rebase` avant chaque séance.** L'outil s'améliore souvent.
3. **Regardez les images, pas les chiffres.** « Terminé sans erreur » ne veut rien dire. Ouvrez la planche `.png` à chaque essai et décrivez-vous ce que vous voyez avant de décider.
4. **Comparez toujours avec le scan d'origine.** Ajoutez `--comparer` : l'outil écrit `..._compare.png`, avec le scan en haut et le résultat en bas, vus du même endroit. C'est la seule façon de savoir si un défaut vient de Kiri ou du nettoyage.
5. **Changez une seule chose à la fois**, relancez, regardez. Sinon on ne sait pas ce qui a marché.
6. **Quatre essais au maximum par plat.** Après, le problème est dans le scan : demandez-en un nouveau.

## Travailler vite

- Tout le nettoyage tient en **une commande**. Comptez une à deux minutes.
- Lancez-la avec un délai d'au moins 5 minutes. Un traitement coupé au milieu ne laisse aucun fichier utile.
- Deux plats en même temps au maximum, sinon tout ralentit.
- Affichez seulement les lignes utiles : `| grep -aE "^>>|ERREUR|Error"`.
- N'ouvrez pas Blender avec sa fenêtre, n'installez pas d'extension, ne téléchargez pas de modèle. Rien de tout cela n'est nécessaire.
- Ne relisez pas tout le code de l'outil : la liste des options est au début du fichier.
- Mettez les chemins complets entre guillemets. Un chemin d'image relatif donné à Blender écrit le fichier ailleurs sur le disque.
- Une fois le plat envoyé, passez au suivant.

## Comment je juge un plat

Dans cet ordre, sur la planche :

1. **Le bord de l'assiette.** Régulier, sans vague, sans morceau de carton, sans encoche. S'il est faux, tout paraît faux.
2. **La forme.** Le plat est droit, rien ne manque, rien ne flotte, pas de trou.
3. **La nourriture.** On reconnaît chaque ingrédient. Les couleurs sont celles du vrai plat.
4. **La lumière.** Aucun côté noir ou jaune. Une assiette blanche est blanche tout autour.
5. **Le devant.** La première image montre le plus beau côté : la part de gâteau de trois quarts, la garniture visible.
6. **La taille.** `largeur_cm` dans le `.json` correspond à la règle.

Puis ouvrez la page de l'équipe et tournez le plat avec la souris, de près. Certains défauts ne se voient que là.

## Trouver d'où vient un défaut

Regardez le même endroit dans le scan d'origine et dans le résultat, avec `--comparer`.

| Ce que vous voyez | D'où ça vient | Ce qu'il faut faire |
|---|---|---|
| Le défaut est déjà dans le scan d'origine | Kiri n'a pas bien vu cet endroit | Un nouveau scan. Ne le peignez pas, ne l'inventez pas |
| Le scan est bon, le résultat est mauvais | Le nettoyage | Une option de l'outil, voir plus bas |
| La photo est bonne, la forme est bosselée | Surface brillante ou unie | Souvent invisible une fois la photo dessus. À corriger seulement si on le voit |
| Traînées verticales sous un croissant ou un gâteau | Le dessous était caché à l'appareil | Un tour de plus, plus bas, au prochain scan |
| Voile gris ou reflets blancs sur les parties sombres | L'affichage ajoute des reflets à la photo | Prenez la dernière version de l'outil |
| Un côté sombre ou jaune | La lumière du café est dans la photo | Dernière version de l'outil, puis `--lumiere` |
| Contour en vagues, assiette pointue | Le bord a été mal trouvé | `--seuil`, puis `--bord` |

## Régler l'outil

Partez toujours **sans option**, sauf `--diametre`. Ajoutez une option seulement pour corriger un défaut que vous avez vu.

- Reste de carton : `--bord 0.97`, puis `0.95`.
- Bord mangé : `--bord 0.995`.
- Contour faux : `--seuil 0.008`, puis `--seuil 0.02`.
- Mauvais côté devant : `--tourner 90`, `180` ou `270`.
- Trop sombre ou trop clair : `--lumiere 1.1` ou `0.92`. Pas au-delà.
- Couleurs trop fortes : `--couleurs 1`.
- La nourriture paraît délavée ou change de couleur d'un côté : `--studio 0.5`, puis `0`. C'est la force avec laquelle l'outil égalise la lumière du café.
- Assiette à bord relevé mal reconnue : `--forme creuse`. Assiette plate prise pour une creuse : `--forme plate`. L'outil écrit `assiette creuse` quand il en trouve une.

Si l'outil échoue vraiment, **ne modifiez pas `outils/`** et n'inventez pas une autre méthode. Notez le nom du scan, la commande, et ce qu'on voit sur la planche, et envoyez le tout au propriétaire avec le scan d'origine. Il corrigera l'outil pour tout le monde.

## Ce que l'outil fait, dans l'ordre

Pour comprendre un résultat, pas pour le refaire.

1. Il recoud la surface : Kiri la livre en milliers de morceaux.
2. Il trouve la table, redresse le scan, puis repère l'objet posé dessus.
3. Il suit le bord de l'assiette sur 360 directions et s'arrête où sa couleur s'arrête.
4. Il jette la table, le carton et le dessous scanné.
5. Il lisse la porcelaine et garde le vrai bord des assiettes creuses. **La forme de la nourriture n'est jamais changée.**
6. Il mesure d'où venait la lumière du café et l'égalise. Il efface les ombres dures de l'assiette, garde les miettes et la sauce, et pose une ombre douce sous le plat.
7. Il range la photo dans une seule image propre.
8. Il rend la surface mate, car les vrais reflets sont déjà dans la photo. Il fabrique un dessous d'assiette neuf, met la vraie taille et pose le plat à zéro.

## Un bon scan vaut mieux que dix essais

- Lumière douce, près d'une fenêtre sans soleil direct. Les ombres dures restent dans la photo.
- Fond uni d'une autre couleur que l'assiette. Rien d'autre autour.
- Trois tours complets : au ras de la table, à mi-hauteur, presque au-dessus. Le tour bas évite les traînées sous la nourriture.
- Ne bougez jamais l'assiette : c'est vous qui tournez.
- Scannez vite : une crème qui fond ou une sauce qui coule donne une forme floue.

## Ne jamais

- Fabriquer ou réparer un plat avec une IA d'images ou de 3D.
- Dire qu'un plat est bon sans avoir regardé sa planche.
- Envoyer un plat « presque bon » : il finit devant un client.
- Toucher à `site/`, `equipe/`, `outils/` ou aux plats des autres.

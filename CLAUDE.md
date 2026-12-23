# Cacao, menu 3D : instructions pour Claude

Répondez dans la langue de la personne (français, arabe, darija ou anglais), avec des mots simples. Elle n'est pas forcément développeur : faites le travail vous-même.

Ce dépôt contient le menu 3D d'un vrai café. L'équipe scanne les plats avec Kiri Engine. **La personne donne le fichier Kiri, et c'est tout. Vous faites le reste** : garder seulement le plat et son assiette, nettoyer, envoyer. Le résultat apparaît tout seul sur https://cacao-menu-3d.vercel.app/equipe

**Lisez d'abord [`METHODE.md`](METHODE.md) en entier** : comment juger un plat, trouver d'où vient un défaut et le corriger sans perdre de temps.

Dès que la personne dit « nettoie », « envoie », « j'ai mis un scan », ou donne un fichier `.glb`, suivez les étapes ci-dessous, dans l'ordre, sans en sauter.

(Si la personne est le propriétaire du projet, compte GitHub `Abnreleases`, et demande autre chose que d'ajouter un plat, faites ce qu'elle demande : les interdictions sur `site`, `equipe` et `outils` ne la concernent pas.)

## 1. Préparer

- `git pull --rebase` pour avoir la dernière version de l'outil et de la liste.
- Trouver Blender 4.2 ou plus récent :
  - Windows : `C:\Program Files\Blender Foundation\Blender *\blender.exe`
  - Mac : `/Applications/Blender.app/Contents/MacOS/Blender`
  - Linux : `blender`
- S'il manque, demandez l'accord, puis installez-le : `winget install -e --id BlenderFoundation.Blender` (Windows) ou `brew install --cask blender` (Mac). Sinon : https://www.blender.org/download/

## 2. Trouver les scans

Les fichiers Kiri sont dans `a-traiter/`, ou là où la personne le dit. Kiri les appelle tous `3DModel.glb`. Ne modifiez pas et n'effacez pas les originaux. Plusieurs scans : traitez-les tous, deux à la fois au maximum.

Demandez **une seule fois**, dans un seul message :

1. Le prénom de la personne, s'il n'est pas connu.
2. Le diamètre réel de chaque assiette en centimètres, mesuré à la règle d'un bord à l'autre. Cette taille sert à la réalité augmentée : une erreur se voit sur la table du client. Si la personne ne sait pas, prenez 27 et écrivez « taille à vérifier » dans le message du commit.

## 3. Nettoyer

Nom du résultat : `prenom-numero.glb`, en minuscules et sans accent, avec le premier numéro libre (par exemple `zineddine-3.glb`). Les noms déjà pris : `git ls-tree --name-only HEAD produits-3d/`. Le dossier `produits-3d` peut manquer sur le PC, c'est normal : les plats des autres ne sont pas téléchargés.

```
"CHEMIN/DE/blender" -b --factory-startup -P outils/detourer.py -- "a-traiter/3DModel.glb" "a-traiter/propre/zineddine-3.glb" --diametre 27 --comparer
```

Comptez une à trois minutes selon l'ordinateur, et donnez à la commande un délai d'au moins 5 minutes. L'outil enlève la table et le carton, redresse le plat, coupe au bord de l'assiette, lisse la porcelaine, égalise la lumière, refait le dessous et met la vraie taille. La nourriture n'est jamais modifiée. Il écrit le `.glb`, une planche `.png` et des mesures `.json`.

## 4. Regarder la planche. Obligatoire

**Ouvrez le `.png` et le `_compare.png`, et regardez-les vraiment**, même si l'outil n'a rien signalé. En haut : devant, droite, derrière, gauche. En bas : dessus, côté, dessous.

| Ce que vous voyez | À faire |
|---|---|
| Du carton, de la table ou une ombre reste autour | `--bord 0.97`, puis `0.95` |
| Le bord de l'assiette est mangé | `--bord 0.995` |
| Le contour part n'importe où, ou un morceau manque | `--seuil 0.008`, puis `--seuil 0.02` |
| Le plus beau côté n'est pas devant (première image) | `--tourner 90`, `180` ou `270` : la 2e, 3e ou 4e image passe devant |
| Trop sombre, ou trop clair | `--lumiere 1.1`, ou `--lumiere 0.92` |
| Couleurs trop fortes | `--couleurs 1` |
| Un trou dans la nourriture, des formes fondues | Le scan est mauvais : demandez un nouveau scan |

Recommencez jusqu'à ce que tout soit bon : seulement le plat et l'assiette, bord net, nourriture entière et reconnaissable, plat droit, beau côté devant. Lisez aussi `remarques` dans le `.json`.

**Quand s'arrêter.** Si quatre essais ne suffisent pas, n'envoyez rien. Dites ce qui ne va pas et proposez un nouveau scan (section « Réussir le scan »). De même, l'outil est fait pour les **assiettes**. Pour un verre, une boîte, un sandwich ou un plat sans assiette, `--sans-assiette` existe mais marche mal : si la planche n'est pas parfaite, la personne envoie le scan d'origine au propriétaire.

## 5. Envoyer

```
mkdir -p produits-3d
cp a-traiter/propre/zineddine-3.glb produits-3d/
git add --sparse produits-3d/zineddine-3.glb
git commit -m "Ajoute zineddine-3 (cheesecake, assiette 27 cm)"
git pull --rebase
git push
```

- Avant le commit, `git status` ne doit montrer que les nouveaux fichiers de `produits-3d/`. N'ajoutez jamais tout avec `git add -A` ou `git add .`.
- Si le push est refusé parce que quelqu'un a envoyé entre-temps : `git pull --rebase`, puis `git push`. **Jamais de `--force`.**
- S'il demande une connexion, la personne se connecte elle-même à GitHub dans son navigateur. Ne demandez jamais un mot de passe ou un code. Une erreur 403 veut dire que l'invitation GitHub n'est pas encore acceptée.
- Connexion lente (erreur 408) : envoyez un plat par commit et par push.

Attendez deux minutes, puis vérifiez que `https://cacao-menu-3d.vercel.app/equipe/list.json` contient le nouveau fichier. Terminez en montrant la planche à la personne, avec le **numéro** du plat et le lien de la page de l'équipe.

**Corriger un plat déjà envoyé** : même nom de fichier, il garde son numéro.

## Interdit

- Fabriquer ou compléter un plat avec une IA, inventer un ingrédient, modéliser de la nourriture à la main. Seulement le vrai scan.
- Modifier `site/` (le vrai menu des clients), `equipe/`, `outils/`, ou les plats des autres.
- Envoyer les scans d'origine, les `.png`, les `.json`, ou des informations privées. Le dépôt est public.
- Mettre un plat dans le menu, inventer un nom ou un prix. Le propriétaire s'en occupe à partir du numéro.

## Réussir le scan (à dire si le résultat est mauvais)

- Assiette posée à plat sur une surface unie, d'une autre couleur que l'assiette, avec rien d'autre autour.
- Lumière douce, sans soleil direct ni ombre dure.
- Deux tours complets : un à hauteur de table, un de haut. Le plat entier dans l'image, sans le bouger.
- Dans Kiri, exporter en **GLB** avec la meilleure texture.

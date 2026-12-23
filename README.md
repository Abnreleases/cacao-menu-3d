# Cacao, menu 3D

- Le menu : https://cacao-menu-3d.vercel.app
- La page de l'équipe, avec tous les plats envoyés : https://cacao-menu-3d.vercel.app/equipe

## Ajouter un plat avec Claude Code

Vous donnez le fichier Kiri. Claude enlève le fond, garde le plat et son assiette, et l'envoie.

### La première fois

1. Acceptez l'invitation GitHub reçue par e-mail.
2. Installez [Git](https://git-scm.com/downloads) et [Claude Code](https://claude.com/claude-code).
3. Ouvrez Claude Code dans un dossier vide et collez ceci :

```
Télécharge ce projet dans ce dossier, puis lis son CLAUDE.md et prépare tout ce qu'il faut :
git clone --filter=blob:none --sparse https://github.com/Abnreleases/cacao-menu-3d.git
cd cacao-menu-3d
git sparse-checkout set outils a-traiter
```

### Pour chaque plat

1. Mesurez l'assiette avec une règle, d'un bord à l'autre.
2. Mettez le fichier Kiri (`.glb`) dans le dossier `a-traiter`.
3. Ouvrez Claude Code dans le dossier `cacao-menu-3d` et écrivez : **« Nettoie ce scan et envoie-le. L'assiette fait 27 cm. »**
4. Deux minutes après l'envoi, le plat est sur la page de l'équipe, avec son numéro.

Si Claude travaille mal ou reste bloqué, écrivez-lui : **« Fais git pull, lis METHODE.md en entier, puis recommence ce plat en suivant cette méthode. »**

Pour corriger un plat, dites à Claude ce qui ne va pas, avec son numéro ou son nom de fichier.

## Réussir le scan

- Assiette à plat sur une surface unie, d'une autre couleur que l'assiette, rien d'autre autour.
- Lumière douce, sans soleil direct.
- Deux tours complets : un à hauteur de table, un de haut.
- Dans Kiri, exportez en **GLB**.

## Les règles

- Chacun travaille sur ses propres plats.
- Pas de plat fabriqué par une IA : seulement les vrais scans.
- Le dossier `site` est le vrai menu des clients : ne le modifiez pas.
- Gardez toujours le scan d'origine sur votre PC.
- Ce dépôt est public : n'y mettez rien de privé.
- Verres, boîtes et plats sans assiette : envoyez le scan d'origine au responsable du projet.

Un plat envoyé apparaît sur la page de l'équipe, pas dans le menu. Il entre dans le menu quand son nom, son prix et ses ingrédients sont confirmés.

# Cacao, menu 3D

- Le menu : https://cacao-menu-3d.vercel.app
- La page de l'équipe, avec tous les modèles envoyés : https://cacao-menu-3d.vercel.app/equipe

## Envoyer un modèle 3D

1. **Nettoyez le modèle** dans Blender : enlevez le carton, la table et tout ce qui n'est pas le plat. Gardez l'assiette.
2. **Réglez la vraie taille** du plat, en centimètres.
3. **Exportez en `.glb`**, moins de 10 Mo si possible.
4. **Changez le nom du fichier.** Kiri appelle tous les fichiers `3DModel.glb` : deux fichiers avec le même nom s'écrasent. Mettez votre prénom et un numéro, par exemple `zineddine-1.glb`.
5. **Envoyez-le dans le dossier [`produits-3d`](produits-3d)** (voir plus bas).
6. Attendez une ou deux minutes, puis ouvrez la page de l'équipe : votre modèle y est, avec son numéro.

### Sans rien installer

Ouvrez [`produits-3d`](produits-3d), puis **Add file**, **Upload files**. Glissez votre fichier, puis **Commit changes**. Cette méthode accepte les fichiers jusqu'à 25 Mo.

### Avec Git

```
git clone https://github.com/Abnreleases/cacao-menu-3d.git
cd cacao-menu-3d
git pull
git add produits-3d
git commit -m "Ajoute zineddine-1"
git push
```

## Corriger un modèle

Envoyez le nouveau fichier **avec le même nom**, au même endroit. Il garde son numéro.

## Les règles

- Chacun travaille sur ses propres plats.
- N'ajoutez des fichiers que dans `produits-3d`. Le dossier `site` est le vrai menu des clients : ne le modifiez pas.
- Pas de modèle fabriqué par une IA : seulement les vrais scans, nettoyés.
- Gardez toujours le scan d'origine sur votre PC.
- Ce dépôt est public : n'y mettez rien de privé.

Un modèle envoyé apparaît sur la page de l'équipe, pas dans le menu. Il entre dans le menu quand son nom, son prix et ses ingrédients sont confirmés.

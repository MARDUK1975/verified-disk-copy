# Verified Disk Copy

[English](../README.md) · [Español](README.es.md) · [Português](README.pt.md) · **Français** · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

![Animation pixel : les fichiers sont copiés, chacun est vérifié et celui qui est endommagé est recopié](demo.gif)

Vous avez copié un disque plein de photos et de souvenirs. Tout est-il arrivé intact ? Ce petit programme copie un dossier ou un disque entier, puis relit la copie et vérifie chaque fichier.

## Utilisation

1. Installez [Python](https://www.python.org/downloads/) 3.8 ou plus récent et téléchargez `verified_copy.py`.
2. Lancez ceci et répondez aux questions, qui sont en anglais. Choisissez 1 pour copier et tapez `yes` pour commencer :

   ```
   python verified_copy.py
   ```

3. À la fin, éjectez le disque de destination et rebranchez-le. Ainsi, la vérification lit le disque et non la mémoire de l’ordinateur.
4. Relancez-le et choisissez 2 pour vérifier.

### Si vous préférez les commandes

```
python verified_copy.py copy SOURCE DESTINATION
python verified_copy.py verify DESTINATION
```

## Ce que signifie le résultat

- `VERIFIED` : tous les fichiers copiés sont intacts.
- `NOT VERIFIED` : un fichier manque, est endommagé ou n’a pas pu être lu. Le rapport indique lesquels.
- `STOPPED` : impossible de continuer. Le message dit pourquoi.

## Ce qu’il garantit

- Il lit seulement l’original. Il ne le modifie et ne l’efface jamais.
- Il ne remplace et n’efface jamais de fichiers dans la destination. Une copie endommagée est déplacée dans `_verified-copy/set-aside`.
- Vous pouvez l’arrêter, ou subir une coupure de courant : la même commande reprend là où il en était.
- Les registres et le rapport restent dans `_verified-copy`, à l’intérieur de la copie. Ils contiennent les noms de vos fichiers.
- Il n’utilise pas Internet.

## Avant de lui faire confiance

- **N’effacez pas l’original parce que vous avez une seule copie.** Gardez-en au moins deux, dans des lieux différents.
- Si un disque fait des bruits anormaux, se déconnecte ou donne des erreurs de lecture, n’utilisez pas ceci. Le lire peut aggraver son état : demandez l’aide d’un professionnel.
- Il ne synchronise pas deux dossiers. Si un original change plus tard, il vous prévient et ne touche pas à l’ancienne copie.
- Il conserve le contenu, les noms et la date de modification. Il ne conserve ni les permissions, ni la date de création, ni les liens ; les liens ignorés figurent dans le rapport.
- Des centaines de milliers de petits fichiers peuvent prendre de nombreuses heures.
- Testé sous Windows 11 et Linux avec 18 tests qui abîment des copies exprès. Non testé sous macOS.

## Lancer les tests

```
python -m unittest -v
```

## Crédits

Code et documentation écrits par Claude, un modèle d’IA d’Anthropic.

## Licence

[MIT](../LICENSE)

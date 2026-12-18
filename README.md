# La chute de l’Arizona

Site statique encyclopédique, en français, sur la chute du gouvernement fédéral belge De Wever, dit « Arizona » (N-VA, MR, Les Engagés, Vooruit, CD&V). Les faits couverts vont des élections du 9 juin 2024 au 18 décembre 2026, une semaine après la démission acceptée par le roi le 12 décembre.

Chaque affirmation renvoie par une note numérotée à une source publique. Les points incertains ou contradictoires portent la mention « à vérifier ».

## Pages

| Fichier | Contenu |
|---|---|
| `index.html` | Article principal, fiche synthétique, chiffres clés |
| `gouvernement.html` | Formation, composition, sièges (graphique), réformes, contestation |
| `chronologie.html` | Plus de cinquante dates, filtrables par année et par thème |
| `budget.html` | Déficit, dette, accords successifs, points de blocage |
| `chute.html` | Récit des six dernières semaines, réactions, analyses |
| `acteurs.html` | Palais, Premier ministre, partis, opposition, experts, organisations |
| `suite.html` | Affaires courantes, douzièmes provisoires, scénarios, précédents |
| `glossaire.html` | Vocabulaire politique et budgétaire |
| `sources.html` | Méthode, limites et bibliographie complète générée |

Le fichier `google904c7912b51bcbda.html` (validation Google Search Console) est conservé tel quel à la racine.

## Publier avec GitHub Pages

Le site n’a besoin d’aucune compilation côté GitHub : les pages HTML générées sont versionnées à la racine. Dans le dépôt, ouvrez **Settings → Pages**, choisissez **Deploy from a branch**, la branche `main` et le dossier `/ (root)`. Le fichier `.nojekyll` désactive le traitement Jekyll.

L’adresse attendue est `https://ouaisfieu.github.io/chute-arizona/`. Si elle change (domaine personnalisé), modifiez `URL_BASE` dans `src/build.py` (balises canoniques et `sitemap.xml`) ainsi que `robots.txt`.

## Modifier le contenu

Les pages sont générées par un petit script Python, sans dépendance :

```sh
python3 src/build.py
```

- `src/pages/*.html` : le texte de chaque page. La première ligne contient les métadonnées (`<!--meta {...} -->`).
- `src/sources.json` : le registre des sources (média, date, titre, URL, langue, remarques d’accès).
- Dans le texte, `[[ref:identifiant]]` ou `[[ref:id1,id2]]` crée un appel de note. Le script numérote les notes, construit la section « Notes et références » de chaque page et la bibliographie de `sources.html`, et s’arrête si une source est inconnue.
- `[[graphique:sieges]]` insère le graphique des sièges, et `[[bibliographie]]` la liste complète des sources.
- `assets/style.css` et `assets/site.js` : mise en forme (mode sombre inclus) et petites améliorations (menu mobile, filtres de la chronologie). Le site reste lisible sans JavaScript.

Après toute modification, relancez le script et versionnez les fichiers HTML régénérés.

## Couleurs des partis

Les couleurs du graphique (jaune N-VA, bleu MR, orange CD&V, turquoise Les Engagés, rouge Vooruit, violet Anders) ont été vérifiées pour la lisibilité par les personnes daltoniennes, en mode clair et sombre. Chaque segment porte aussi son nombre de sièges, et les données sont disponibles sous forme de tableau.

## Licence

Aucune licence n’a encore été choisie pour ce contenu.

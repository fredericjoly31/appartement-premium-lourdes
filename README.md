# Appartements Premium · Lourdes

Site vitrine des 4 appartements du 2 route de Pau, 65100 Lourdes (même architecture que le site d'Aspin).

- `site/` : le site publié par Netlify (accueil en 7 langues, 3 pages dédiées par langue, photos, actualités).
- `site/news.json` : les articles de la rubrique « Actualités ».
- `outils/textes/fr.py` (+ en, es, it, de, ru, hi) : tous les textes du site, une langue par fichier.
- `outils/build.py` : regénère toutes les pages, `sitemap.xml` et `robots.txt` (`python3 outils/build.py site`).
  En haut de ce fichier : `RESERVATION = ''`, à remplir le jour où un lien de réservation en ligne existe.
- `netlify.toml` : indique à Netlify de publier le dossier `site/`.

Adresse prévue : https://appartement-premium-lourdes.netlify.app

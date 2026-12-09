# Site Jokkondiral

Site statique : la **vitrine** du projet (`/`) et l'**infographie de la consultation** (`/consultation/`).

## Construire

```bash
python3 build.py              # dist/ pour le site public (organisations anonymisées)
python3 build.py --avec-noms  # noms des organisations, depuis consultation/data.noms.json (local, hors Git)
python3 build.py --artifact   # vitrine seule, lien vers l'infographie publiée sur claude.ai
```

Python 3 seul, aucune dépendance. Ouvrir `dist/index.html` ou lancer `python3 -m http.server -d dist`.

## Publier sur Netlify

`netlify.toml` lance `python3 build.py` et publie `dist/`. Deux possibilités :

- **Depuis un dépôt Git** : Netlify → *Add new site* → *Import an existing project*, choisir le dépôt ; la configuration est lue dans `netlify.toml`.
- **Sans dépôt** : `python3 build.py`, puis glisser le dossier `dist/` sur https://app.netlify.com/drop.

## Contenu

| Dossier | Rôle |
|---|---|
| `vitrine/template.html` | Page d'accueil ; jetons `{{cle}}` remplis par `build.py` |
| `vitrine/img/` | Photos (crédits en pied de page), captures du prototype (données fictives), logos officiels |
| `vitrine/icons/` | Icônes [Lucide](https://lucide.dev) v0.460.0, licence ISC |
| `consultation/template.html` | Infographie ; `__DATA__` remplacé par les réponses |
| `consultation/data.json` | Réponses **anonymisées** (versionnées) : ni nom d'organisation, ni fonction du répondant, ni email |
| `consultation/data.noms.json` | Réponses avec les noms, **local uniquement** (ignoré par Git) |

## Mettre à jour

- **Nouvelles réponses** : régénérer le fichier nettoyé avec `prep.py` (dossier de préparation des données, hors dépôt), le copier en `consultation/data.noms.json`, lancer `python3 build.py --anonymiser-donnees`, puis reconstruire. Le garde-fou de `build.py` (45 réponses, 18 pays) échouera : mettre à jour le texte de la vitrine qui cite ces chiffres, puis l'assertion.
- **État des outils** (testé / en cours / à construire) : tableaux `familles` et `liens` en bas de `vitrine/template.html`, à tenir à jour à chaque livraison.
- **Orthographe** : le site suit la charte (« Jokkondiral »). `build.py` remplace « Jokkoondiral » dans l'infographie.

## Confidentialité

Certaines réponses décrivent des pressions des autorités. Le dépôt et le site ne contiennent donc que des données anonymisées :
- le nom de chaque organisation devient « Organisation · pays n°k », y compris dans les textes libres ;
- la fonction du répondant est retirée.

`build.py` échoue si un nom d'organisation reste dans la page. Ne publier les noms (`--avec-noms`) qu'avec l'accord des organisations.

## Formulaire « Proposez votre aide »

Section `#contribuer` de la vitrine : formulaire pour les contributeurs non développeurs (fact-checking, juridique, observation, traduction, communication…). Les cartes profils pré-cochent le profil et renvoient vers le formulaire ; la carte développeurs reste liée à GitHub.

- **Réception** : Netlify Forms, formulaire `rejoindre-jokkondiral`, détecté dans `dist/index.html` au déploiement (le `<form>` doit rester écrit en dur dans `vitrine/template.html`, pas généré en JavaScript).
- **Interface entièrement maison** : envoi en `fetch` avec confirmation et erreurs intégrées à la page, validation en français, anti-spam par champ piège (`site-web`), sans reCAPTCHA. Sans JavaScript, l'envoi redirige vers `/merci/` (page générée par `build.py`).
- **À activer une fois dans Netlify** : *Forms → Enable form detection*, puis redéployer ; *Forms → Form notifications → Email notification* vers l'adresse de l'équipe.
- **Données** : stockées par Netlify (États-Unis), 100 envois par mois sur l'offre gratuite. Champs volontairement limités (pseudonyme accepté, aucun incident). Supprimer les envois sur demande depuis *Forms*, et purger régulièrement ceux déjà traités.

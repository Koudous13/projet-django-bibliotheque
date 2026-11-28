# Projet Django — Auteurs, livres et lecteurs

Application web Django avec Bootstrap 5 permettant de gérer des **auteurs**, des **livres** et des **lecteurs**, et d'associer des lecteurs aux livres qu'ils ont lus.

## Fonctionnalités

- **Modèles relationnels (`library/models.py`)** :
  - `Author` : `last_name` (nom), `first_name` (prénom)
  - `Book` : `title` (titre), `publication_year` (année de publication), `author` (`ForeignKey` vers `Author`)
  - `Reader` : `name` (nom), `books` (`ManyToManyField` vers `Book`)
- **Pages de consultation** :
  - `/` : Liste des livres (page d'accueil) affichant le titre, l'auteur, l'année de publication et les lecteurs associés.
  - `/authors/` : Liste des auteurs enregistrés (nom, prénom et livres associés).
  - `/readers/` : Liste des lecteurs avec les titres des livres lus (ou un message explicatif s'ils n'en ont aucun).
- **Formulaires `ModelForm` (POST + CSRF)** :
  - `/authors/create/` : Création d'un auteur et redirection vers `/authors/`.
  - `/books/create/` : Création d'un livre avec sélection de l'auteur et redirection vers `/`.
  - `/readers/create/` : Création d'un lecteur avec sélection multiple des livres lus et redirection vers `/readers/`.
- **Administration Django** :
  - Les trois modèles (`Author`, `Book`, `Reader`) sont enregistrés dans `/admin/`.

## Installation et exécution locale

```bash
# 1. Créer et activer l'environnement virtuel
python -m venv .venv
# Sous Windows (PowerShell) :
.\.venv\Scripts\Activate.ps1
# Sous Linux / macOS :
# source .venv/bin/activate

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Appliquer les migrations SQLite
python manage.py migrate

# 4. (Optionnel) Créer un superutilisateur pour /admin/
python manage.py createsuperuser

# 5. Lancer les tests automatisés
python manage.py test -v 2

# 6. Démarrer le serveur de développement
python manage.py runserver
```

Ouvrez ensuite [http://127.0.0.1:8000/](http://127.0.0.1:8000/) dans votre navigateur.

## Déploiement sur Vercel

Le projet inclut la prise en charge de Vercel (`config/wsgi.py`, `requirements.txt`, `WhiteNoise`, `STATIC_ROOT` et `dj-database-url`).

- Par défaut en local, la base de données utilise `db.sqlite3`.
- Sur Vercel, si la variable d'environnement `DATABASE_URL` est configurée (ex. PostgreSQL managé), elle est utilisée automatiquement ; sinon une base SQLite temporaire dans `/tmp/db.sqlite3` est initialisée au démarrage WSGI.

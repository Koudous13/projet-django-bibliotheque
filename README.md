# Projet Django — Auteurs, livres et lecteurs

Application web Django avec Bootstrap 5 permettant de gérer des **auteurs**, des **livres** et des **lecteurs**, et d'associer des lecteurs aux livres qu'ils ont lus.

## Fonctionnalités

- **Modèles relationnels & intégrité métier (`library/models.py`)** :
  - `Author` : `last_name` (nom), `first_name` (prénom) avec validation de format, normalisation des espaces et contrainte d'unicité insensible à la casse.
  - `Book` : `title` (titre), `publication_year` (année comprise entre `1000` et l'année en cours), `author` (`ForeignKey` avec `on_delete=models.PROTECT`) et contrainte d'unicité par auteur et année.
  - `Reader` : `name` (nom), `books` (`ManyToManyField` vers `Book`) et contrainte d'unicité insensible à la casse.
- **Consultation, recherche, filtres et pagination** :
  - `/` : Liste des livres avec recherche par titre/auteur/lecteur, filtres par auteur et année, et pagination.
  - `/authors/` : Liste des auteurs enregistrés avec recherche et pagination.
  - `/readers/` : Liste des lecteurs avec les titres des livres lus (ou un message explicatif s'ils n'en ont aucun), recherche et pagination.
- **CRUD complet (`ModelForm` + POST + CSRF)** :
  - Création, modification et suppression pour les auteurs (`/authors/create/`, `/authors/<id>/edit/`, `/authors/<id>/delete/`), livres (`/books/...`) et lecteurs (`/readers/...`).
  - Protection contre la suppression d'un auteur qui possède encore des livres (`ProtectedError`).
- **Administration Django, Observabilité & CI** :
  - Modèles enregistrés dans `/admin/` avec compteurs annotés.
  - Endpoint de santé JSON sur `/health/`.
  - Pipeline CI GitHub Actions (`.github/workflows/ci.yml`).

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

# 5. Lancer les vérifications et tests automatisés
python manage.py check
python manage.py test -v 2

# 6. Démarrer le serveur de développement
python manage.py runserver
```

Ouvrez ensuite [http://127.0.0.1:8000/](http://127.0.0.1:8000/) dans votre navigateur.

## Déploiement sur Vercel

Le projet est configuré pour Vercel (`config/wsgi.py`, `requirements.txt`, `WhiteNoise`, `STATIC_ROOT`, `dj-database-url`, `psycopg[binary]`, `vercel.json`).

- En local, la base de données utilise `db.sqlite3`.
- Sur Vercel, définissez `SECRET_KEY` (Secret) et idéalement `DATABASE_URL` (ex. PostgreSQL Neon) dans les variables d'environnement ; à défaut de `DATABASE_URL`, SQLite est initialisé automatiquement dans `/tmp/db.sqlite3`.

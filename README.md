# Bibliothèque ISO 25010

Application web de gestion d'une bibliothèque (catalogue, adhérents, prêts), développée et testée selon la norme **ISO/IEC 25010**.

- **Exigences** : [`docs/01-cadrage-exigences.md`](docs/01-cadrage-exigences.md)
- **Conception** : [`docs/02-conception.md`](docs/02-conception.md)
- **Matrice de traçabilité** : [`docs/04-matrice-tracabilite.md`](docs/04-matrice-tracabilite.md)
- **Rapport de conformité ISO 25010** : [`docs/05-rapport-iso25010.md`](docs/05-rapport-iso25010.md)
- **Preuves** (captures, rapports d'outils) : [`docs/preuves/`](docs/preuves/)

Technologies : Python 3.12, Django 6.1, Django REST Framework, SQLite, Gunicorn + WhiteNoise, Docker.

---

## Méthode 1 : Docker (recommandée)

**Prérequis** : [Docker Desktop](https://www.docker.com/products/docker-desktop/) installé et **lancé**, Git.

```bash
git clone https://github.com/MalekMhamdi/bibliotheque-iso25010.git
cd bibliotheque-iso25010
docker compose up --build -d
```

Attendre environ 30 secondes, puis vérifier que le conteneur est prêt :

```bash
docker compose ps        # la colonne STATUS doit afficher "(healthy)"
```

Créer un administrateur et des données de démonstration :

```bash
docker compose exec app python manage.py createsuperuser
docker compose exec app python manage.py donnees_demo
```

Ouvrir **http://localhost:8000**.

Commandes utiles :

| Action | Commande |
|---|---|
| Arrêter (les données sont conservées) | `docker compose down` |
| Relancer | `docker compose up -d` |
| Voir les journaux | `docker compose logs app --tail 50` |
| Générer 10 000 livres (tests de performance) | `docker compose exec app python manage.py generer_catalogue --livres 10000` |

> ⚠️ `docker compose down -v` **supprime le volume**, donc toutes les données.

> 🔐 En production, fournir une vraie clé secrète : `DJANGO_SECRET_KEY` (longue et aléatoire), et `DJANGO_HTTPS=1` si le site est servi en HTTPS. La valeur par défaut du `docker-compose.yml` n'est destinée qu'à un usage local.

---

## Méthode 2 : installation manuelle (développement)

**Prérequis** : Python **3.12**, Git.

### Windows (PowerShell)

```powershell
git clone https://github.com/MalekMhamdi/bibliotheque-iso25010.git
cd bibliotheque-iso25010
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py donnees_demo
python manage.py runserver
```

Si PowerShell refuse d'activer le venv (« l'exécution de scripts est désactivée ») :
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### Linux / macOS

```bash
git clone https://github.com/MalekMhamdi/bibliotheque-iso25010.git
cd bibliotheque-iso25010
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py donnees_demo
python manage.py runserver
```

Ouvrir **http://127.0.0.1:8000**.

> 💡 **Après chaque `git pull`, lancer `python manage.py migrate`.** Sinon, une erreur `no such column` ou `no such table` apparaît si un collègue a ajouté une migration.

---

## Comptes de démonstration

Créés par `python manage.py donnees_demo` (mot de passe : `Demo!2026`) :

| Compte | Rôle | Situation |
|---|---|---|
| `biblio` | Bibliothécaire | Remet, enregistre les retours, annule ; voit le tableau de bord |
| `alice` | Adhérent | 2 réservations en attente |
| `bob` | Adhérent | 1 prêt en cours, 1 prêt **en retard** |
| `chloe` | Adhérent | Pénalité de **10 €** (plafond RM-03) : ne peut plus réserver (RM-04) |
| `david` | Adhérent | 1 prêt rendu à temps, 1 réservation annulée |

Le compte **administrateur** est celui créé avec `createsuperuser` (rôle ADMIN automatique).

---

## Lancer les tests

Les tests utilisent leur propre base temporaire : ils ne touchent pas aux données de l'application.

```bash
pytest -m "not e2e"                                     # rapide : unitaires, intégration, fiabilité
playwright install chromium firefox                     # une seule fois, pour les tests E2E
pytest tests/e2e --browser chromium --browser firefox   # parcours dans un vrai navigateur (EQ-03)
pytest --browser chromium --browser firefox             # tout
```

### Outils de qualité et de sécurité

| Objectif | Commande |
|---|---|
| Couverture (EQ-07) | `pytest -m "not e2e" --cov --cov-report=term-missing --cov-report=html:docs/preuves/couverture` |
| Lint (EQ-07) | `ruff check .` et `ruff format --check .` |
| Complexité (EQ-07) | `radon cc comptes catalogue prets audit api -s -a` |
| SAST (EQ-06) | `bandit -r comptes catalogue prets audit api config -ll` |
| Dépendances (EQ-06) | `pip-audit -r requirements.txt` |
| Configuration de production (EQ-06) | `DJANGO_DEBUG=0 DJANGO_HTTPS=1 DJANGO_SECRET_KEY=<clé> python manage.py check --deploy` |
| API (EQ-03) | `newman run tests/api/bibliotheque.postman_collection.json` (Node.js requis) |
| Performance (EQ-02) | application lancée par Docker, puis `locust -f tests/perf/locustfile.py --headless -u 20 -r 5 -t 2m --host http://localhost:8000 --html docs/preuves/locust.html` |

---

## Structure du projet

```
config/      réglages Django, adresses principales, /health/
comptes/     utilisateurs, rôles, connexion, contrôle d'accès (permissions.py)
catalogue/   livres, auteurs, recherche, génération de 10 000 livres
prets/       workflow des prêts, règles métier (regles.py), tableau de bord
audit/       journal d'audit
api/         API REST (Django REST Framework)
templates/   pages communes (base, accueil, 403, 404, 500)
static/      feuille de style
tests/       unit/, integration/, fiabilite/, e2e/, api/, perf/
docs/        exigences, conception, matrice, rapport, preuves
```

---

## Problèmes fréquents

| Symptôme | Solution |
|---|---|
| `ModuleNotFoundError: No module named 'django'` | Activer le venv : `.venv\Scripts\Activate.ps1` |
| `no such column` / `no such table` | `python manage.py migrate` |
| `fixture 'page' not found` | `pip install -r requirements-dev.txt` puis `playwright install chromium firefox` |
| La page s'affiche sans style avec `runserver` | Vérifier que `DJANGO_DEBUG` n'est pas à `0` dans le terminal |
| Connexion impossible | `python manage.py changepassword <nom>` |
| `docker compose` échoue | Vérifier que Docker Desktop est lancé |

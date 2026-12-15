# 05 – Rapport de conformité ISO/IEC 25010

Ce rapport évalue l'application **Bibliothèque ISO 25010** selon les **8 caractéristiques de qualité du produit** retenues dans le cadrage. Pour chacune : l'exigence chiffrée (EQ-xx), la méthode, le **résultat réellement mesuré**, la preuve et les écarts.

> **Principe :** tous les chiffres viennent d'exécutions réelles. Ce qui n'a pas été mesuré est signalé « 🔲 », jamais estimé.

**Version évaluée :** branche `main`, Python 3.12. Tests, couverture, complexité, lint et pip-audit du **15/12/2026** avec Django 6.1.4. Locust, ZAP, Bandit et Newman du 27/11/2026 avec Django 6.1.3.

---

## Synthèse

| # | Caractéristique | Exigence | Statut | Résultat clé |
|---|---|---|---|---|
| 1 | Aptitude fonctionnelle | EQ-01 | ✅ | 17/17 exigences EF + RM testées ; **277 tests passent, 0 échec** ; 2 écarts expliqués |
| 2 | Efficacité de performance | EQ-02 | ✅ avec réserve | p95 = **47 ms** (objectif < 500 ms), 0 % d'erreurs ; non remesuré avec `gthread` |
| 3 | Compatibilité | EQ-03 | ✅ | E2E 6/6 sur **Chromium et Firefox** ; API : 17/17 assertions |
| 4 | Facilité d'utilisation | EQ-04 | ✅ partiel | Réservation en **2 clics** prouvée ; score Lighthouse non mesuré |
| 5 | Fiabilité | EQ-05 | ✅ | Rollback prouvé ; données conservées avec un nouveau conteneur |
| 6 | Sécurité | EQ-06 | ✅ partiel | 0 alerte High ; scan ZAP peu représentatif |
| 7 | Maintenabilité | EQ-07 | ✅ | Couverture **99 %**, complexité **A**, Ruff **0 erreur** |
| 8 | Portabilité | EQ-08 | ✅ partiel | Conteneur *healthy* ; guide non testé par un tiers |

---

## 1. Aptitude fonctionnelle — EQ-01

**Exigence :** 100 % des EF (EF-01 à EF-10) et des RM (RM-01 à RM-07) couvertes par au moins un test qui passe.

**Méthode :**
- **TDD** : test d'abord, puis code (captures rouge et vert dans `docs/preuves/`).
- **Pyramide de tests** : 34 unitaires, 223 d'intégration, 8 de fiabilité, 6 E2E.
- **Techniques** : valeurs limites (quota, plafond de pénalité, ISBN), partitions d'équivalence (dates), **MC/DC** pour RM-04, table de décision pour les droits, table de transitions pour les prêts.
- Chaque refus est vérifié deux fois : code HTTP **et** effet réel en base.

**Résultat :** `pytest --browser chromium --browser firefox` → **277 passed, 0 failed** le 15/12/2026 : 265 tests + 6 tests E2E × 2 navigateurs (`tous-les-tests.txt`, détail dans `docs/04-matrice-tracabilite.md`).

**Écarts :**
- **EF-01** : le cadrage prévoit une connexion par **email**. L'application utilise le **nom d'utilisateur**, comportement standard de Django. L'email reste obligatoire dans la base et unique (RM-07).
- **EF-05** : l'application affiche la liste des utilisateurs ; leur création, modification et suppression se font dans `/admin`, réservé à l'ADMIN et journalisé.

---

## 2. Efficacité de performance — EQ-02

**Exigence :** recherche et listes avec **p95 < 500 ms**, **20 utilisateurs simultanés**, **2 minutes**, **0 % d'erreurs**.

**Méthode :** Locust (`tests/perf/locustfile.py`) contre l'application dans Docker, avec un catalogue généré par `generer_catalogue`. Choix favorables : index sur `titre`, `categorie` et `statut`, pagination à 20, `prefetch_related("auteurs")`.

**Résultat** (`locust.html`, 27/11/2026) :

| Requête | Nombre | Échecs | p95 |
|---|---|---|---|
| Liste des livres | 446 | 0 | 37 ms |
| Recherche `?q=` | 358 | 0 | 49 ms |
| Page 2 | 239 | 0 | 37 ms |
| Mes prêts | 113 | 0 | 27 ms |
| **Total** | **1 196** | **0** | **47 ms** |

**Écarts :**
- **Connexion (POST) : p95 = 640 ms.** Elle est hors du périmètre (« recherche et listes ») et cette lenteur est voulue : bcrypt freine les attaques par force brute.
- Des `WORKER TIMEOUT` sont apparus avec les workers `sync` de Gunicorn. **Correction :** workers `gthread` (2 processus × 4 threads) dans le `Dockerfile`, vérifiés au démarrage (`docker-gthread.png`). 🔲 Les mesures ci-dessus datent d'avant cette correction ; Locust n'a pas été relancé. La commande est dans `README.md`.

---

## 3. Compatibilité — EQ-03

**Exigence :** parcours E2E sur **Chromium et Firefox** ; contrat de l'API vérifié.

**Méthode :** Playwright exécute chaque test E2E dans les deux navigateurs. L'API est vérifiée par une collection Postman (Newman) et par `test_api_livres.py`.

**Résultats :**
- ✅ E2E : **6/6 sur Chromium et 6/6 sur Firefox** (`tous-les-tests.txt`) : connexion réussie et refusée, ajout d'un livre avec deux auteurs, accès refusé, réservation, recherche.
- ✅ Newman : 8 requêtes, 17/17 assertions (`newman.html`).
- ✅ `test_api_livres.py` : 15/15.

**Écart :** aucun.

---

## 4. Facilité d'utilisation — EQ-04

**Exigence :** réserver en **≤ 4 clics** depuis l'accueil ; messages d'erreur explicites ; **accessibilité Lighthouse ≥ 90**.

**Méthode et conception :**
- Parcours de réservation : « Voir les livres » → « Réserver », soit **2 clics**. Le test `test_reserver_un_livre_en_4_clics_maximum` les compte.
- Messages testés : ISBN mal formé ou déjà utilisé, réservation refusée, mot de passe incorrect, accès refusé.
- Accessibilité : langue déclarée, libellés sur les champs, en-têtes de tableaux, lien « Aller au contenu », messages annoncés (`aria-live`).

**Résultats :**
- ✅ Réservation en **2 clics**, test réussi sur Chromium et Firefox.
- ✅ Messages d'erreur testés.
- 🔲 Score Lighthouse **non mesuré** : l'objectif ≥ 90 n'est donc pas prouvé. Procédure : Chrome → `F12` → Lighthouse → Accessibility → Analyze.

**Écart connu :** sur la page de connexion, le message d'erreur apparaît deux fois (le nôtre et celui de Django).

---

## 5. Fiabilité — EQ-05

**Exigence :** rien de partiel en cas d'erreur ; données conservées après un redémarrage ; aucune erreur ne fait planter le serveur.

**Méthode :** opérations de prêt dans `transaction.atomic()` ; panne simulée par les tests ; base SQLite dans un **volume Docker** indépendant du conteneur.

**Résultats :**
- ✅ `tests/fiabilite/` 8/8 : si le journal d'audit tombe en panne, aucun prêt n'est créé et aucune pénalité n'est appliquée.
- ✅ Après `docker compose down` puis `up`, le conteneur redevient **healthy** (`docker-compose-healthy.png`).
- ✅ Persistance (15/12/2026) : après reconstruction de l'image et création d'un nouveau conteneur, la base contenait déjà les données de démonstration (`persistance-docker.txt`). Elles sont dans le volume, pas dans le conteneur.

---

## 6. Sécurité — EQ-06

**Exigence :** bcrypt ; **403** testé ; **0 alerte High** pour Bandit, pip-audit et OWASP ZAP.

**Méthode :** bcrypt, protection CSRF, contrôle d'accès centralisé (`comptes/permissions.py`) et fermé par défaut, journal d'audit, secrets lus dans l'environnement. Analyses : Bandit (SAST), pip-audit (SCA), ZAP (DAST), `check --deploy`.

| Contrôle | Résultat | Objectif |
|---|---|---|
| bcrypt, 403 par rôle | testés | ✅ |
| Bandit | 0 High, 0 Medium, 1 Low | ✅ |
| pip-audit | 0 vulnérabilité avec Django 6.1.4 | ✅ |
| OWASP ZAP | 0 High, mais scan peu représentatif | ⚠️ |
| `check --deploy` | 0 problème | ✅ |

**Incident traité :** le 27/11/2026, pip-audit ne signalait rien. Relancé le 15/12/2026, il a trouvé **7 vulnérabilités publiées depuis dans Django 6.1.3**. Nous sommes passés à **6.1.4** : 0 vulnérabilité. Une analyse de dépendances doit donc être relancée régulièrement.

**Écarts :**
- **Bandit Low (B311)** : `random` dans `generer_catalogue.py`. Il sert seulement à fabriquer des livres de test, jamais un mot de passe ou un jeton : sans risque.
- **ZAP** : le premier scan a reçu 100 % de réponses 4xx, donc il a peu exploré l'application. L'adresse `host.docker.internal` est maintenant autorisée, mais 🔲 le scan n'a pas été refait : ce résultat est à prendre avec réserve.
- **ZAP Medium** : en-tête `Content-Security-Policy` absent, à ajouter en production.
- **HTTPS** : cookies sécurisés, redirection et HSTS s'activent avec `DJANGO_HTTPS=1`, désactivé en local.

---

## 7. Maintenabilité — EQ-07

**Exigence :** architecture en couches ; couverture **≥ 80 %** ; complexité **≤ 10** ; **0 erreur** de lint.

**Méthode :** une application Django par domaine ; couches présentation (vues, API) → métier (`services.py`, `regles.py`) → données (`models.py`) ; règles de calcul en fonctions pures.

| Mesure | Résultat | Objectif |
|---|---|---|
| Couverture (pytest-cov) | **99 %** | ≥ 80 % ✅ |
| Complexité (radon) | moyenne **A (1,74)**, aucune fonction au-delà du rang A | ≤ 10 ✅ |
| Lint (Ruff) | **0 erreur**, code formaté | 0 ✅ |

**Écart :** aucun sur les objectifs chiffrés.

---

## 8. Portabilité — EQ-08

**Exigence :** `docker compose up` sur une machine vierge → application disponible ; guide suivi avec succès par une autre personne.

**Méthode :** `Dockerfile` (Python 3.12, utilisateur non-root), `docker-compose.yml` (volume, contrôle de santé), configuration par variables d'environnement, dépendances de production (`requirements.txt`) séparées des outils (`requirements-dev.txt`).

**Résultats :** ✅ image construite, conteneur **healthy** · Gunicorn `gthread` actif (`docker-gthread.png`) · 🔲 le guide n'a pas été testé par une autre personne : cette partie de l'exigence n'est pas prouvée.

---

## Bilan

**Points forts :** couverture de 99 % avec des techniques variées ; règles métier isolées et testées ; trois approches de sécurité ; performance très en dessous du seuil.

**Limites de l'évaluation (non réalisé) :**
1. Score d'accessibilité Lighthouse (EQ-04).
2. Nouvelle mesure Locust avec `gthread` (EQ-02).
3. Nouveau scan ZAP (EQ-06).
4. Installation par une autre personne avec le guide (EQ-08).

**Améliorations possibles :** connexion par email ; en-tête CSP ; écrans de gestion des utilisateurs ; API des prêts ; intégration continue.

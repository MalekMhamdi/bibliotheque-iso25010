# 05 – Rapport de conformité ISO/IEC 25010

Ce rapport évalue l'application **Bibliothèque ISO 25010** selon les **8 caractéristiques de qualité du produit** retenues dans le cadrage. Pour chacune : l'exigence chiffrée (EQ-xx), la méthode, le **résultat réellement mesuré**, la preuve et les écarts.

> **Principe :** tous les chiffres viennent d'exécutions réelles. Ce qui n'a pas encore été mesuré est signalé « ⏳ », jamais estimé.

**Version évaluée :** branche `main`, Python 3.12. Mesures du 27/11/2026 avec Django 6.1.3 ; passage à Django 6.1.4 le 15/12/2026.

---

## Synthèse

| # | Caractéristique | Exigence | Statut | Résultat clé |
|---|---|---|---|---|
| 1 | Aptitude fonctionnelle | EQ-01 | ✅ | 17/17 exigences EF + RM testées, 0 échec, 2 écarts expliqués |
| 2 | Efficacité de performance | EQ-02 | ✅ (à reconfirmer) | p95 = **47 ms** (objectif < 500 ms), 0 % d'erreurs |
| 3 | Compatibilité | EQ-03 | ✅ partiel | Connexion E2E sur Chromium et Firefox ; API : 17/17 assertions |
| 4 | Facilité d'utilisation | EQ-04 | ⏳ | Réservation en 2 clics ; exécution et Lighthouse à enregistrer |
| 5 | Fiabilité | EQ-05 | ✅ partiel | Rollback prouvé ; persistance à prouver avec une donnée |
| 6 | Sécurité | EQ-06 | ✅ partiel | 0 alerte High ; ZAP à relancer |
| 7 | Maintenabilité | EQ-07 | ✅ | Couverture **99 %**, complexité **A**, Ruff **0 erreur** |
| 8 | Portabilité | EQ-08 | ✅ partiel | Conteneur *healthy* ; guide à faire suivre par un tiers |

---

## 1. Aptitude fonctionnelle — EQ-01

**Exigence :** 100 % des EF (EF-01 à EF-10) et des RM (RM-01 à RM-07) couvertes par au moins un test qui passe.

**Méthode :**
- **TDD** : test d'abord, puis code (captures rouge et vert dans `docs/preuves/`).
- **Pyramide de tests** : 34 unitaires, 223 d'intégration, 8 de fiabilité, 6 E2E.
- **Techniques** : valeurs limites (quota, plafond de pénalité, ISBN), partitions d'équivalence (dates), **MC/DC** pour RM-04, table de décision pour les droits, table de transitions pour les prêts.
- Chaque refus est vérifié deux fois : code HTTP **et** effet réel en base.

**Résultat :** 269 passed, 0 failed le 27/11/2026 (détail dans `docs/04-matrice-tracabilite.md`).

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
- Des `WORKER TIMEOUT` sont apparus avec les workers `sync` de Gunicorn. **Correction :** workers `gthread` (2 processus × 4 threads) dans le `Dockerfile`. ⏳ Locust est à relancer avec cette configuration.

---

## 3. Compatibilité — EQ-03

**Exigence :** parcours E2E sur **Chromium et Firefox** ; contrat de l'API vérifié.

**Méthode :** Playwright exécute chaque test E2E dans les deux navigateurs. L'API est vérifiée par une collection Postman (Newman) et par `test_api_livres.py`.

**Résultats :**
- ✅ Connexion E2E : 2/2 sur Chromium et 2/2 sur Firefox (`e2e.png`).
- ✅ Newman : 8 requêtes, 17/17 assertions (`newman.html`).
- ✅ `test_api_livres.py` : 15/15.
- ⏳ 4 parcours de `tests/e2e/test_parcours.py` (ajout d'un livre, accès refusé, réservation, recherche) : résultat à enregistrer sur les deux navigateurs.

---

## 4. Facilité d'utilisation — EQ-04

**Exigence :** réserver en **≤ 4 clics** depuis l'accueil ; messages d'erreur explicites ; **accessibilité Lighthouse ≥ 90**.

**Méthode et conception :**
- Parcours de réservation : « Voir les livres » → « Réserver », soit **2 clics**. Le test `test_reserver_un_livre_en_4_clics_maximum` les compte.
- Messages testés : ISBN mal formé ou déjà utilisé, réservation refusée, mot de passe incorrect, accès refusé.
- Accessibilité : langue déclarée, libellés sur les champs, en-têtes de tableaux, lien « Aller au contenu », messages annoncés (`aria-live`).

**Résultats :** ✅ messages d'erreur testés · ⏳ test des 4 clics et score Lighthouse à enregistrer.

**Écart connu :** sur la page de connexion, le message d'erreur apparaît deux fois (le nôtre et celui de Django).

---

## 5. Fiabilité — EQ-05

**Exigence :** rien de partiel en cas d'erreur ; données conservées après un redémarrage ; aucune erreur ne fait planter le serveur.

**Méthode :** opérations de prêt dans `transaction.atomic()` ; panne simulée par les tests ; base SQLite dans un **volume Docker** indépendant du conteneur.

**Résultats :**
- ✅ `tests/fiabilite/` 8/8 : si le journal d'audit tombe en panne, aucun prêt n'est créé et aucune pénalité n'est appliquée.
- ✅ Après `docker compose down` puis `up`, le conteneur redevient **healthy** (`docker-compose-healthy.png`).
- ⏳ Persistance : montrer un même livre avant et après le redémarrage.

---

## 6. Sécurité — EQ-06

**Exigence :** bcrypt ; **403** testé ; **0 alerte High** pour Bandit, pip-audit et OWASP ZAP.

**Méthode :** bcrypt, protection CSRF, contrôle d'accès centralisé (`comptes/permissions.py`) et fermé par défaut, journal d'audit, secrets lus dans l'environnement. Analyses : Bandit (SAST), pip-audit (SCA), ZAP (DAST), `check --deploy`.

| Contrôle | Résultat | Objectif |
|---|---|---|
| bcrypt, 403 par rôle | testés | ✅ |
| Bandit | 0 High, 0 Medium, 1 Low | ✅ |
| pip-audit | 0 vulnérabilité avec Django 6.1.4 | ✅ (preuve ⏳) |
| OWASP ZAP | 0 High, mais scan peu représentatif | ⏳ |
| `check --deploy` | 0 problème | ✅ |

**Incident traité :** le 27/11/2026, pip-audit ne signalait rien. Relancé le 15/12/2026, il a trouvé **7 vulnérabilités publiées depuis dans Django 6.1.3**. Nous sommes passés à **6.1.4** : 0 vulnérabilité. Une analyse de dépendances doit donc être relancée régulièrement.

**Écarts :**
- **Bandit Low (B311)** : `random` dans `generer_catalogue.py`. Il sert seulement à fabriquer des livres de test, jamais un mot de passe ou un jeton : sans risque.
- **ZAP** : le premier scan a reçu 100 % de réponses 4xx, donc il a peu exploré l'application. L'adresse `host.docker.internal` est maintenant autorisée ; ⏳ scan à relancer.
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

**Résultats :** ✅ image construite, conteneur **healthy** · ⏳ installation par une autre personne en suivant seulement `README.md`.

---

## Bilan

**Points forts :** couverture de 99 % avec des techniques variées ; règles métier isolées et testées ; trois approches de sécurité ; performance très en dessous du seuil.

**Reste à enregistrer :**
1. Les 6 tests E2E sur Chromium et Firefox (EQ-03, EQ-04).
2. Les scores Lighthouse (EQ-04).
3. La persistance d'une donnée (EQ-05) et l'installation par un tiers (EQ-08).
4. Locust et ZAP relancés (EQ-02, EQ-06).

**Améliorations possibles :** connexion par email ; en-tête CSP ; écrans de gestion des utilisateurs ; API des prêts ; intégration continue.

# 04 – Matrice de traçabilité

Chaque exigence du cadrage (`docs/01-cadrage-exigences.md`) est reliée aux tests qui la vérifient, à l'outil utilisé, au **résultat réellement obtenu** et à sa preuve (dossier `docs/preuves/`).

> **Règle :** aucun résultat n'est inventé. « ⏳ » signifie que le test ou la mesure est prêt, mais que son exécution ou sa preuve reste à enregistrer.

**Exécutions de référence**
- 27/11/2026, Windows, Python 3.12.9, Django 6.1.3 : `pytest --browser chromium --browser firefox` → **269 passed, 0 failed** (265 tests + 2 tests E2E × 2 navigateurs).
- 15/12/2026, Windows : `pytest -m "not e2e"` → **265 passed, 0 failed**.
- ⏳ À relancer en entier avec Django 6.1.4 et les 4 nouveaux parcours E2E (attendu : 265 + 6 × 2 = 277 exécutions).

Légende : ✅ atteint · ⚠️ atteint avec écart expliqué dans le rapport · ⏳ à exécuter ou preuve à enregistrer

---

## 1. Exigences fonctionnelles (EF)

| Exigence | Test(s) | Outil | Résultat | Preuve |
|---|---|---|---|---|
| **EF-01** Connexion / déconnexion | `test_comptes_connexion.py` (4) · `tests/e2e/test_connexion.py` (2) | pytest, Playwright | ⚠️ 4/4 · E2E 2/2 sur Chromium et Firefox. Connexion par **nom d'utilisateur**, et non par email | `etape4-connexion-vert.png`, `e2e.png` |
| **EF-02** Droits selon le rôle | `test_comptes_droits.py` (4) · `test_navigation.py` (6) · `test_prets_pages.py::test_droits_des_pages_de_prets` (23) · `test_tableau_de_bord.py::test_droits_de_la_page` (4) · `test_audit_journal.py::test_droits_de_la_page_audit` (4) · `test_catalogue_*::test_creation_selon_le_role` (6) · E2E `test_adherent_ne_voit_pas_utilisateurs_et_recoit_acces_refuse` | pytest, Playwright | ✅ non connecté 302, mauvais rôle 403, bon rôle 200 · E2E ⏳ | `etape4-droits-vert.png` |
| **EF-03** CRUD des livres | `test_catalogue_livres.py` (16) · `test_catalogue_modeles.py` (4) · E2E `test_bibliothecaire_ajoute_un_livre_avec_deux_auteurs` | pytest, Playwright | ✅ 20/20 · E2E ⏳ | `etape5-livres-vert.png`, `etape5-modeles-vert.png` |
| **EF-04** CRUD des auteurs | `test_catalogue_auteurs.py` (12) | pytest | ✅ 12/12 | `etape5-auteurs-vert.png` |
| **EF-05** CRUD des utilisateurs (admin) | `test_comptes_admin.py` (2) · `test_comptes_modele.py` (3) · `test_audit_admin.py::test_penalite_impayee_modifiable_dans_l_admin` | pytest | ⚠️ 6/6. Liste dans l'application ; création, modification et suppression via `/admin` | `etape4-admin-vert.png` |
| **EF-06** Prêts via le workflow | `test_prets_pages.py` (42) · `test_prets_modele.py` (7) | pytest | ✅ 49/49 | `vert-prets modele.png` |
| **EF-07** Transitions autorisées et interdites | `test_prets_workflow.py` (43) · `test_marquer_retards.py` (4) | pytest | ✅ 47/47 | `vert-worflow test passed.png`, `vert- retard de remise.png` |
| **EF-08** Recherche et pagination (≥ 10 000 livres) | `test_catalogue_recherche.py` (10) · `test_catalogue_generation.py` (4) · `test_api_livres.py::test_recherche_api*` (7) · E2E `test_recherche_d_un_livre` | pytest, Playwright | ✅ 21/21 · E2E ⏳ | `vert-catalogue recherche.png`, `géneration 10000livres.png` |
| **EF-09** Tableau de bord | `test_tableau_de_bord.py` (13) | pytest | ✅ 13/13 | `vert-tableau de bord.png` |
| **EF-10** Journal d'audit | `test_audit_journal.py` (21) · `test_audit_admin.py` (5) | pytest | ✅ 26/26 | `vert-audit journal.png`, `vert -journalisation des retards.png` |

---

## 2. Règles métier (RM)

| Règle | Test(s) | Technique | Résultat | Preuve |
|---|---|---|---|---|
| **RM-01** Max 3 prêts actifs | `test_quota_disponibilite.py::test_quota_atteint` (0, 2, **3**, 4) · `test_prets_workflow.py` (2 prêts acceptés, 3 refusés, prêts rendus et annulés ignorés) | Valeurs limites | ✅ 9/9 | `vert-regles.png` |
| **RM-02** Retour = emprunt + 14 jours | `test_regles_prets.py::test_date_retour_prevue` (cas simple, février, année bissextile, changement d'année) · `test_prets_workflow.py::test_remettre_passe_en_cours_et_fixe_les_dates` | Partitions d'équivalence | ✅ 5/5 | `vert-prets penalites.png` |
| **RM-03** 0,50 €/jour, plafond 10 € | `test_regles_prets.py::test_calculer_penalite` (0, 1, 19, **20**, **21**, 100 jours) · `test_penalite_est_un_decimal` · `test_jours_de_retard` (4) · `test_prets_workflow.py::test_rendre_calcule_la_penalite` (12) · `test_donnees_demo.py::test_chloe_a_la_penalite_plafonnee` | Valeurs limites | ✅ 24/24 | `etapes-test6-penalite-rouge.png`, `vert-prets penalites.png` |
| **RM-04** Compte actif ET aucun retard ET pénalité = 0 | `test_droit_reserver.py::test_peut_reserver_mcdc` (4 cas MC/DC + pénalité 0,01 €) · `test_prets_workflow.py` (compte inactif, prêt en retard, pénalité impayée) | **MC/DC** | ✅ 10/10 | `vert-droit-reserves.png` |
| **RM-05** ISBN unique, 13 chiffres | `test_isbn.py` (7) · `test_catalogue_modeles.py::test_isbn_unique_rm05` · `test_catalogue_livres.py` (mal formé, déjà utilisé) | Valeurs limites | ✅ 10/10 | `etape5-isbn-vert.png` |
| **RM-06** Réserver si `nb_disponibles > 0` | `test_quota_disponibilite.py::test_nb_disponibles` (3) · `test_prets_workflow.py` (aucun exemplaire, exemplaire rendu) | Valeurs limites | ✅ 5/5 | `vert-disponibilité.png` |
| **RM-07** Email unique | `test_comptes_modele.py::test_email_unique_rm07` | Partition (doublon) | ✅ 1/1 | `etape4-utilisateur-vert.png` |

---

## 3. Exigences de qualité ISO/IEC 25010 (EQ)

| Exigence | Objectif chiffré | Outil | Résultat mesuré | Preuve |
|---|---|---|---|---|
| **EQ-01** Aptitude fonctionnelle | 100 % des EF et RM couvertes | pytest, Playwright | ✅ 17/17 couvertes, 269 passed, 0 failed (deux écarts : EF-01, EF-05) | `tous-les-tests.txt` ⏳ |
| **EQ-02** Performance | p95 < 500 ms, 20 utilisateurs, 2 min, 0 % d'erreurs | Locust | ✅ p95 global **47 ms**, 1 196 requêtes, 0 échec (27/11) · ⏳ à relancer avec Gunicorn `gthread` | `locust.html`, `locust.png` |
| **EQ-03** Compatibilité | E2E sur Chromium et Firefox ; contrat de l'API | Playwright, Newman, pytest | ✅ connexion 2/2 sur les deux navigateurs · ⏳ 4 parcours (`test_parcours.py`) · ✅ Newman 17/17 assertions · ✅ `test_api_livres.py` 15/15 | `e2e.png`, `newman.html`, `etape8b-api-vert.png` |
| **EQ-04** Facilité d'utilisation | ≤ 4 clics ; messages explicites ; Lighthouse ≥ 90 | Playwright, Lighthouse | ⏳ `test_reserver_un_livre_en_4_clics_maximum` (parcours de 2 clics) · ✅ messages d'erreur testés · ⏳ score Lighthouse | `lighthouse-*.png` ⏳ |
| **EQ-05** Fiabilité | Rollback ; données conservées ; pas de plantage | pytest, Docker | ✅ `tests/fiabilite/` 8/8 · ✅ redémarrage du conteneur · ⏳ donnée visible avant et après | `test de fiabilité rouge et vert.png`, `docker-compose-healthy.png`, `persistance-*.png` ⏳ |
| **EQ-06** Sécurité | bcrypt ; 403 ; 0 alerte High | pytest, Bandit, pip-audit, ZAP | ✅ bcrypt et 403 testés · ✅ Bandit 0 High, 0 Medium, 1 Low · ✅ pip-audit 0 vulnérabilité **après passage à Django 6.1.4** (preuve ⏳) · ⏳ ZAP à relancer (premier scan : 100 % de réponses 4xx) · ✅ `check --deploy` 0 problème | `bandit.html`, `pip-audit.json`, `zap.html`, `check-deploy.txt` |
| **EQ-07** Maintenabilité | Couverture ≥ 80 % ; complexité ≤ 10 ; 0 erreur de lint | pytest-cov, radon, Ruff | ✅ couverture **99 %** · ✅ complexité moyenne **A (1,74)** · ✅ Ruff 0 erreur | `couverture.txt` ⏳, `radon.txt` ⏳, `ruff-apres.txt` ⏳ |
| **EQ-08** Portabilité | `docker compose up` ; guide suivi par une autre personne | Docker Compose | ✅ conteneur **healthy** · ⏳ installation par une autre personne avec `README.md` | `docker-compose-healthy.png`, `installation-tiers.png` ⏳ |

---

## 4. Synthèse

| Catégorie | Exigences | Couvertes par ≥ 1 test qui passe |
|---|---|---|
| Fonctionnelles (EF) | 10 | 10, dont 2 avec écart (EF-01, EF-05) |
| Règles métier (RM) | 7 | 7 |
| Qualité (EQ) | 8 | 8 mesurées au moins en partie, certaines preuves ⏳ |

**Répartition des 271 tests** (hors doublement par navigateur) : 34 unitaires · 223 intégration · 8 fiabilité · 6 E2E. S'y ajoutent une collection Postman (8 requêtes) et un scénario Locust.

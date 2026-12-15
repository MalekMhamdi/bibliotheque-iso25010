"""E2E EQ-03 / EQ-04 : quatre parcours complets dans un vrai navigateur.

Lancer : pytest tests/e2e --browser chromium --browser firefox
"""

import pytest

from catalogue.models import Auteur, Livre
from prets.models import Pret

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]

MOT_DE_PASSE = "MotDePasse!2026"  # celui de la fixture creer_utilisateur


def _se_connecter(live_server, page, nom):
    page.goto(f"{live_server.url}/comptes/connexion/")
    page.fill("input[name=username]", nom)
    page.fill("input[name=password]", MOT_DE_PASSE)
    page.locator("main").get_by_role("button", name="Se connecter").click()
    page.wait_for_url(f"{live_server.url}/")


def _creer_livre(titre, isbn, nom_auteur):
    livre = Livre.objects.create(titre=titre, isbn=isbn, nb_exemplaires=2)
    livre.auteurs.add(Auteur.objects.create(nom=nom_auteur))
    return livre


def test_bibliothecaire_ajoute_un_livre_avec_deux_auteurs(live_server, page, creer_utilisateur):
    """EF-03 : le livre créé apparaît dans la liste avec ses deux auteurs."""
    creer_utilisateur("BIBLIOTHECAIRE")
    goscinny = Auteur.objects.create(nom="Goscinny")
    uderzo = Auteur.objects.create(nom="Uderzo")
    _se_connecter(live_server, page, "bibliothecaire")

    page.get_by_role("link", name="Voir les livres").click()
    page.get_by_role("link", name="Ajouter un livre").click()
    page.fill("input[name=titre]", "Astérix le Gaulois")
    page.fill("input[name=isbn]", "9782012101333")
    page.fill("input[name=nb_exemplaires]", "2")
    page.select_option("select[name=auteurs]", [str(goscinny.pk), str(uderzo.pk)])
    page.get_by_role("button", name="Enregistrer").click()

    ligne = page.get_by_role("row").filter(has_text="Astérix le Gaulois")
    ligne.wait_for()
    assert "Goscinny" in ligne.inner_text()
    assert "Uderzo" in ligne.inner_text()
    assert Livre.objects.get(isbn="9782012101333").auteurs.count() == 2


def test_adherent_ne_voit_pas_utilisateurs_et_recoit_acces_refuse(
    live_server, page, creer_utilisateur
):
    """EF-02 : pas de lien dans le menu ET refus si l'adresse est tapée à la main."""
    creer_utilisateur("ADHERENT")
    _se_connecter(live_server, page, "adherent")

    assert page.get_by_role("link", name="Mes prêts", exact=True).count() == 1
    assert page.get_by_role("link", name="Utilisateurs").count() == 0

    reponse = page.goto(f"{live_server.url}/comptes/utilisateurs/")
    assert reponse.status == 403
    assert page.get_by_role("heading", name="Accès refusé").is_visible()


def test_reserver_un_livre_en_4_clics_maximum(live_server, page, creer_utilisateur):
    """EQ-04 : depuis l'accueil, un adhérent réserve un livre en 4 clics ou moins."""
    adherent = creer_utilisateur("ADHERENT")
    livre = _creer_livre("Le Petit Prince", "9782070612758", "Saint-Exupéry")
    _se_connecter(live_server, page, "adherent")

    clics = 0
    page.get_by_role("link", name="Voir les livres").click()
    clics += 1
    ligne = page.get_by_role("row").filter(has_text="Le Petit Prince")
    ligne.get_by_role("button", name="Réserver").click()
    clics += 1

    page.get_by_text("« Le Petit Prince » est réservé.").wait_for()
    assert Pret.objects.filter(utilisateur=adherent, livre=livre).count() == 1
    assert clics <= 4


def test_recherche_d_un_livre(live_server, page, creer_utilisateur):
    """EF-08 : la recherche affiche le livre voulu et cache les autres."""
    creer_utilisateur("ADHERENT")
    _creer_livre("Le Petit Prince", "9782070612758", "Saint-Exupéry")
    _creer_livre("Les Misérables", "9782253096344", "Hugo")
    _se_connecter(live_server, page, "adherent")

    page.get_by_role("link", name="Voir les livres").click()
    page.get_by_label("Rechercher").fill("Prince")
    page.get_by_role("button", name="Rechercher").click()
    page.wait_for_url("**/catalogue/livres/?q=Prince")

    assert page.get_by_role("cell", name="Le Petit Prince").is_visible()
    assert page.get_by_role("cell", name="Les Misérables").count() == 0

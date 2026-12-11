import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

Utilisateur = get_user_model()

pytestmark = pytest.mark.django_db

URL = "/api/comptes/inscription/"


def donnees_etudiant(**changements):
    donnees = {
        "email": "bourluc@exemple.fr",
        "password": "Riz-Complet-2027",
        "first_name": "Lucie",
        "last_name": "Bourluc",
        "role": "etudiant",
        "training_type": "bts",
    }
    donnees.update(changements)
    return donnees


def donnees_enseignant(**changements):
    donnees = donnees_etudiant(email="enseignant@exemple.fr", role="enseignant")
    del donnees["training_type"]
    donnees.update(changements)
    return donnees


def inscrire(donnees, client=None):
    return (client or APIClient()).post(URL, donnees, format="json")


def test_t01_compte_enseignant_actif_immédiatement():
    reponse = inscrire(donnees_enseignant())

    assert reponse.status_code == 201
    enseignant = Utilisateur.objects.get(email="enseignant@exemple.fr")
    assert enseignant.is_active
    assert enseignant.role == Utilisateur.Role.ENSEIGNANT
    assert enseignant.training_type is None


def test_compte_etudiant_avec_avatar_par_defaut_et_0pt():
    reponse = inscrire(donnees_etudiant())

    assert reponse.status_code == 201
    etudiant = Utilisateur.objects.get(email="bourluc@exemple.fr")
    assert etudiant.avatar == "defaut"
    assert etudiant.experience_points == 0
    assert etudiant.training_type.code == "bts"


def test_utilisateur_est_connecte_apres_inscription():
    client = APIClient()
    inscrire(donnees_etudiant(), client)

    reponse = client.get("/api/comptes/me/")

    assert reponse.status_code == 200
    assert reponse.json()["email"] == "bourluc@exemple.fr"


def test_le_mdp_jamais_renvoye():
    reponse = inscrire(donnees_etudiant())

    assert "password" not in reponse.json()


def test_types_formation_accessibles_sans_connexion():
    reponse = APIClient().get("/api/comptes/types-formation/")

    assert reponse.status_code == 200
    assert "bts" in [formation["code"] for formation in reponse.json()]


def test_etudiant_sans_formation_refuse():
    donnees = donnees_etudiant()
    del donnees["training_type"]

    reponse = inscrire(donnees)

    assert reponse.status_code == 400
    assert "training_type" in reponse.json()


def test_enseignant_avec_formation_refuse():
    reponse = inscrire(donnees_enseignant(training_type="bts"))

    assert reponse.status_code == 400
    assert "training_type" in reponse.json()


def test_inscription_comme_admin_refusee():
    reponse = inscrire(donnees_enseignant(role="admin"))

    assert reponse.status_code == 400
    assert "role" in reponse.json()
    assert not Utilisateur.objects.filter(role="admin").exists()


def test_email_deja_utilise_casse_differente():
    inscrire(donnees_etudiant())

    reponse = inscrire(donnees_etudiant(email="BOURluc@eXemple.fR"))

    assert reponse.status_code == 400
    assert "email" in reponse.json()


def test_mdp_moins_de_12_caracteres_refuse():
    reponse = inscrire(donnees_etudiant(password="court-2027"))

    assert reponse.status_code == 400
    assert "password" in reponse.json()


def test_inscription_sans_token_csrf_refusee():
    client = APIClient(enforce_csrf_checks=True)

    reponse = inscrire(donnees_etudiant(), client)

    assert reponse.status_code == 403
    assert not Utilisateur.objects.exists()


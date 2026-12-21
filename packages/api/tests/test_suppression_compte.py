import pytest
from axes.models import AccessAttempt
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from comptes.models import TypeFormation
from comptes.services import supprimer_compte

Utilisateur = get_user_model()

pytestmark = pytest.mark.django_db

URL_ME = "/api/comptes/me/"
MOT_DE_PASSE = "Riz-Complet-2027"


@pytest.fixture
def etudiant():
    return Utilisateur.objects.create_user(
        email="etudiant@example.com",
        password=MOT_DE_PASSE,
        first_name="Lucie",
        last_name="Bourluc",
        role=Utilisateur.Role.ETUDIANT,
        training_type=TypeFormation.objects.get(code="bts"),
    )


@pytest.fixture
def client_connecte(etudiant):
    client = APIClient()
    client.force_login(etudiant)
    return client


def supprimer(client, password=MOT_DE_PASSE):
    return client.delete(URL_ME, {"password": password}, format="json")


def test_bon_mdp_supprime_puis_401(client_connecte, etudiant):
    reponse = supprimer(client_connecte)

    assert reponse.status_code == 204
    assert not Utilisateur.objects.filter(pk=etudiant.pk).exists()
    assert client_connecte.get(URL_ME).status_code == 401


def test_donnees_perso_effacées(client_connecte):
    supprimer(client_connecte)

    assert not Utilisateur.objects.filter(email="etudiant@example.com").exists()
    reponse = APIClient().post(
        "/api/comptes/inscription/",
        {
            "email": "etudiant@example.com",
            "password": MOT_DE_PASSE,
            "first_name": "Lucie",
            "last_name": "Bourluc",
            "role": "enseignant",
        },
        format="json",
    )
    assert reponse.status_code == 201


def test_les_autres_sessions_du_compte_sont_fermees(client_connecte, etudiant):
    autre_appareil = APIClient()
    autre_appareil.force_login(etudiant)

    supprimer(client_connecte)

    assert autre_appareil.get(URL_ME).status_code == 401


def test_les_tentatives_de_connexion_sont_effacees(client_connecte):
    for _ in range(2):
        APIClient().post(
            "/api/comptes/connexion/",
            {"email": "etudiant@example.com", "password": "Mauvais-mot-de-p@sse"},
            format="json",
        )
    assert AccessAttempt.objects.filter(username="etudiant@example.com").exists()

    supprimer(client_connecte)

    assert not AccessAttempt.objects.filter(username="etudiant@example.com").exists()


def test_les_autres_comptes_ne_sont_pas_touches(client_connecte):
    autre = Utilisateur.objects.create_user(
        email="autre@example.com", password=MOT_DE_PASSE, role=Utilisateur.Role.ENSEIGNANT
    )

    supprimer(client_connecte)

    assert Utilisateur.objects.filter(pk=autre.pk).exists()


def test_service_supprimer_compte(etudiant):
    supprimer_compte(etudiant)

    assert not Utilisateur.objects.filter(email="etudiant@example.com").exists()


def test_mauvais_mdp_ne_supprime_pas(client_connecte, etudiant):
    reponse = supprimer(client_connecte, password="Mauvais-mot-de-p@sse")

    assert reponse.status_code == 400
    assert "password" in reponse.json()
    assert Utilisateur.objects.filter(pk=etudiant.pk).exists()
    assert client_connecte.get(URL_ME).status_code == 200


def test_sans_mdp_ne_supprime_pas(client_connecte, etudiant):
    reponse = client_connecte.delete(URL_ME)

    assert reponse.status_code == 400
    assert Utilisateur.objects.filter(pk=etudiant.pk).exists()


def test_visiteur_non_connecte_recoit_401():
    reponse = supprimer(APIClient())

    assert reponse.status_code == 401


def test_suppression_sans_jeton_csrf_refusee(etudiant):
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(etudiant)

    reponse = supprimer(client)

    assert reponse.status_code == 403
    assert Utilisateur.objects.filter(pk=etudiant.pk).exists()

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

Utilisateur = get_user_model()

pytestmark = pytest.mark.django_db


def test_visiteur_non_connecte_recoit_401():
    reponse = APIClient().get("/api/comptes/me/")
    assert reponse.status_code == 401
    assert reponse.headers["WWW-Authenticate"] == "Session"


def test_utilisateur_connecte_recoit_ses_info():
    enseignant = Utilisateur.objects.create_user(
        email="prof@exemple.fr",
        password="x",
        role=Utilisateur.Role.ENSEIGNANT,
        first_name="Claire",
    )
    client = APIClient()
    client.force_login(enseignant)

    reponse = client.get("/api/comptes/me/")

    assert reponse.status_code == 200
    assert reponse.json()["email"] == "prof@exemple.fr"
    assert reponse.json()["role"] == "enseignant"


def test_route_csrf_pose_le_cookie_sans_connexion():
    reponse = APIClient().get("/api/comptes/csrf/")

    assert reponse.status_code == 204
    assert "csrftoken" in reponse.cookies


def test_cookie_csrf_lisible_par_front():
    # Le front lit le cookie en JavaScript pour remplir l'en-tête X-CSRFToken :
    # il ne doit pas être HtttpOnly (contrairement au cookie de session)
    reponse = APIClient().get("/api/comptes/csrf/")

    assert not reponse.cookies["csrftoken"]["httponly"]


import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

Utilisateur = get_user_model()

pytestmark = pytest.mark.django_db

URL_CONNEXION = "/api/comptes/connexion/"
URL_DECONNEXION = "/api/comptes/deconnexion/"
URL_ME = "/api/comptes/me/"
MOT_DE_PASSE = "Riz-Complet-2027"
MESSAGE_NEUTRE = "E-mail ou mot de passe incorrect"


@pytest.fixture
def enseignant():
    return Utilisateur.objects.create_user(
        email="enseignant@example.fr",
        password=MOT_DE_PASSE,
        first_name="Sarah",
        last_name="Croche",
        role=Utilisateur.Role.ENSEIGNANT,
    )


def connecter(client, email="enseignant@example.fr", password=MOT_DE_PASSE, **en_tetes):
    return client.post(
        URL_CONNEXION,
        {"email": email, "password": password},
        format="json",
        **en_tetes
    )


def test_connexion_avec_mail_en_majuscules(enseignant):
    client = APIClient()

    reponse = connecter(client, email="ENSEIGNANT@EXAMPLE.FR")

    assert reponse.status_code == 200
    assert reponse.json()["email"] == "enseignant@example.fr"
    assert "password" not in reponse.json()
    assert client.get(URL_ME).status_code == 200


def test_decconnexion_puis_renvoie_401(enseignant):
    client = APIClient()
    connecter(client)

    reponse = client.post(URL_DECONNEXION)

    assert reponse.status_code == 204
    assert client.get(URL_ME).status_code == 401


def test_parcours_du_front_avec_jeton_csrf(enseignant):
    client = APIClient(enforce_csrf_checks=True)
    client.get("/api/comptes/csrf/")
    jeton = client.cookies["csrftoken"].value

    reponse = connecter(client, HTTP_X_CSRFTOKEN=jeton)
    assert reponse.status_code == 200
    nouveau_jeton = client.cookies["csrftoken"].value
    assert nouveau_jeton != jeton
    reponse = client.post(URL_DECONNEXION, HTTP_X_CSRFTOKEN=nouveau_jeton)
    assert reponse.status_code == 204


def test_mauvais_mot_de_passe_message_neutre(enseignant):
    reponse = connecter(APIClient(), password="mauvais-mot-de-passe")

    assert reponse.status_code == 400
    assert reponse.json() == {"detail": MESSAGE_NEUTRE}


def test_email_inconnu_meme_message_neutre():
    reponse = connecter(APIClient(), email="inconnu@exemple.fr")

    assert reponse.status_code == 400
    assert reponse.json() == {"detail": MESSAGE_NEUTRE}


def test_compte_suspendu_refuse_avec_le_meme_message(enseignant):
    enseignant.is_active = False
    enseignant.save()

    reponse = connecter(APIClient())

    assert reponse.status_code == 400
    assert reponse.json() == {"detail": MESSAGE_NEUTRE}


def test_connexion_sans_token_csrf_echoue(enseignant):
    reponse = connecter(APIClient(enforce_csrf_checks=True))

    assert reponse.status_code == 403


def test_deconnexion_sans_token_csrf_echoue(enseignant):
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(enseignant)

    reponse = client.post(URL_DECONNEXION)

    assert reponse.status_code == 403
    assert client.get(URL_ME).status_code == 200


def test_compte_bloque_apres_5_echecs(enseignant):
    client = APIClient()
    for _ in range(5):
        connecter(client, password="mauvais-mot-de-passe")

    reponse = connecter(client)

    assert reponse.status_code == 429
    assert client.get(URL_ME).status_code == 401


def test_blocage_peu_importe_casse_email(enseignant):
    client = APIClient()
    for _ in range(5):
        connecter(client, email="enseignant@example.fr", password="mauvais-mot-de-passe")

    assert connecter(client).status_code == 429


def test_une_connexion_reussie_remet_compteur_a_zero(enseignant):
    client = APIClient()
    for _ in range(4):
        connecter(client, password="mauvais-mot-de-passe")
    connecter(client)
    client.post(URL_DECONNEXION)

    for _ in range(4):
        reponse = connecter(client, password="mauvais-mot-de-passe")

    assert reponse.status_code == 400
    


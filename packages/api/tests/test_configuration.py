from django.conf import settings


def test_le_front_local_est_une_origine_de_confiance():
    # Le front appelle l'API à travers le proxy : son adresse doit être
    # déclarée, sinon Django refuse ses formulaires (erreur CSRF)
    assert "http://localhost:3000" in settings.CSRF_TRUSTED_ORIGINS


def test_aucune_origine_de_confiance_avec_un_joker():
    assert not any("*" in origine for origine in settings.CSRF_TRUSTED_ORIGINS)


def test_django_cors_headers_n_est_plus_intalle():
    # Il est inutile depuis le proxy Next.js
    assert "corsheaders" not in settings.INSTALLED_APPS

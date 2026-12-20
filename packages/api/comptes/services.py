from axes.models import AccessAttempt
from django.db import transaction


@transaction.atomic
def supprimer_compte(utilisateur):
    """
    Supprime un compte et les données personnelles associées
    """

    # TODO: supprimer les contenus associés et jamais partagés ni validés
    # TODO: supprimer les partages et licences de 

    # Tentatives de connexion échouées enregistrées par django-axes :
    # elles contiennent l'adresse e-mail et l'adresse IP
    AccessAttempt.objects.filter(username__iexact=utilisateur.email).delete()
    utilisateur.delete()

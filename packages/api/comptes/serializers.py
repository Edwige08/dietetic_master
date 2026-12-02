from rest_framework import serializers

from .models import Utilisateur


class UtilisateurSerializer(serializers.ModelSerializer):
    """Informations de l'utilisateur connecté"""

    class Meta:
        model = Utilisateur
        fields = ("id", "email", "first_name", "last_name", "role")
        read_only_fields = fields



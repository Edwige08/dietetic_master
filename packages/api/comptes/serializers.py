from typing import ClassVar

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import TypeFormation, Utilisateur, UtilisateurManager


class TypeFormationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeFormation
        fields = ("code", "label")


class UtilisateurSerializer(serializers.ModelSerializer):
    """Informations de l'utilisateur connecté"""

    training_type = serializers.SlugRelatedField(slug_field="code", read_only=True)

    class Meta:
        model = Utilisateur
        fields = ("id", "email", "first_name", "last_name", "role", "training_type", "avatar")
        read_only_fields = fields


class InscriptionSerializer(serializers.ModelSerializer):
    """Création d'un compte étudiant ou enseignant"""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    role = serializers.ChoiceField(choices=[Utilisateur.Role.ETUDIANT, Utilisateur.Role.ENSEIGNANT])
    training_type = serializers.SlugRelatedField(
        slug_field="code", 
        queryset=TypeFormation.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta: 
        model = Utilisateur
        fields = ("email", "password", "first_name", "last_name", "role", "training_type")
        extra_kwargs: ClassVar[dict] = {
            "first_name": {"required": True, "allow_blank": False},
            "last_name": {"required": True, "allow_blank": False},
        }

    def validate_email(self, valeur):
        email = UtilisateurManager.normalize_email(valeur)
        if Utilisateur.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Un compte existe déjà avec cet email")
        return email

    def validate(self, donnees):
        role = donnees["role"]
        formation = donnees.get("training_type")
        if role == Utilisateur.Role.ETUDIANT and formation is None:
            raise serializers.ValidationError(
                {"training_type": "Le type de formation est obligatoire pour un étudiant"}
            )
        if role == Utilisateur.Role.ENSEIGNANT and formation is not None:
            raise serializers.ValidationError(
                {"training_type": "Seul un étudiant peut avoir un type de formation"}
            )

        futur_utilisateur = Utilisateur(
            email=donnees["email"],
            first_name=donnees["first_name"],
            last_name=donnees["last_name"],
        )
        try: 
            validate_password(donnees["password"], user=futur_utilisateur)
        except DjangoValidationError as erreur:
            raise serializers.ValidationError({"password": list(erreur.messages)})
        return donnees

    def create(self, donnees):
        return Utilisateur.objects.create_user(**donnees)


class ConnexionSerializer(serializers.Serializer):
    """Identifiants saisis sur la page de connexion"""

    email = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_email(self, valeur):
        return UtilisateurManager.normalize_email(valeur)


class SuppressionCompteSerializer(serializers.Serializer):
    """
    Mot de passe requis pour supprimer le compte
    """

    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_password(self, valeur):
        if not self.context["utilisateur"].check_password(valeur):
            raise serializers.ValidationError("Mot de passe incorrect")
        return valeur

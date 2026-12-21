from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import TypeFormation
from .serializers import (
    ConnexionSerializer,
    InscriptionSerializer,
    SuppressionCompteSerializer,
    TypeFormationSerializer,
    UtilisateurSerializer,
)
from .services import supprimer_compte


class MeView(APIView):
    """Compte de l'utilisateur connecté (GET)"""

    def get(self, request):
        return Response(UtilisateurSerializer(request.user).data)

    def delete(self, request):
        """
        Supprime le compte connecté, après confirmation du mot de passe
        """
        serializer = SuppressionCompteSerializer(
            data=request.data, context={"utilisateur": request.user}
        )
        serializer.is_valid(raise_exception=True)
        supprimer_compte(request.user)
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CsrfView(APIView):
    """
    Pose le cookie csrftoken. Le front l'appelle avant son premier
    formulaire, puis renvoie la valeur du cookie dans l'en-tête X-CSRFToken
    """
    permission_classes = (AllowAny,)

    def get(self, request):
        return Response(status=status.HTTP_204_NO_CONTENT)


class TypesFormationView(generics.ListAPIView):
    """Liste des types de formation"""

    permission_classes = (AllowAny,)
    queryset = TypeFormation.objects.all()
    serializer_class = TypeFormationSerializer


@method_decorator(csrf_protect, name='dispatch')
class InscriptionView(APIView):
    """
    Crée un compte étudiant ou enseignant, puis connecte l'utilisateur.

    csrf_protect : Django REST Framework ne vérifie le jeton CSRF que pour un
    utilisateur déjà connecté. Sans ce décorateur, un autre site pourrait
    créer des comptes à travers le navigateur d'un visiteur.
    """

    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = InscriptionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        utilisateur = serializer.save()
        login(request, utilisateur, backend="django.contrib.auth.backends.ModelBackend")

        return Response(UtilisateurSerializer(utilisateur).data, status=status.HTTP_201_CREATED)


MESSAGE_CONNEXION_REFUSEE = "E-mail ou mot de passe incorrect"


@method_decorator(csrf_protect, name='dispatch')
class ConnexionView(APIView):
    """
    Ouvre une session. Même message neutre pour un e-mail inconnu, un mauvais mot de passe ou un compte suspendu : 
    on ne révèle pas quels comptes existent.
    Après 5 échecs, django-axes bloque le compte 15 minutes
    """

    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = ConnexionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        utilisateur = authenticate(
            request._request,
            username=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        if utilisateur is None:
            return Response(
                {"detail": MESSAGE_CONNEXION_REFUSEE},
                status=status.HTTP_400_BAD_REQUEST,
            )
        login(request, utilisateur)
        return Response(UtilisateurSerializer(utilisateur).data)


class DeconnexionView(APIView):
    """
    Ferme la session. Réservée à un utilisateur connecté, jeton CSRF requis.
    """

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


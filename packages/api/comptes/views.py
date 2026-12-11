from django.contrib.auth import login
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import TypeFormation
from .serializers import (
    InscriptionSerializer,
    TypeFormationSerializer,
    UtilisateurSerializer,
)


class MeView(APIView):
    """Compte de l'utilisateur connecté (GET)"""

    def get(self, request):
        return Response(UtilisateurSerializer(request.user).data)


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
        login(request, utilisateur)
        return Response(UtilisateurSerializer(utilisateur).data, status=status.HTTP_201_CREATED)


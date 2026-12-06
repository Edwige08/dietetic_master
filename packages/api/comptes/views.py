from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import UtilisateurSerializer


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

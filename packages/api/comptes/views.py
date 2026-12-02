from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import UtilisateurSerializer


class MeView(APIView):
    """Compte de l'utilisateur connecté (GET)"""

    def get(self, request):
        return Response(UtilisateurSerializer(request.user).data)

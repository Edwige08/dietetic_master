from rest_framework.authentication import SessionAuthentication


class Authentification(SessionAuthentication):
    """
    Authentification par session qui répond 401, et non 403, à un visiteur non connecté.
    
    Django REST Framework ne renvoie 401 que si la classe d'authentification 
    fournit un en-tête WWW-Authenticate. SessionAuthentication n'en fournit pas.
    """

    def authenticate_header(self, request):
        return "Session"

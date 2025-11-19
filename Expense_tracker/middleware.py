from django.conf import settings
from django.shortcuts import redirect

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Si l'utilisateur n'est pas connecté et qu'il essaie d'accéder à une page protégée
        if not request.user.is_authenticated and request.path not in settings.ALLOWED_URLS:
            return redirect(settings.LOGIN_URL)
        return self.get_response(request)

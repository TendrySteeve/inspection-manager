from django.http import JsonResponse
from django.views import View


class HealthCheckView(View):
    """
    Endpoint de santé pour Docker healthcheck et load balancers.
    Retourne 200 OK si l'application répond.
    """

    def get(self, request, *args, **kwargs):
        return JsonResponse({'status': 'ok'})

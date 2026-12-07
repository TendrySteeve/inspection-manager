from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView


class DashboardIndexView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/dashboard_index.html"

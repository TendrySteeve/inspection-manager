from django.urls import path

from apps.branches import views

app_name = 'branches'

urlpatterns = [
    path('', views.BranchListView.as_view(), name='branch_list'),
    path('new/', views.BranchCreateView.as_view(), name='branch_create'),
    path('<int:pk>/', views.BranchDetailView.as_view(), name='branch_detail'),
    path('<int:pk>/edit/', views.BranchUpdateView.as_view(), name='branch_update'),
    path('<int:pk>/delete/', views.BranchDeleteView.as_view(), name='branch_delete'),
]

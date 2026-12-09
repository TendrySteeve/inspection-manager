from django.urls import path

from apps.inspections import views

app_name = 'inspections'

urlpatterns = [
    path('', views.InspectionListView.as_view(), name='inspection_list'),
    path('new/', views.InspectionCreateView.as_view(), name='inspection_create'),
    path('<int:pk>/', views.InspectionDetailView.as_view(), name='inspection_detail'),
    path('<int:pk>/edit/', views.InspectionUpdateView.as_view(), name='inspection_update'),
    path('<int:pk>/delete/', views.InspectionDeleteView.as_view(), name='inspection_delete'),
    path('export/', views.InspectionExportExcelView.as_view(), name='inspection_export_excel'),
]

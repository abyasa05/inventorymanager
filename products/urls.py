# products/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Your template view
    path('', views.dashboard_view, name='dashboard'), 
    
    # Your async API endpoints
    path('api/products/add/', views.add_product_api, name='api_add_product'),
    path('api/products/edit/<uuid:product_id>/', views.edit_product_api, name='api_edit_product'),
    path('api/products/delete/<uuid:product_id>/', views.delete_product_api, name='api_delete_product'),
]
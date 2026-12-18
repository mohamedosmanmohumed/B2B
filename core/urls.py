from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('product/', views.product_detail, name='product_detail'),
    path('logistics/', views.logistics, name='logistics'),
    path('checkout/', views.checkout, name='checkout'),
    path('api/calculate-ussd/', views.api_calculate_ussd, name='api_calculate_ussd'),
    path('api/process-order/', views.api_process_order, name='api_process_order'),
]

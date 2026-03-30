from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add_to_cart/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('toggle_failure/', views.toggle_failure_view, name='toggle_failure'),
    path('logs/', views.logs_view, name='logs'),
    path('simulate_concurrency/', views.simulate_concurrency_view, name='simulate_concurrency'),
]

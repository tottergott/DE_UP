"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from shop.views import main_view, login, logout, product_detail, cart_view, cancel_order, add_to_cart, confirm_order

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", main_view, name="main"),
    path("login/", login, name="login"),
    path("logout/", logout, name="logout"),
    path("product/<int:pk>/", product_detail, name='product-detail'),
    path("cart/", cart_view, name="cart"),
    path('cart/cancel/', cancel_order, name="cancel"),
    path('cart/add/', add_to_cart, name="add"),
    path('cart/confirm/', confirm_order, name="confirm"),
]

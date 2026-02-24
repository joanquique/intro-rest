from django.urls import path
from .views import products_collection, product_detail

urlpatterns = [
    path("products/", products_collection, name="products_collection"),
    path("products/<int:pk>/", product_detail, name="product_detail"),
]
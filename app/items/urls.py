from django.urls import path

from . import views

urlpatterns = [
    path("", views.item_lookup_stub, name="item_lookup"),
    path("items/new/", views.item_create, name="item_create"),
    path("items/<int:pk>/", views.item_detail_stub, name="item_detail"),
]

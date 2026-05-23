from django.urls import path

from . import views

urlpatterns = [
    path("", views.item_lookup, name="item_lookup"),
    path("items/new/", views.item_create, name="item_create"),
    path("items/<int:pk>/", views.item_detail, name="item_detail"),
    path("signup/", views.signup, name="signup"),
    path("signup/pending/", views.signup_pending, name="signup_pending"),
]

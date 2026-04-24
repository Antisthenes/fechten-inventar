from django.urls import path

from . import views

urlpatterns = [
    path("", views.item_list, name="item_list"),
    path("items/<int:pk>/", views.item_detail, name="item_detail"),
    path("items/<int:pk>/loan/", views.loan_create, name="loan_create"),
    path("loans/", views.loan_list, name="loan_list"),
    path("loans/<int:pk>/return/", views.loan_return, name="loan_return"),
]

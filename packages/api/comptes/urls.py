from django.urls import path

from . import views

urlpatterns = [
    path("me/", views.MeView.as_view(), name="me"),
    path("csrf/", views.CsrfView.as_view(), name="csrf"),
    path("types-formation/", views.TypesFormationView.as_view(), name="types-formation"),
    path("inscription/", views.InscriptionView.as_view(), name="inscription"),
]

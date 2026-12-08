from django.urls import path

from level2 import views

urlpatterns = [
    path("", views.home, name="level2_home"),
    path("about/", views.about, name="level2_about"),
    path("projects/", views.projects, name="level2_projects"),
    path("contact/", views.contact, name="level2_contact"),
]

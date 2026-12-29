from django.urls import path
from agency.views import home

urlpatterns = [path("", home, name="home")]

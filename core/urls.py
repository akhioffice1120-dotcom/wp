from django.urls import path
from .views import send_view

urlpatterns = [
    path("", send_view),
]

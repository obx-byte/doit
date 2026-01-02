"""App config for Shopfloor Django app."""

from django.apps import AppConfig
from .views.camerainspection.tcp_socket import start_socket_once

class ShopfloorConfig(AppConfig):
    """AppConfig for Shopfloor app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "Shopfloor"




    def ready(self):
        start_socket_once()

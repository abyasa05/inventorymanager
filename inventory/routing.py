# inventory/routing.py
from django.urls import path
from . import consumers

websocket_urlpatterns = [
    # This stays the same, but the import above is now local
    path('ws/notifications/', consumers.InventoryConsumer.as_asgi()),
]
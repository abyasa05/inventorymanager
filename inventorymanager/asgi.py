"""
ASGI config for inventorymanager project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
import inventory.routing
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventorymanager.settings')

# Initialize the standard Django ASGI application first.
django_asgi_app = get_asgi_application()

# 3. Define the Router
application = ProtocolTypeRouter({
    # Standard HTTP requests are handed off to normal Django views
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(
            inventory.routing.websocket_urlpatterns # <-- Point to inventory!
        )
    ),
})

"""
ASGI config for erp project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.0/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.urls import path

from core.tasks import UserConsumer
from .middleware import WebSocketAuthentification

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'erp.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": WebSocketAuthentification(
        URLRouter([
            # Ajoutez vos routes WebSocket ici
            path('ws/user/', UserConsumer.as_asgi()), 
        ])
    ),
})
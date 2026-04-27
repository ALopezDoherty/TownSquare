# core/routing.py
from django.urls import path
from .consumers import ChatConsumer
#from .consumers import EchoConsumer

"""
For debugging purposes

websocket_urlpatterns = [
    path('ws/chat/<int:household_id>/', EchoConsumer.as_asgi()),
]
"""

websocket_urlpatterns = [
    path('ws/chat/<int:household_id>/', ChatConsumer.as_asgi()),
]

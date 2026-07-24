from django.urls import path
from .views import ChatRoomListView, MessageSyncView

app_name = 'chat'

urlpatterns = [
    path('rooms/', ChatRoomListView.as_view(), name='room-list'),
    path('rooms/<uuid:room_id>/messages/', MessageSyncView.as_view(), name='message-sync'),
]

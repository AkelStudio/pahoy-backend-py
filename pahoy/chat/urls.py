from django.urls import path
from .views import ChatRoomCreateView, ChatRoomListView, MessageSyncView

app_name = 'chat'

urlpatterns = [
    path('rooms/', ChatRoomListView.as_view(), name='room-list'),
    path(
        'rooms/create/',
        ChatRoomCreateView.as_view(),
        name='room-create',
    ),
    path(
        'rooms/<uuid:room_id>/messages/',
        MessageSyncView.as_view(),
        name='message-sync',
    ),
]

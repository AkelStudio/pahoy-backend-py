from django.urls import path
from .views import ProfileView, ProfileUpdateView

app_name = "profiles"

urlpatterns = [
    path("retrieve/", ProfileView.as_view(), name="profile-retrieve"),
    path("update/", ProfileUpdateView.as_view(), name="profile-update"),
    path("update/", ProfileUpdateView.as_view(), name="profile-update"),
]

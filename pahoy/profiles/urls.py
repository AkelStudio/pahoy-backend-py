from django.urls import path
from .views import ProfileRetrieveView, ProfileUpdateView

app_name = "profiles"

urlpatterns = [
    path("retrieve/", ProfileRetrieveView.as_view(), name="profile-retrieve"),
    path("update/", ProfileUpdateView.as_view(), name="profile-update"),
]

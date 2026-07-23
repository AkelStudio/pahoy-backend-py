from django.urls import path
from .views import TalentSearchView

app_name = "talents"

urlpatterns = [
    path("search/", TalentSearchView.as_view(), name="talent-search"),
]

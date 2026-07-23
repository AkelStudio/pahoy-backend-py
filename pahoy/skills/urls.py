from django.urls import path
from .views import SkillCreateView

app_name = "skills"

urlpatterns = [
    path("create/", SkillCreateView.as_view(), name="skill-create"),
]

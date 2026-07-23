from django.urls import path
from .views import SkillUpdateView, SkillCreateView

app_name = "skills"

urlpatterns = [
    path("update/<uuid:skill_id>/", SkillUpdateView.as_view(), name="skill-update"),
    path("create/", SkillCreateView.as_view(), name="skill-create"),
]

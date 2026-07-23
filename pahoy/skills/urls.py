from django.urls import path
from .views import SkillDeleteView, SkillUpdateView, SkillCreateView

app_name = "skills"

urlpatterns = [
    path("delete/<uuid:skill_id>/", SkillDeleteView.as_view(), name="skill-delete"),
    path("update/<uuid:skill_id>/", SkillUpdateView.as_view(), name="skill-update"),
    path("create/", SkillCreateView.as_view(), name="skill-create"),
]

from django.urls import path
from .views import SkillRetrieveView, SkillDeleteView, SkillUpdateView, SkillCreateView

app_name = "skills"

urlpatterns = [
    path("retrieve/<uuid:skill_id>/", SkillRetrieveView.as_view(), name="skill-retrieve"),
    path("delete/<uuid:skill_id>/", SkillDeleteView.as_view(), name="skill-delete"),
    path("update/<uuid:skill_id>/", SkillUpdateView.as_view(), name="skill-update"),
    path("create/", SkillCreateView.as_view(), name="skill-create"),
]

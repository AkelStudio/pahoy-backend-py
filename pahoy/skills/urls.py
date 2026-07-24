from django.urls import path
from .views import (
    SkillSearchView,
    SkillListView,
    SkillView,
    SkillDeleteView,
    SkillUpdateView,
    SkillCreateView,
    SkillUserListView,
)

app_name = "skills"

urlpatterns = [
    path("search/", SkillSearchView.as_view(), name="skill-search"),
    path("list/", SkillListView.as_view(), name="skill-list"),
    path("retrieve/<uuid:skill_id>/", SkillView.as_view(), name="skill-retrieve"),
    path("delete/<uuid:skill_id>/", SkillDeleteView.as_view(), name="skill-delete"),
    path("update/<uuid:skill_id>/", SkillUpdateView.as_view(), name="skill-update"),
    path("create/", SkillCreateView.as_view(), name="skill-create"),
    path("my-skills/", SkillUserListView.as_view(), name="skill-user-list"),
]


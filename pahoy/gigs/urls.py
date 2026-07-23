from django.urls import path
from .views import (
    GigListView,
    GigRetrieveView,
    GigCreateView,
    GigUpdateView,
    GigDeleteView,
    GigSearchView,
    GigUserListView,
)

app_name = "gigs"

urlpatterns = [
    path("list/", GigListView.as_view(), name="gig-list"),
    path("retrieve/<uuid:gig_id>/", GigRetrieveView.as_view(), name="gig-retrieve"),
    path("create/", GigCreateView.as_view(), name="gig-create"),
    path("update/<uuid:gig_id>/", GigUpdateView.as_view(), name="gig-update"),
    path("delete/<uuid:gig_id>/", GigDeleteView.as_view(), name="gig-delete"),
    path("search/", GigSearchView.as_view(), name="gig-search"),
    path("my-gigs/", GigUserListView.as_view(), name="gig-user-list"),
]

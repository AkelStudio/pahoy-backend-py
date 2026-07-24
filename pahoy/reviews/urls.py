from django.urls import path
from .views import (
    ReviewListView,
    ReviewRetrieveView,
    ReviewCreateView,
    ReviewUpdateView,
    ReviewUserListView,
)

app_name = "reviews"

urlpatterns = [
    path("list/", ReviewListView.as_view(), name="review-list"),
    path("retrieve/<uuid:review_id>/", ReviewRetrieveView.as_view(), name="review-retrieve"),
    #  path("create/", ReviewCreateView.as_view(), name="review-create"),
    path("update/<uuid:review_id>/", ReviewUpdateView.as_view(), name="review-update"),
    path("my-reviews/", ReviewUserListView.as_view(), name="review-user-list"),
]


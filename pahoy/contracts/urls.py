from django.urls import path
from .views import (
    ContractListView,
    ContractRetrieveView,
    ContractCreateView,
    ContractUpdateView,
    ContractDeleteView,
    ContractAcceptView,
)

app_name = "contracts"

urlpatterns = [
    path("list/", ContractListView.as_view(), name="contract-list"),
    path("retrieve/<uuid:contract_id>/", ContractRetrieveView.as_view(), name="contract-retrieve"),
    path("create/", ContractCreateView.as_view(), name="contract-create"),
    path("update/<uuid:contract_id>/", ContractUpdateView.as_view(), name="contract-update"),
    path("delete/<uuid:contract_id>/", ContractDeleteView.as_view(), name="contract-delete"),
    path("accept/<uuid:contract_id>/", ContractAcceptView.as_view(), name="contract-accept"),
]

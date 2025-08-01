from django.urls import path
from .views import OperationView, BalanceView, CreateWalletView

urlpatterns = [
    path('wallets/<uuid:wallet_uuid>/operation', OperationView.as_view(), name='operation'),
    path('wallets/<uuid:wallet_uuid>', BalanceView.as_view(), name='balance'),
    path('wallets/', CreateWalletView.as_view(), name='create_wallet'),
]

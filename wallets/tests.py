from django.test import TestCase, Client
from django.urls import reverse
from wallets.models import Wallet
import uuid
import time

class WalletTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.wallet_id = uuid.uuid4()
        self.wallet = Wallet.objects.create(id=self.wallet_id, balance=100.00)

    def test_deposit_operation(self):
        response = self.client.post(
            reverse('operation', kwargs={'wallet_uuid': self.wallet_id}),
            {'operation_type': 'DEPOSIT', 'amount': 50},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['balance'], '150.00')

    def test_withdraw_operation(self):
        response = self.client.post(
            reverse('operation', kwargs={'wallet_uuid': self.wallet_id}),
            {'operation_type': 'WITHDRAW', 'amount': 30},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['balance'], '70.00')

    def test_insufficient_funds(self):
        response = self.client.post(
            reverse('operation', kwargs={'wallet_uuid': self.wallet_id}),
            {'operation_type': 'WITHDRAW', 'amount': 200},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('Insufficient funds', response.json()['error'])

    def test_concurrent_operations(self):
        """Тест на конкурентную среду"""
        from threading import Thread

        def deposit():
            time.sleep(0.1)
            self.client.post(
                reverse('operation', kwargs={'wallet_uuid': self.wallet_id}),
                {'operation_type': 'DEPOSIT', 'amount': 10},
                content_type='application/json'
            )

        t1 = Thread(target=deposit)
        t2 = Thread(target=deposit)

        t1.start()
        t2.start()

        t1.join()
        t2.join()

        wallet = Wallet.objects.get(id=self.wallet_id)
        self.assertEqual(wallet.balance, 120.00)  # Два депозита по 10 → 20
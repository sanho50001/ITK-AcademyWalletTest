from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.utils.decorators import method_decorator
from django.views import View
from django.shortcuts import get_object_or_404
from wallets.models import Wallet
from wallets.serializers import WalletSerializer
import json
import uuid
from decimal import Decimal

@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["POST"]), name='dispatch')
class OperationView(View):
    def post(self, request, wallet_uuid):
        try:
            data = json.loads(request.body)
            operation_type = data.get('operation_type')
            amount_str = data.get('amount')

            if not operation_type or amount_str is None:
                return JsonResponse({'error': 'Missing operation_type or amount'}, status=400)

            if operation_type not in ('DEPOSIT', 'WITHDRAW'):
                return JsonResponse({'error': 'Invalid operation_type'}, status=400)

            try:
                amount = Decimal(amount_str)
            except (ValueError, TypeError):
                return JsonResponse({'error': 'Amount must be a valid number'}, status=400)

            if amount <= 0:
                return JsonResponse({'error': 'Amount must be positive'}, status=400)

            with transaction.atomic():
                wallet = get_object_or_404(Wallet, id=wallet_uuid)

                if operation_type == 'WITHDRAW' and wallet.balance < amount:
                    return JsonResponse({'error': 'Insufficient funds'}, status=400)

                if operation_type == 'DEPOSIT':
                    wallet.balance += amount
                else:
                    wallet.balance -= amount

                wallet.save(update_fields=['balance'])

                serializer = WalletSerializer(wallet)
                return JsonResponse(serializer.data, status=200)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["GET"]), name='dispatch')
class BalanceView(View):
    def get(self, request, wallet_uuid):
        try:
            wallet = get_object_or_404(Wallet, id=wallet_uuid)
            serializer = WalletSerializer(wallet)
            return JsonResponse(serializer.data, status=200)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["POST"]), name='dispatch')
class CreateWalletView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)

            wallet_id = uuid.uuid4()
            balance = float(data.get('balance', 0.0))

            with transaction.atomic():
                wallet = Wallet.objects.create(id=wallet_id, balance=balance)

            serializer = WalletSerializer(wallet)
            return JsonResponse(serializer.data, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

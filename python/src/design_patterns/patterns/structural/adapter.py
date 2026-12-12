from abc import ABC, abstractmethod


class PaymentProcessor(ABC):
    @abstractmethod
    def pay(self, amount_in_dollars: float) -> str:
        pass


class LegacyStripeService:
    def charge(self, amount_in_cents: int) -> str:
        return f"Charged {amount_in_cents} cents via LegacyStripeService"


class StripePaymentAdapter(PaymentProcessor):
    def __init__(self, stripe_service: LegacyStripeService) -> None:
        self._stripe_service = stripe_service

    def pay(self, amount_in_dollars: float) -> str:
        cents = int(round(amount_in_dollars * 100))
        return self._stripe_service.charge(cents)

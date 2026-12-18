from abc import ABC, abstractmethod


class ShippingStrategy(ABC):
    @abstractmethod
    def calculate(self, weight_kg: float) -> float:
        pass


class StandardShippingStrategy(ShippingStrategy):
    def calculate(self, weight_kg: float) -> float:
        return max(5.0, weight_kg * 1.5)


class ExpressShippingStrategy(ShippingStrategy):
    def calculate(self, weight_kg: float) -> float:
        return max(10.0, weight_kg * 3.0)


class OvernightShippingStrategy(ShippingStrategy):
    def calculate(self, weight_kg: float) -> float:
        return max(25.0, weight_kg * 7.5)


class ShippingCostCalculator:
    def __init__(self, strategy: ShippingStrategy) -> None:
        self._strategy = strategy

    def set_strategy(self, strategy: ShippingStrategy) -> None:
        self._strategy = strategy

    def calculate_cost(self, weight_kg: float) -> float:
        return self._strategy.calculate(weight_kg)

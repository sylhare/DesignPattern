from abc import ABC, abstractmethod
from typing import Optional


class TrafficLightState(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def next_state(self, context: "TrafficLight") -> str:
        pass


class RedState(TrafficLightState):
    @property
    def name(self) -> str:
        return "RED"

    def next_state(self, context: "TrafficLight") -> str:
        context.set_state(GreenState())
        return "Changed from RED to GREEN"


class GreenState(TrafficLightState):
    @property
    def name(self) -> str:
        return "GREEN"

    def next_state(self, context: "TrafficLight") -> str:
        context.set_state(YellowState())
        return "Changed from GREEN to YELLOW"


class YellowState(TrafficLightState):
    @property
    def name(self) -> str:
        return "YELLOW"

    def next_state(self, context: "TrafficLight") -> str:
        context.set_state(RedState())
        return "Changed from YELLOW to RED"


class TrafficLight:
    def __init__(self, initial_state: Optional[TrafficLightState] = None) -> None:
        self._state: TrafficLightState = initial_state or RedState()

    def set_state(self, state: TrafficLightState) -> None:
        self._state = state

    def get_state(self) -> TrafficLightState:
        return self._state

    def change(self) -> str:
        return self._state.next_state(self)

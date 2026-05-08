import time
from typing import Any


class SystemActions:
    _variables: dict = {}

    def __init__(self):
        self._variables = {}

    @staticmethod
    def wait(milliseconds: int) -> None:
        time.sleep(milliseconds / 1000.0)

    @staticmethod
    def log(message: str, level: str = "info") -> dict:
        return {"level": level, "message": message, "timestamp": time.time()}

    def set_variable(self, name: str, value: Any) -> None:
        self._variables[name] = value

    def get_variable(self, name: str) -> Any:
        return self._variables.get(name)

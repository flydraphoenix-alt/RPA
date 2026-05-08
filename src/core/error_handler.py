from enum import Enum
from typing import Optional

from src.models.step import Step


class ErrorAction(Enum):
    RETRY = "retry"
    SKIP = "skip"
    ABORT = "abort"
    CALL = "call"


class ErrorHandler:
    def handle_error(self, step: Step, error: Exception, attempt: int = 1) -> ErrorAction:
        if step.on_error:
            on_error_action = step.on_error.get("action", "").lower()
            if on_error_action == "skip":
                return ErrorAction.SKIP
            elif on_error_action == "flow.call":
                return ErrorAction.CALL
            elif on_error_action == "abort":
                return ErrorAction.ABORT

        if step.retry > 0 and attempt <= step.retry:
            return ErrorAction.RETRY

        if step.retry > 1:
            return ErrorAction.SKIP

        return ErrorAction.ABORT

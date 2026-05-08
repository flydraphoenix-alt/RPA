from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Step:
    id: str
    action: str
    params: dict = field(default_factory=dict)
    output: dict = field(default_factory=dict)
    on_error: Optional[dict] = None
    retry: int = 0
    retry_interval: int = 1000
    steps: list = field(default_factory=list)
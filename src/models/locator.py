from dataclasses import dataclass
from typing import Optional


@dataclass
class Locator:
    strategy: str
    value: str
    frame: Optional[str] = None
    window: Optional[str] = None
    index: int = 0
    z_index: Optional[int] = None
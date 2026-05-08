from dataclasses import dataclass, field

from src.models.step import Step
from src.models.variable import Variable


@dataclass
class FlowDefinition:
    name: str
    description: str = ""
    variables: dict = field(default_factory=dict)
    steps: list = field(default_factory=list)
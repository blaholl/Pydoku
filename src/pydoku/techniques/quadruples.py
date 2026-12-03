# import itertools as it
# from collections import Counter
from collections.abc import Generator
from typing import TYPE_CHECKING

# import more_itertools as mi
# from ..utils.policies import Policy
from ..utils.result import Result
from .technique import Technique

if TYPE_CHECKING:
    #     from ..objects import Cell
    from ..objects.containers import Container


class NakedQuadruple(Technique):
    def __init__(self, containers: list[Container]) -> None:
        super().__init__(containers)
        self.containers = containers

    def __call__(self) -> Generator[Result]: ...


class HiddenQuadruple(Technique):
    def __init__(self, containers: list[Container]) -> None:
        super().__init__(containers)
        self.containers = containers

    def __call__(self) -> Generator[Result]: ...

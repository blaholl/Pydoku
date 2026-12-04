from abc import ABC, abstractmethod
from collections.abc import Callable, Generator, Iterable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..utils.result import Result


class Technique(ABC):
    """Abstract base class for defining techniques as iterable callables.

    Note:
        Requires subclasses to implement the :func:`__call__()` method.

    Args:
        sequence (Iterable): A sequence over which to iterate.

    Yields:
        Result: A :class:`Result` object depending on how the technique is defined.
    """

    def __init__(self, sequence: Iterable) -> None:
        self._sequence = sequence
        self._index = 0

    @abstractmethod
    def __call__(self) -> Generator[Result]: ...

    def __iter__(self) -> Generator[Callable[..., Result]]:
        yield from self.__call__()

    def __next__(self) -> object:
        if self._index < len(self._sequence):
            item = self._sequence[self._index]
            self._index += 1
            return item
        else:
            raise StopIteration

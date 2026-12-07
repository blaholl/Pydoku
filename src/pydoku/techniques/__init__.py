"""Sudoku techniques.

Techniques contains all of the logic to execute each Sudoku technique, grouped by general
technique type.
"""

from .doubles import HiddenDouble as HiddenDouble
from .doubles import NakedDouble as NakedDouble
from .jellyfish import Jellyfish as Jellyfish
from .quadruples import HiddenQuadruple as HiddenQuadruple
from .quadruples import NakedQuadruple as NakedQuadruple
from .rectangles import AvoidableRectangle as AvoidableRectangle
from .singles import HiddenSingle as HiddenSingle
from .singles import NakedSingle as NakedSingle
from .swordfish import Swordfish as Swordfish
from .triples import HiddenTriple as HiddenTriple
from .triples import NakedTriple as NakedTriple
from .tuples import LockedCandidate as LockedCandidate
from .tuples import PointingTuple as PointingTuple
from .unique_rectangles import UniqueRectangle as UniqueRectangle
from .wings import XWing as XWing
from .wings import XYZWing as XYZWing
from .wings import YWing as YWing

__all__ = [
    "AvoidableRectangle",
    "HiddenDouble",
    "HiddenQuadruple",
    "HiddenSingle",
    "HiddenTriple",
    "Jellyfish",
    "LockedCandidate",
    "NakedDouble",
    "NakedQuadruple",
    "NakedSingle",
    "NakedTriple",
    "PointingTuple",
    "Swordfish",
    "UniqueRectangle",
    "XWing",
    "XYZWing",
    "YWing",
]

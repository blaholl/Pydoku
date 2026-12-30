"""Sudoku techniques.

Techniques contains all of the logic to execute each Sudoku technique, grouped by general
technique type.
"""

from .aic import TwoStringKite as TwoStringKite
from .doubles import HiddenDouble as HiddenDouble
from .doubles import NakedDouble as NakedDouble
from .hidden_rectangles import HiddenRectangleType1 as HiddenRectangleType1
from .hidden_rectangles import HiddenRectangleType2 as HiddenRectangleType2
from .hidden_rectangles import HiddenRectangleType3 as HiddenRectangleType3
from .hidden_rectangles import HiddenRectangleType4 as HiddenRectangleType4
from .jellyfish import Jellyfish as Jellyfish
from .quadruples import HiddenQuadruple as HiddenQuadruple
from .quadruples import NakedQuadruple as NakedQuadruple
from .rectangles import AvoidableRectangle as AvoidableRectangle
from .singles import HiddenSingle as HiddenSingle
from .singles import NakedSingle as NakedSingle
from .skyscraper import Skyscraper as Skyscraper
from .swordfish import Swordfish as Swordfish
from .triples import HiddenTriple as HiddenTriple
from .triples import NakedTriple as NakedTriple
from .tuples import LockedCandidate as LockedCandidate
from .tuples import PointingTuple as PointingTuple
from .unique_rectangles.ur_type_1 import UniqueRectangleType1 as UniqueRectangleType1
from .unique_rectangles.ur_type_2 import UniqueRectangleType2 as UniqueRectangleType2
from .unique_rectangles.ur_type_3 import UniqueRectangleType3 as UniqueRectangleType3
from .unique_rectangles.ur_type_4 import UniqueRectangleType4 as UniqueRectangleType4
from .unique_rectangles.ur_type_5 import UniqueRectangleType5 as UniqueRectangleType5
from .wings import XWing as XWing
from .wings import XYZWing as XYZWing
from .wings import YWing as YWing

__all__ = [
    "AvoidableRectangle",
    "HiddenDouble",
    "HiddenQuadruple",
    "HiddenRectangleType1",
    "HiddenRectangleType2",
    "HiddenRectangleType3",
    "HiddenRectangleType4",
    "HiddenSingle",
    "HiddenTriple",
    "Jellyfish",
    "LockedCandidate",
    "NakedDouble",
    "NakedQuadruple",
    "NakedSingle",
    "NakedTriple",
    "PointingTuple",
    "Skyscraper",
    "Swordfish",
    "TwoStringKite",
    "UniqueRectangleType1",
    "UniqueRectangleType2",
    "UniqueRectangleType3",
    "UniqueRectangleType4",
    "UniqueRectangleType5",
    "XWing",
    "XYZWing",
    "YWing",
]

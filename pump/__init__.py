"""The project's own pump: DC40/10-style parts and how they stack.

Library blocks (``cadbuildr.fluids``) do the reusable work: duty-point
sizing, the impeller, the constant-velocity volute outline, the magnetic
coupling, the DC motor and the cover-seal bore. The casing, cover, adapter,
foot, strap and the assembly are this unit's own and live here.
"""

from .frame import DC40, DC40_DUTY
from .mounting import MotorAdapter, MotorStrap, PumpFoot
from .unit import MagDrivePump
from .wet_end import MagDriveCasing, MagDriveCover, WetEnd

__all__ = [
    "DC40",
    "DC40_DUTY",
    "MagDriveCasing",
    "MagDriveCover",
    "MagDrivePump",
    "MotorAdapter",
    "MotorStrap",
    "PumpFoot",
    "WetEnd",
]

"""The same pump with the cover off and the front half cut away, so the
impeller, the driven magnet rotor, the containment cup and the drive magnet
show.

Run it with Play in CADbuildr Prototype, or ``python cutaway.py``.
"""

from cadbuildr.foundation import show
from cadbuildr.fluids.pumps import size_pump

from pump import DC40, DC40_DUTY, MagDrivePump

duty = size_pump(*DC40_DUTY, DC40["speed_rpm_est"])
show(MagDrivePump(duty, section=True))

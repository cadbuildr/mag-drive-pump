"""The same pump with the cover off and the front half cut away, so the
impeller, the driven magnet rotor, the containment cup and the drive magnet
show."""

from cadbuildr.foundation import show
from cadbuildr.fluids import MagDrivePump

show(MagDrivePump(flow=1.8, head=8.5, cutaway=True, section=True))

"""A complete 12 V magnetic-drive centrifugal pump, sized from its duty point.

The layout follows the Totton DC40/10. The wet end is sized from the duty
point (1.8 m3/h at 8.5 m head) with the ``cadbuildr.fluids`` sizing
functions: specific speed, impeller diameter, outlet width and blade count,
and a constant-velocity volute. The parts round it are this project's own
(``pump/``), stacked on the pump axis:

- 12 V DC motor with its end cap and lead, held on a bent-steel foot by a strap
- motor adapter carrying the drive magnet
- rear casing with the containment cup
- driven magnet rotor and impeller on a ceramic spindle
- front cover with six M4 screws and the cover O-ring
- G1/2 hose barbs on the inlet and outlet

Run ``cutaway.py`` to see the impeller and magnets inside.

Run it with Play in CADbuildr Prototype, or ``python main.py``.
"""

from cadbuildr.foundation import show
from cadbuildr.fluids.pumps import size_pump

from pump import DC40, MagDrivePump

FLOW, HEAD = 1.8, 8.5  # m3/h, m: read off the DC40/10 curve
duty = size_pump(FLOW, HEAD, DC40["speed_rpm_est"])  # nq, d2, b2, blades, volute
pump = MagDrivePump(duty)

L, W, H = pump.overall
print(
    f"specific speed nq {duty.nq:.1f}, impeller {duty.d2:.1f} mm x {duty.blades} blades, "
    f"O-ring {pump.oring.name}, unit {L:.0f} x {W:.0f} x {H:.0f} mm"
)

show(pump)

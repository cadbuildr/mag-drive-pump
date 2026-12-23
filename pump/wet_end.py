"""The wet end: rear casing (volute + containment cup) and the front cover.

Both are sized from the duty point through :class:`WetEnd`. The volute is
the library's constant-velocity spiral (``volute_spiral``); the cover seal
is the first AS568 ring that seals the impeller bore (``seal_bore``).
"""

from __future__ import annotations

import math

from cadbuildr.foundation import (
    Circle,
    Extrusion,
    Offset2D,
    Part,
    Point,
    Polygon,
    Sketch,
    make_anchor,
)
from cadbuildr.foundation.interfaces import Shaft
from cadbuildr.fluids.pumps import seal_bore, volute_spiral
from cadbuildr.fluids.pumps.impeller import RUNNING_GAP, TONGUE
from cadbuildr.stdlib.interfaces import Port
from cadbuildr.stdlib.standards import pipe_thread

from .frame import (
    CASING_WALL_EST,
    COVER_T_EST,
    CUP_WALL_EST,
    NOZZLE_L_EST,
    PP_BLACK,
    RIB_H_EST,
    RIB_W_EST,
    SCREW_BOSS_EST,
    SPIGOT_EST,
)
from .geometry import X, Z, datum, disc_x, half_cut, poly_yz


class WetEnd:
    """Shared casing / cover geometry from the hydraulics (mm, unit frame)."""

    def __init__(self, d2, b3, throat_h, cutwater_gap, port, shaft_h, mag_d):
        self.r3 = d2 / 2.0 * (1.0 + cutwater_gap)  # volute base circle
        self.grow = throat_h + TONGUE
        self.b3, self.h = b3, shaft_h
        self.port = t = pipe_thread(port)
        self.boss_d = max(18.0, t.major + 5.0) + 4.0
        self.front = self.boss_d / 2.0 + 1.0 - b3 / 2.0  # land ahead of the volute
        self.w = CASING_WALL_EST
        self.screw_r = self.r3 + self.grow + self.w + SCREW_BOSS_EST
        self.dc = 2.0 * (self.screw_r + 5.5)  # casing / cover diameter
        self.x_rear = -(self.front + b3 + self.w)
        self.cup_d = mag_d + 2 * (CUP_WALL_EST + 0.8)
        self.cup_l = 0.9 * mag_d + 4.0
        # cover spigot in the front bore, static radial O-ring gland
        self.bore, self.seal = seal_bore(d2 + 2.0)
        self.oring = self.seal.ring
        # discharge: tangential duct up (+Z) on the +Y side
        self.y_out = self.r3 + TONGUE + throat_h / 2.0
        self.x_out = -self.front - b3 / 2.0
        self.z_port = self.dc / 2.0 + 4.0


def _ring_holes(n, r, a0):
    for k in range(n):
        a = math.radians(a0 + 360.0 / n * k)
        yield r * math.cos(a), r * math.sin(a)


class MagDriveCasing(Part):
    """Rear casing (PP): body round the constant-velocity volute, the front
    land bore, the tangential discharge up to a tapped G port boss, the
    containment cup the driven magnet runs in (sealless: the only seal is
    the cover O-ring), a rear flange with four holes to the motor adapter,
    six tapped cover-screw holes.

    Datums: ``joint`` (x = 0, the cover seat), ``shaft`` (impeller seat),
    ``outlet`` (Port), ``rear`` (flange face, +Z = -X), ``rotor`` (cup
    bottom). ``section`` removes the -Y half.
    """

    def __init__(self, g: WetEnd, section: bool = False):
        h, b3, w, xr, cw = g.h, g.b3, g.w, g.x_rear, CUP_WALL_EST
        # body, and the volute outline grown by the wall (covers the duct)
        disc_x(self, xr, 0.0, g.dc, z=h)
        cav = [(y, z + h) for y, z in volute_spiral(g.r3, g.grow, g.dc / 2.0 + 4.0)]
        poly = Polygon.from_points(Sketch(self.yz()), cav)
        self.add_operation(Extrusion(Offset2D(shape=poly, distance=w), xr, 0.0))
        # volute cavity and the front land bore (the impeller's front shroud)
        poly_yz(self, cav, -g.front - b3, 0.1, cut=True)
        disc_x(self, -g.front - 0.01, 0.1, g.bore, z=h, cut=True)
        # outlet port boss over the duct: tapped G thread, passage down
        t, top = g.port, g.z_port
        for r, z0, z1, cut in (
            (g.boss_d / 2.0, h, top, False),
            (t.tap_drill / 2.0, top - 12.0, top + 0.1, True),
            (
                min(t.tap_drill / 2.0 - 1.0, math.sqrt(g.grow * b3 / math.pi)),
                h,
                top - 11.9,
                True,
            ),
        ):
            s = Sketch(self.xy())
            self.add_operation(
                Extrusion(Circle(Point(s, g.x_out, g.y_out), r), z0, z1, cut=cut)
            )
        # containment cup and the rear flange
        cup_in = g.cup_d - 2 * cw
        disc_x(self, xr - g.cup_l, xr + 0.1, g.cup_d, z=h)
        disc_x(self, xr - g.cup_l + cw, xr + 0.2, cup_in, z=h, cut=True)
        disc_x(self, xr - 0.01, -g.front - b3 + 0.01, cup_in, z=h, cut=True)
        disc_x(self, xr - 5.0, xr + 0.01, g.dc, z=h)
        disc_x(self, xr - 5.0, xr + 0.02, g.cup_d + 0.2, z=h, cut=True)
        disc_x(self, xr - g.cup_l, xr + 0.1, g.cup_d, z=h)  # cup through the flange
        disc_x(self, xr - g.cup_l + cw, xr + 0.2, cup_in, z=h, cut=True)
        for y, z in _ring_holes(4, g.screw_r, 45):
            disc_x(self, xr - 5.1, xr + 0.1, 4.5, y=y, z=h + z, cut=True)
        for y, z in _ring_holes(6, g.screw_r, 90):  # tapped M4 for the cover
            disc_x(self, -10.0, 0.1, 3.3, y=y, z=h + z, cut=True)
        datum(self, "joint", (0.0, 0.0, h), z_axis=X)
        self.add_interface(
            Shaft(d=6.0),
            self.add_anchor(
                make_anchor(
                    "shaft", (-g.front - b3 + RUNNING_GAP, 0.0, h), z_axis=X, x_axis=Z
                )
            ),
        )
        self.add_interface(
            Port(kind="thread", size=t.designation),
            self.add_anchor(make_anchor("outlet", (g.x_out, g.y_out, top))),
        )
        datum(self, "rear", (xr - 5.0, 0.0, h), z_axis=(-1.0, 0.0, 0.0))
        datum(self, "rotor", (xr - g.cup_l + cw + 0.5, 0.0, h), z_axis=X)
        if section:
            half_cut(self, xr - g.cup_l - 10.0, 10.0, g.dc + 20.0)
        self.geom = g
        self.paint(PP_BLACK)


class MagDriveCover(Part):
    """Front cover (PP): disc over the casing joint, a spigot into the
    front bore carrying the O-ring groove, six radial ribs, six screw
    bosses and the axial suction nozzle ending in a tapped G port.

    Datums: ``seat`` (x = 0, +Z = -X, on the casing ``joint``), ``suction``
    (Port), ``oring`` (groove centre), ``screw_<k>`` (boss faces, +Z = +X).
    """

    def __init__(self, g: WetEnd, eye_d: float):
        h, T, sp, pg = g.h, COVER_T_EST, SPIGOT_EST, g.seal
        disc_x(self, 0.0, T - 2.0, g.dc, z=h)
        disc_x(self, T - 2.01, T, g.dc - 6.0, z=h)
        # spigot into the casing's front bore, with the O-ring groove
        disc_x(self, -sp, 0.01, g.bore - 0.2, z=h)
        xg, gw = -sp / 2.0, pg.gland.width / 2.0
        disc_x(self, xg - gw, xg + gw, g.bore + 1.0, z=h, cut=True)
        disc_x(self, xg - gw - 0.01, xg + gw + 0.01, pg.groove_d, z=h)
        self.add_anchor(make_anchor("oring", (xg, 0.0, h), z_axis=X, x_axis=Z))
        # six ribs from the nozzle to the rim
        r0, r1 = g.boss_d / 2.0 - 1.0, g.screw_r - 4.0
        for k in range(6):
            ca, sa = math.cos(math.radians(60 * k)), math.sin(math.radians(60 * k))
            py, pz = -sa * RIB_W_EST / 2.0, ca * RIB_W_EST / 2.0
            pts = [
                (r0 * ca + py, h + r0 * sa + pz),
                (r1 * ca + py, h + r1 * sa + pz),
                (r1 * ca - py, h + r1 * sa - pz),
                (r0 * ca - py, h + r0 * sa - pz),
            ]
            poly_yz(self, pts, T - 0.1, T + RIB_H_EST)
        # six screw bosses with clearance holes
        for k, (y, z) in enumerate(_ring_holes(6, g.screw_r, 90)):
            disc_x(self, 0.0, T + 2.0, 10.0, y=y, z=h + z)
            disc_x(self, -0.1, T + 2.1, 4.4, y=y, z=h + z, cut=True)
            self.add_anchor(
                make_anchor(f"screw_{k + 1}", (T + 2.0, y, h + z), z_axis=X, x_axis=Z)
            )
        # suction nozzle: boss with the tapped port, eye through
        L = NOZZLE_L_EST
        disc_x(self, T - 0.1, T + L, g.boss_d, z=h)
        disc_x(self, T + L - 12.0, T + L + 0.1, g.port.tap_drill, z=h, cut=True)
        disc_x(self, -0.1, T + L - 11.9, float(eye_d), z=h, cut=True)
        datum(self, "seat", (0.0, 0.0, h), z_axis=(-1.0, 0.0, 0.0))
        self.add_interface(
            Port(kind="thread", size=g.port.designation),
            self.add_anchor(
                make_anchor("suction", (T + L, 0.0, h), z_axis=X, x_axis=Z)
            ),
        )
        self.paint(PP_BLACK)

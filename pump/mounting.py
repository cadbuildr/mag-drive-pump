"""What carries the drive line: motor adapter, bent-steel foot, motor strap."""

from __future__ import annotations

import math

from cadbuildr.foundation import Circle, Extrusion, Part, Point, Sketch, make_anchor

from .frame import ADAPTER_GREY, FOOT_T_EST, STRAP_T_EST, STRAP_W_EST, ZINC
from .geometry import X, datum, disc_x, half_cut, poly_yz, revolve_x


class MotorAdapter(Part):
    """Grey lantern between the motor flange and the casing; the drive
    magnet turns inside it, round the casing's containment cup. Along -X
    from ``front`` (x = 0, the casing ``rear`` mates here) to ``motor``
    (+Z = -X, the motor face). Four tapped holes on the front face.
    ``section`` removes the -Y half.
    """

    def __init__(self, casing_d, motor_d, length, cup_d, screw_r, section=False):
        D, Dm, L = float(casing_d), float(motor_d), float(length)
        # flange to the casing, a waisted body, the motor spigot socket
        revolve_x(
            self,
            [
                (0.0, 0.0),
                (0.0, D / 2.0),
                (-6.0, D / 2.0),
                (-10.0, Dm / 2.0 + 4.0),
                (-L + 6.0, Dm / 2.0 + 4.0),
                (-L + 6.0, Dm / 2.0 + 2.0),
                (-L, Dm / 2.0 + 2.0),
                (-L, 0.0),
            ],
        )
        self.bore = float(cup_d) + 8.0
        disc_x(self, -L - 0.1, 0.1, self.bore, cut=True)
        disc_x(self, -L - 0.1, -L + 6.0, Dm + 0.4, cut=True)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            y, z = screw_r * math.cos(a), screw_r * math.sin(a)
            disc_x(self, -8.0, 0.1, 3.3, y=y, z=z, cut=True)
        if section:
            half_cut(self, -L - 1.0, 1.0, D)
        datum(self, "front", z_axis=X)
        datum(self, "motor", (-L + 6.0, 0.0, 0.0), z_axis=(-1.0, 0.0, 0.0))
        self.length = L
        self.paint(ADAPTER_GREY)


class PumpFoot(Part):
    """Bent zinc-plated steel foot [T1]: two base flanges ``foot_w`` x
    ``foot_l`` with four Ø``hole_d`` holes on ``hole_w`` x ``hole_l``
    centres, two inclined legs and a cradle arc under the motor. Base
    underside on z = 0 (``base``, +Z down); ``cradle`` (+Z up) is the
    motor-axis datum at ``shaft_h``.
    """

    def __init__(
        self,
        foot_w,
        foot_l,
        hole_w,
        hole_l,
        hole_d,
        shaft_h,
        motor_d,
        thickness=FOOT_T_EST,
    ):
        W, Lf, t, h = float(foot_w), float(foot_l), float(thickness), float(shaft_h)
        rm = float(motor_d) / 2.0
        y_leg = rm * 0.62
        z_cr = h - math.sqrt(rm * rm - y_leg * y_leg)
        flange_in = W / 2.0 - 18.0
        for s in (-1.0, 1.0):
            flange = [
                (s * flange_in, 0.0),
                (s * W / 2.0, 0.0),
                (s * W / 2.0, t),
                (s * flange_in, t),
            ]
            poly_yz(self, flange[:: int(s)], -Lf / 2.0, Lf / 2.0)
            # inclined leg from the flange's inner edge up to the cradle
            leg = [
                (s * flange_in, 0.0),
                (s * (flange_in - t * 1.2), 0.0),
                (s * (y_leg - t * 0.2), z_cr + 0.5),
                (s * (y_leg + t), z_cr),
            ]
            poly_yz(self, leg[:: int(s)], -Lf / 2.0, Lf / 2.0)
        # cradle: arc band under the motor
        n, a0 = 16, math.atan2(-(h - z_cr), y_leg)
        arc = []
        for i in range(n + 1):
            a = -math.pi - a0 + (math.pi + 2 * a0) * i / n
            arc.append(((rm + 0.2) * math.cos(a), h + (rm + 0.2) * math.sin(a)))
        outer = []
        for y, z in reversed(arc):
            a = math.atan2(z - h, y)
            outer.append(
                ((rm + 0.2 + t) * math.cos(a), h + (rm + 0.2 + t) * math.sin(a))
            )
        poly_yz(self, arc + outer, -Lf / 2.0 + 4.0, Lf / 2.0 - 4.0)
        for sy in (-1.0, 1.0):
            for sx in (-1.0, 1.0):
                c = Point(
                    Sketch(self.xy()),
                    sx * float(hole_l) / 2.0,
                    sy * float(hole_w) / 2.0,
                )
                self.add_operation(
                    Extrusion(Circle(c, float(hole_d) / 2.0), -0.1, t + 0.1, cut=True)
                )
        datum(self, "base", down=True)
        datum(self, "cradle", (0.0, 0.0, h))
        self.paint(ZINC)


class MotorStrap(Part):
    """Steel band round the motor can with two ears on top and the clamp
    screw hole, centred on the motor axis at ``shaft_h`` (``axis`` datum,
    +Z down: mate it on the foot's ``cradle``). ``screw`` (+Z = -Y) is the
    clamp screw's seat on the -Y ear.
    """

    def __init__(self, motor_d, shaft_h, width=STRAP_W_EST):
        r, w, h, t = float(motor_d) / 2.0, float(width), float(shaft_h), STRAP_T_EST
        revolve_x(
            self,
            [
                (-w / 2.0, r + 0.1),
                (w / 2.0, r + 0.1),
                (w / 2.0, r + 0.1 + t),
                (-w / 2.0, r + 0.1 + t),
            ],
            z0=h,
        )
        gap = 4.0
        for s in (-1.0, 1.0):
            ear = [
                (s * gap / 2.0, h + r - 1.0),
                (s * (gap / 2.0 + t), h + r - 1.0),
                (s * (gap / 2.0 + t), h + r + 9.0),
                (s * gap / 2.0, h + r + 9.0),
            ]
            poly_yz(self, ear[:: int(s)], -w / 2.0 + 2.0, w / 2.0 - 2.0)
        slot = [
            (-gap / 2.0, h + r - 2.0),
            (gap / 2.0, h + r - 2.0),
            (gap / 2.0, h + r + 2.0),
            (-gap / 2.0, h + r + 2.0),
        ]
        poly_yz(self, slot, -w / 2.0 - 0.1, w / 2.0 + 0.1, cut=True)
        c = Point(Sketch(self.xz()), 0.0, h + r + 5.0)
        self.add_operation(Extrusion(Circle(c, 2.2), -gap, gap, cut=True))
        datum(self, "axis", (0.0, 0.0, h), down=True)
        self.add_anchor(
            make_anchor(
                "screw",
                (0.0, -(gap / 2.0 + t), h + r + 5.0),
                z_axis=(0.0, -1.0, 0.0),
                x_axis=X,
            )
        )
        self.paint(ZINC)

"""How the unit stacks: foot -> motor -> adapter -> casing -> rotor ->
impeller -> cover, every part mated at shared datums on the pump axis."""

from __future__ import annotations

from cadbuildr.foundation import Assembly
from cadbuildr.fluids.errors import AeroError
from cadbuildr.fluids.pumps import (
    DriveMagnet,
    MagnetRotor,
    MotorLead,
    PumpDuty,
    PumpMotor,
    Spindle,
    duty_impeller,
    volute_size,
)
from cadbuildr.stdlib.fasteners import PanHeadScrew, connect_with_screw
from cadbuildr.stdlib.fittings import HoseBarb
from cadbuildr.stdlib.standards.shaft_parts import ORingSeal

from .frame import (
    COVER_T_EST,
    CUP_WALL_EST,
    DC40,
    FOOT_T_EST,
    NOZZLE_L_EST,
    SPINDLE_D_EST,
    STAINLESS,
)
from .geometry import mate
from .mounting import MotorAdapter, MotorStrap, PumpFoot
from .wet_end import MagDriveCasing, MagDriveCover, WetEnd


def _screw(length):
    s = PanHeadScrew("M4", length, with_thread=False)
    s.paint(STAINLESS)
    return s


class MagDrivePump(Assembly):
    """The 12 V mag-drive pump for a sized ``duty`` in the ``frame``.

    ``cutaway`` leaves the cover, its screws and the suction barb off;
    ``section`` also halves the casing and the adapter (-Y half removed) so
    both magnets show. ``overall`` is (L, W, H), mm, from the foot face.
    """

    def __init__(
        self, duty: PumpDuty, frame=DC40, barbs=True, cutaway=False, section=False
    ):
        cutaway = cutaway or section
        fr, sd = frame, SPINDLE_D_EST
        h, port = fr["shaft_h"], fr["port"]
        motor_d, motor_l, ad_l = (
            fr["motor_d_est"],
            fr["motor_l_est"],
            fr["adapter_l_est"],
        )

        # wet end, from the duty point (library sizing + blocks)
        imp = duty_impeller(duty, sd)
        b3, throat_h = volute_size(duty, imp.height)
        mag_d = round(max(0.7 * duty.d2, sd + 14.0), 1)  # driven magnet, estimate
        hyd = (round(duty.d2, 2), round(b3, 2), round(throat_h, 2), duty.cutwater_gap)
        g = WetEnd(*hyd, port, 0.0, mag_d)
        if g.dc / 2.0 + FOOT_T_EST >= h:
            raise AeroError(
                f"a {g.dc:.0f} mm casing does not clear the foot (shaft at {h:g} mm)"
            )
        casing = MagDriveCasing(g, section=section)

        # foot, strap and motor (with its lead)
        foot = PumpFoot(
            fr["foot_w"],
            fr["foot_l"],
            fr["foot_hole_w"],
            fr["foot_hole_l"],
            fr["foot_hole_d"],
            h,
            motor_d,
        )
        self.ground(foot)
        strap = MotorStrap(motor_d, h)
        self.connect(strap.interface("axis"), foot.interface("cradle"))
        connect_with_screw(self, _screw(12), strap.anchor("screw"), drill=False)
        motor = PumpMotor(diameter=motor_d, length=motor_l)
        self.connect(motor.interface("seat"), foot.interface("cradle"))
        for pts, colour in motor.lead_points:
            self.connect(
                MotorLead(pts, colour).interface("local"), motor.interface("local")
            )

        # drive line: adapter on the motor, casing on the adapter
        adapter = MotorAdapter(g.dc, motor_d, ad_l, g.cup_d, g.screw_r, section=section)
        self.connect(adapter.interface("motor"), motor.interface("front"))
        self.connect(casing.interface("rear"), adapter.interface("front"))
        self.connect(imp.interface("bore"), casing.interface("shaft"))

        # magnetic coupling: driven rotor + spindle in the cup, drive ring round it
        rotor = MagnetRotor(
            diameter=mag_d, length=g.cup_l - CUP_WALL_EST - 1.5, spindle_d=sd
        )
        self.connect(rotor.interface("base"), casing.interface("rotor"))
        spindle = Spindle(d=sd, length=g.cup_l + g.b3 + g.front - 2.0)
        self.connect(spindle.interface("base"), casing.interface("rotor"))
        # back plate 1 mm behind the cup bottom, ring to the casing's rear face
        cup_back = g.cup_l - 5.0
        hub_l = (ad_l - 6.0) - cup_back - 3.0
        if hub_l < 1.0:
            raise AeroError(
                "the adapter is too short for the cup: no room for the drive magnet"
            )
        drive = DriveMagnet(cup_d=g.cup_d, ring_length=cup_back, hub_length=hub_l)
        self.connect(drive.interface("base"), motor.interface("front"))

        # ports, cover, O-ring and screws
        self.screws, self.barbs, self.cover = [], [], None
        if barbs:
            self.barbs.append(HoseBarb(fr["hose_id_est"], port))
            self.connect(self.barbs[0].interface("seat"), casing.interface("outlet"))
        if not cutaway:
            cover = MagDriveCover(g, eye_d=round(duty.d1, 2))
            self.connect(cover.interface("seat"), casing.interface("joint"))
            mate(self, cover.anchor("oring"), ORingSeal(g.oring.name).anchor("axis"))
            for k in range(6):
                self.screws.append(_screw(16))
                connect_with_screw(
                    self, self.screws[-1], cover.anchor(f"screw_{k + 1}"), drill=False
                )
            if barbs:
                self.barbs.append(HoseBarb(fr["hose_id_est"], port))
                self.connect(
                    self.barbs[-1].interface("seat"), cover.interface("suction")
                )
            self.cover = cover

        # overall envelope: L along the axis, W across, H from the foot face
        x_front = (
            0.0
            if cutaway
            else COVER_T_EST + NOZZLE_L_EST + (self.barbs[-1].length if barbs else 0.0)
        )
        x_back = g.x_rear - 5.0 - ad_l - 6.0 - motor_l
        top = h + g.z_port + (self.barbs[0].length if barbs else 0.0)
        self.overall = (x_front - x_back, max(fr["foot_w"], g.dc), top)
        self.duty, self.oring = duty, g.oring
        self.impeller, self.casing, self.adapter, self.motor = (
            imp,
            casing,
            adapter,
            motor,
        )
        self.rotor, self.drive_magnet = rotor, drive

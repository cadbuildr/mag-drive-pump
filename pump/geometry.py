"""Small sketch-and-extrude helpers shared by the pump's own parts.

Every part is built in the unit frame: pump axis along +X, +Z up.
"""

from __future__ import annotations

from typing import Sequence, Tuple

from cadbuildr.foundation import (
    Assembly,
    Axis,
    Circle,
    Connection,
    Extrusion,
    Lathe,
    Line,
    Part,
    Point,
    Polygon,
    RigidJoint,
    Sketch,
    make_anchor,
)
from cadbuildr.foundation.interfaces import PlaneFace

X = (1.0, 0.0, 0.0)
Z = (0.0, 0.0, 1.0)


def revolve_x(part: Part, pts: Sequence[Tuple[float, float]], z0: float = 0.0) -> None:
    """Revolve an (x, r) outline about the line y = 0, z = ``z0``."""
    s = Sketch(part.xz())
    s.pencil.move_to(pts[0][0], pts[0][1] + z0)
    for x, r in pts[1:]:
        s.pencil.line_to(x, r + z0)
    part.add_operation(
        Lathe(s.pencil.close(), Axis(Line(Point(s, 0, z0), Point(s, 1, z0))))
    )


def disc_x(part: Part, x0, x1, d, y=0.0, z=0.0, cut=False) -> None:
    """Cylinder along X from ``x0`` to ``x1`` centred on (y, z)."""
    s = Sketch(part.yz())
    part.add_operation(Extrusion(Circle(Point(s, y, z), d / 2.0), x0, x1, cut=cut))


def poly_yz(part: Part, pts, x0, x1, cut=False) -> None:
    """Prism along X from ``x0`` to ``x1`` over a (y, z) polygon."""
    s = Sketch(part.yz())
    part.add_operation(
        Extrusion(
            Polygon.from_points(s, [tuple(map(float, p)) for p in pts]), x0, x1, cut=cut
        )
    )


def half_cut(part: Part, x0, x1, reach) -> None:
    """Remove the -Y half (y < 0) between ``x0`` and ``x1`` (section view)."""
    poly_yz(
        part,
        [(-reach, -reach), (0.0, -reach), (0.0, reach), (-reach, reach)],
        x0,
        x1,
        cut=True,
    )


def datum(part: Part, name: str, pos=(0.0, 0.0, 0.0), down=False, z_axis=None) -> None:
    """A named PlaneFace datum: +Z up (or down), or along ``z_axis`` with +Z as x."""
    if z_axis is None:
        anchor = make_anchor(name, tuple(pos), z_down=down)
    else:
        anchor = make_anchor(name, tuple(pos), z_axis=z_axis, x_axis=Z)
    part.add_interface(PlaneFace(name=name), part.add_anchor(anchor))


def mate(asm: Assembly, parent_anchor, child_anchor) -> None:
    """Face-to-face rigid mate of two bare anchors."""
    asm.add_connection(
        Connection(
            joint=RigidJoint(parent_anchor=parent_anchor, child_anchor=child_anchor),
            modifiers=[],
        )
    )

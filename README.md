# 12 V magnetic-drive pump

A complete 12 V magnetically coupled centrifugal pump, sized from its duty
point and built as parametric CADbuildr code. The layout follows the Totton
DC40/10. Give a flow and a head, and the wet end is sized for it: specific
speed, impeller diameter, outlet width, blade count and a constant-velocity
volute.

![The complete pump](images/iso.png)

[Open in CADbuildr](https://hub.cadbuildr.com/prototype?repo=cadbuildr/mag-drive-pump@main) ·
[Project on the Hub](https://hub.cadbuildr.com/projects/cadbuildr/mag-drive-pump)

## What's in it

| Part | Detail |
|---|---|
| Motor | 12 V DC can with end cap and lead, held by a strap |
| Foot | Bent-steel foot with the published 88.2 x 54.8 mm hole pattern |
| Adapter | Motor adapter carrying the drive magnet |
| Casing | Rear casing with the containment cup and the volute |
| Rotor | Driven magnet rotor and impeller on a ceramic spindle |
| Cover | Front cover with six M4 screws and an AS568-222 O-ring |
| Ports | G1/2 hose barbs on the inlet and outlet |

For 1.8 m³/h at 8.5 m: specific speed 27, a 41.5 mm impeller with 7 blades,
and a 264 x 100 x 134 mm unit.

![Side view](images/front.png)

`cutaway.py` shows the same pump sectioned, with the impeller and the magnet coupling.

## Run it

Open the project in CADbuildr Prototype and press Play, or locally:

```bash
pip install -e .
python main.py        # the pump
python cutaway.py     # cover off, front half cut away
```

```python
duty = size_pump(1.8, 8.5, DC40["speed_rpm_est"])  # m3/h, m, rpm
pump = MagDrivePump(duty)                          # pump/unit.py
```

## How it's built

The project assembles the pump itself; `cadbuildr.fluids` supplies only
the blocks another pump would reuse.

- **Sizing** (`cadbuildr.fluids`): `size_pump` (specific speed nq, impeller
  d2 / b2, eye, Pfleiderer blade count, volute throat; built on
  `specific_speed`, `head_coefficient`, `outlet_width_ratio`, `blade_count`),
  `duty_impeller` (the shrouded impeller for that duty) and `volute_size`
  (volute width and throat height).
- **Library blocks**: `volute_spiral` (constant-velocity volute outline, cut
  into the casing), `MagnetRotor`, `DriveMagnet` and `Spindle` (the magnetic
  coupling), `PumpMotor` + `MotorLead` (12 V motor and its lead),
  `seal_bore` (cover-spigot bore and its AS568 O-ring); from
  `cadbuildr-stdlib`: `ORingSeal`, `HoseBarb` (G1/2), `PanHeadScrew` (M4).
- **This project** (`pump/`): the DC40/10 frame data and estimates
  (`frame.py`), the casing with its containment cup and the cover
  (`wet_end.py`), the motor adapter, foot and strap (`mounting.py`), and how
  it all stacks on the pump axis (`unit.py`).

## Built with

[`cadbuildr-fluids`](https://pypi.org/project/cadbuildr-fluids/) (duty sizing, impeller, volute, magnetic coupling, motor),
[`cadbuildr-stdlib`](https://pypi.org/project/cadbuildr-stdlib/) (ports, hose barbs, O-rings, screws) and
[`cadbuildr-foundation`](https://pypi.org/project/cadbuildr-foundation/).

MIT licensed.

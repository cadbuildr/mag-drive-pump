"""The Totton DC40/10 frame this unit copies: published figures and estimates.

Published [T1] (Totton Pumps DC40/10 data sheet, RS Components document
0900766b808e17de): 12 / 24 V DC; 65 W motor output; max 50 l/min, max
10.8 m head; max body pressure 1.4 bar; 2.6 kg; overall 220 x 97 x 130 mm
(table; the drawing shows 250 long, 125 high); shaft-centre height 57.8;
foot 100 wide with holes 88.2 apart, 70 long with holes 54.8 apart, 4 x
Ø4.8; ports 1/2" BSP or plain 21 mm; wetted parts PP housing, EPDM O-ring,
PP-encapsulated magnet, alumina ceramic spindle.

Estimated (``*_est`` / ``*_EST``; the drawing is marked "not to scale" and
gives no other figure): motor-can diameter and length, motor speed, adapter
length, wall thicknesses, rib and boss sizes, magnet sizes.
"""

DC40 = dict(
    shaft_h=57.8,
    foot_w=100.0,
    foot_hole_w=88.2,
    foot_l=70.0,
    foot_hole_l=54.8,
    foot_hole_d=4.8,
    port="G1/2",
    volts=12.0,
    motor_w=65.0,
    max_flow_lpm=50.0,
    max_head_m=10.8,
    mass_kg=2.6,
    overall_l=250.0,
    overall_h=125.0,
    # scaled off the "not to scale" drawing (estimates)
    motor_d_est=68.0,
    motor_l_est=140.0,
    adapter_l_est=40.0,
    speed_rpm_est=6000.0,
    hose_id_est=19.0,
)
#: Duty read off the [T1] performance curve: 30 l/min at about 8.5 m.
DC40_DUTY = (1.8, 8.5)
#: Alumina spindle diameter, mm (estimate).
SPINDLE_D_EST = 6.0

PP_BLACK = "#26282b"
ADAPTER_GREY = "#5d636b"
ZINC = "#bcc1c7"
STAINLESS = "#cfd3d8"

#: Walls and small features, mm (estimates).
CASING_WALL_EST = 3.0
COVER_T_EST = 6.0
#: Cover spigot depth into the casing bore, mm (estimate).
SPIGOT_EST = 7.0
#: Suction nozzle length beyond the cover, mm (estimate).
NOZZLE_L_EST = 16.0
RIB_H_EST, RIB_W_EST = 4.0, 3.0
SCREW_BOSS_EST = 4.5  # screw circle beyond the volute wall
CUP_WALL_EST = 1.5
FOOT_T_EST = 2.0
STRAP_W_EST, STRAP_T_EST = 16.0, 1.5

#!/usr/bin/env python3
"""Generator for the compact reset-shaft dive line counter. Writes project/*.part.txt and main.asm.txt."""
import math, os, json
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project")
os.makedirs(OUT, exist_ok=True)
def w(name, text):
    with open(os.path.join(OUT, name + ".txt"), "w") as f: f.write(text.strip() + "\n")
def rad(a): return math.radians(a)
def P(r, a): return "[%.4f mm, %.4f mm]" % (r * math.cos(rad(a)), r * math.sin(rad(a)))
def pt(x, y): return "[%.4f mm, %.4f mm]" % (x, y)
def sector(a0, a1, R=24.0):
    n = max(2, int(math.ceil((a1 - a0) / 15.0)) + 1)
    return "polygon([%s])" % ", ".join(["[0, 0]"] + [P(R, a0 + (a1 - a0) * i / (n - 1)) for i in range(n)])
def DY(r, phi): return (-r * math.sin(rad(phi)), r * math.cos(rad(phi)))     # device (y, z) of an angle measured from up toward the front
def dsector(a0, a1, R):
    n = max(2, int(math.ceil((a1 - a0) / 12.0)) + 1)
    return "polygon([%s])" % ", ".join(["[0, 0]"] + [pt(*DY(R, a0 + (a1 - a0) * i / (n - 1))) for i in range(n)])
def poly(pts, corners=None):
    s = "polygon([%s]" % ", ".join(pt(*p) for p in pts)
    if corners: s += ", corner: [%s]" % ", ".join("%g mm" % c for c in corners)
    return s + ")"
HEAD = 'partdown 3\n'
# ------------------------------------------------------------ gears (proven shapes at 0.8 scale)
MOD = 1.6; C = 23.04; TIP = 16.8; P_TIP = 8.48; ROOT = 14.0; TIP_CARRY = 17.36; RLOCK = 17.4; BKL = 0.5
SH_D = 12.0; BORE = 12.7; R_POCKET = 10.4; CAR_D = 6.0; PBORE = 6.7; R_FAT = 4.6
TH_P = 232.0; TH_W = 45.0
A_T1 = (TH_P - 9 - 324) % 360; A_T2 = A_T1 - 18
HUB0 = (TH_P - 9) % 18; PIN0 = (TH_P + 180 - 45) % 90; LAG = 2.0
PIN_Y = -C * math.sin(rad(TH_P)); PIN_Z = C * math.cos(rad(TH_P))
UY, UZ = PIN_Y / C, PIN_Z / C          # unit vector from drum shaft to pinion shaft
VY, VZ = -UZ, UY
G20 = "gear(20, module: %.1f mm, backlash: %.2f mm)" % (MOD, BKL)
G8 = "gear(8, module: %.1f mm, shift: 0.4)" % MOD
# ------------------------------------------------------------ reset dogs
HOME = 0.0; PEG_H = 11.0; FIN_H = 6.5; R_PEG = 9.9; R_FIN_TIP = 7.6; FIN_A = HOME + PEG_H + FIN_H
STROKE = 5.8
# ------------------------------------------------------------ stack along X
W_T, W_L, W_CONE, W_BAR, W_G = 3.0, 2.5, 3.4, 6.4, 4.6
L_DRUM = W_T + W_L + W_CONE + W_BAR + W_G          # 19.9
L_TENS = 2.3 + 6.6 + W_G                           # 13.5 with its neck
L_WHEEL = 16.7; L_PIN = 10.2
XIN = -34.05; XW0 = XIN - 7.9; XLIP = XW0 + 2.2
X_TENS = XIN + 0.3 - 2.3                           # left end of the tens neck
X_MET = X_TENS + L_TENS + 0.5; X_TEN = X_MET + L_DRUM + 0.5; X_WH = X_TEN + L_DRUM + 0.5
XE = X_WH + L_WHEEL + 0.3; XEO = XE + 5.0
X_P3 = X_TENS + L_TENS - W_G; X_P2 = X_MET + L_DRUM - W_G; X_P1 = X_TEN + L_DRUM - W_G   # left ends of the pinions
X_GROOVE = X_WH + 9.285
T_LINK = 6.5; X_LINK = XW0 - T_LINK; T_KNOB = 8.9; X_KNOB = X_LINK - 0.1 - T_KNOB
X_SH = X_KNOB + 1.0; L_SH = (XEO - 0.3) - X_SH
X_CAR = X_LINK + 0.2; X_SHOULDER = X_P1 + L_PIN + 0.15; L_CAR = (XEO - 0.3) - X_CAR
FLOOR_R = 15.315; R_ROLL = 5.25
XH = XEO - 4.75; ZH = 23.2
# shell section (device y, z)
SO = [(-21.4, -26.7), (30.6, -26.7), (30.6, 21.4), (-8.86, 21.4), (-21.4, 8.86)]
SI = [(-18.4, -23.7), (27.6, -23.7), (27.6, 18.4), (-7.62, 18.4), (-18.4, 7.62)]
X_ROOF = X_WH + 3.1; Z_BAY = 12.5
B1 = (-15.56, -15.56); B2 = (23.9, 7.5)             # end plate screws
def frame_ax(name, x): return "  frame %s = place(origin: [%.3f mm, 0, 0], z: [1, 0, 0], x: [0, 0, 1])\n" % (name, x)
PRINT = '  material "PETG"\n  color "%s"\n  made by print(walls: %d, infill: %d)\n  or made by print(process: "SLS"), material "PA12"\n'

# ------------------------------------------------------------ knob guard (ring on the left wall around the link plate)
R_LINK0, R_LINK1 = 14.0, 9.5                       # link plate end radii: drum shaft end, pinion shaft end
G_CL, G_CL1, G_WALL, G_H = 0.35, 0.45, 2.4, 6.3     # running gap to the plate (more at the pinion end, for the screw's ends), ring wall, ring height
G_SIN = (R_LINK0 - R_LINK1) / C; G_COS = math.sqrt(1 - G_SIN ** 2); G_ANG = math.degrees(math.asin(G_SIN))
TAB_U, TAB_L, TAB_T, TAB_H = 14.0, 7.0, 2.2, 7.5
V_LSCREW = -7.55                                    # link screw seat: 1.5 mm inside the plate's edge, so head and tip both clear the guard ring
TAB_V = ((R_LINK0 + G_CL + G_WALL / 2) - TAB_U * G_SIN) / G_COS
def dev(u, v): return (u * UY - v * UZ, u * UZ + v * UY)          # plate (u, v) to device (y, z)
def plate_uv(y, z): return (y * UY + z * UZ, -y * UZ + z * UY)
# the left wall's outline drawn in by 0.6 mm (half its bevel), in the ring's own axes (u, -v)
WALL_FLAT = [(-20.8, -26.1), (30.0, -26.1), (30.0, 20.8), (-8.611, 20.8), (-20.8, 8.611)]
WALL_FLAT_G = [(plate_uv(y, z)[0], -plate_uv(y, z)[1]) for (y, z) in WALL_FLAT]
def slot_turn(sign):                                              # device angle of a tab's long side
    du, dv = G_COS, -sign * G_SIN
    dy, dz = dev(du, dv)
    return math.degrees(math.atan2(dz, dy))

# ------------------------------------------------------------ count-up arrow on the roof and name label on the back wall
# Count-up direction, from the gears: digit d sits at (45 - 36 d) deg from up toward the front, so the drums count up turning top-toward-front
# (positive about +X). Wheel -> pinion -> tenths drum is two outside meshes, so the wheel turns the same way. The line lies on top of the wheel,
# so it runs back-to-front through the counter, which means the counter itself travels toward its back (+Y). The arrow points to +Y.
ARROW_X, ARROW_Y, ARROW_H = -15.0, 9.0, 0.8
ARROW = [(-3, -14), (3, -14), (3, 3), (7.5, 3), (0, 14), (-7.5, 3), (-3, 3)]
ARROW_C = [1.2, 1.2, 0, 1.2, 2, 1.2, 0]
LABEL_X = -3.1; LABEL_H1, LABEL_H2 = 5.0, 4.5; LABEL_Z = (-1.5, -10.5, -19.0)   # all three lines sit below the lanyard hole, which comes out of the back wall at z 6..14
# ============================================================ body
w("body.part", HEAD + '''part "Body" {
''' + PRINT % ("#1f6f8b", 4, 30) + '''
  param wall = 3 mm "Shell wall"

  // Rounded shell with a solid left wall; it prints standing on that wall
  sketch shell_plan on yz(%(xw0).3f mm) { outline = %(so)s }
  shell = extrude(shell_plan, %(len).3f mm)
  // why: a bevel on the bed edge hides the first layer's flare and leaves no sharp rim for line to catch
  left_rim = chamfer(edges(shell.start, shell.sides), 1.2 mm)
  sketch cavity_plan on yz(%(xe).3f mm) { inner = %(si)s }
  cavity = cut(cavity_plan, depth: %(cav).3f mm)
  // why: the solid corner carries the lanyard hole clear of the drums
  sketch lanyard_plan on yz(%(xin).3f mm) { block = polygon([[27.8 mm, 18.6 mm], [27.8 mm, 5.3 mm], [14.5 mm, 18.6 mm]]) }
  lanyard_block = extrude(lanyard_plan, 12 mm)
  // why: two corner ribs take the end plate's M3 screws and trap their nuts
  sketch rib_plan on yz(%(xin).3f mm) {
    front = polygon([[-18.6 mm, -8.27 mm], [-18.6 mm, -23.9 mm], [-2.97 mm, -23.9 mm]])
    back = rect(7.1 mm, 10.3 mm, center: [24.35 mm, 7.35 mm])
    outline = front + back
  }
  screw_ribs = extrude(rib_plan, %(cav).3f mm)
  // why: the left pinion stops here, which ends the pull at %(stroke).1f mm
  sketch pad_plan on yz(%(xin).3f mm) { pad = circle(r: 8 mm, center: %(pc)s) }
  pull_stop = extrude(pad_plan, 1.1 mm)
  // why: the tens drum's neck runs in this recess, so the drum needs no bearing land at its open end
  sketch neck_plan on yz(%(xin).3f mm) { seat = circle(r: 13.4 mm) }
  neck_seat = cut(neck_plan, depth: 2.6 mm)
  sketch lug_room_plan on yz(%(xin).3f mm) { room = circle(r: %(rp).2f mm) }
  lug_room = cut(lug_room_plan, depth: 5.7 mm)
  // why: the knob's lug turns a quarter turn between the two ends of this block; at one end it lines up with the keyhole and can be pulled
  sketch stop_plan on yz(%(xlip).3f mm) { block = %(stopsec)s & circle(r: 9.9 mm) }
  // why: it ends 2.5 mm short of the drum, because the tens peg sweeps through there during the reset turn
  turn_stop = extrude(stop_plan, 3.2 mm)
  frame shaft_way = place(origin: [%(xw0).3f mm, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
  shaft_hole = hole(shaft_way, at: [0, 0], d: %(bore).2f mm, depth: 8.1 mm)
  // why: pegs and lug go through this keyhole only with the knob's arrow straight up
  sketch key_plan on yz(%(xlip).3f mm) { slot = %(keysec)s & circle(r: %(rp).2f mm) }
  keyhole = cut(key_plan, depth: 2.3 mm)
  frame tube_way = place(origin: [%(xw0).3f mm, %(py).4f mm, %(pz).4f mm], z: [-1, 0, 0], x: [0, 1, 0])
  tube_hole = hole(tube_way, at: [0, 0], d: 10.2 mm, depth: 9.5 mm)

  // why: the line drops onto the wheel through this open bay; the walls stay below the line
  sketch bay_plan on xz { open = polygon([[%(xroof).3f mm, %(zbay).2f mm], [70 mm, %(zbay).2f mm], [70 mm, 40 mm], [%(xroof2).3f mm, 40 mm], [%(xroof2).3f mm, 21.4 mm], [%(xroof).3f mm, 19 mm]], corner: [3 mm, 0, 0, 0, 0, 0]) }
  line_bay = cut(bay_plan)
  // why: bevelled rims around the bay and the window leave no sharp corner for a loose line to catch on
  bay_rim = chamfer(edges(line_bay.walls, shell.sides), 1 mm)
  // One slanted window for the three digits
  frame win = place(origin: [-10 mm, -15.132 mm, 15.132 mm], z: [0, -0.70711, 0.70711], x: [1, 0, 0])
  sketch window_plan on win { opening = rect(48 mm, 9.6 mm, corner: 2 mm) }
  window = cut(window_plan, depth: 6 mm)
  window_rim = chamfer(edges(window.walls, shell.sides), 0.8 mm)
  decimal_point = hole(win, at: [%(dot).3f mm, -6.3 mm], d: 2.2 mm, depth: 0.8 mm)
  frame lanyard_way = place(origin: [-28 mm, 19.1 mm, 21.4 mm], z: [0, -0.70711, 0.70711])
  lanyard_hole = hole(lanyard_way, at: [0, 0], d: 5.5 mm)
  // Screw holes and nut slots for the end plate
  frame end_face = place(origin: [%(xe).3f mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  plate_screws = hole(end_face, at: [%(b1)s, %(b2)s], d: 3.4 mm, depth: 13 mm)
  sketch nut_plan on yz(%(xnut).3f mm) {
    front = rect(7.8 mm, 5.8 mm, center: [-15.13 mm, -15.13 mm], turn: 45 deg)
    back = rect(6.5 mm, 5.8 mm, center: [23.95 mm, 7.5 mm])
  }
  nut_slots = cut(nut_plan, depth: 2.8 mm)
  // why: the knob guard's two tabs push into these slots; they miss every recess inside the wall
  sketch guard_slot_plan on yz(%(xin).3f mm) {
    back = rect(%(gsl).2f mm, %(gsw).2f mm, center: %(gs1)s, turn: %(ga1).3f deg)
    front = rect(%(gsl).2f mm, %(gsw).2f mm, center: %(gs2)s, turn: %(ga2).3f deg)
  }
  guard_slots = cut(guard_slot_plan, depth: %(wallt).2f mm)
  // why: the reading counts up when the counter moves along the line the way this arrow points, toward the back, away from the window; its 45 degree flanks print on the upright roof with no supports and give a loose line nothing to hook on
  frame roof_face = place(origin: [%(arx).2f mm, %(ary).2f mm, 21.4 mm], z: [0, 0, 1], x: [1, 0, 0])
  sketch arrow_plan on roof_face { arrow = %(arrow)s }
  count_up_arrow = extrude(arrow_plan, %(arh).2f mm, draft: 45 deg)
  // why: the name is sunk into the back wall, not raised, so it cannot wear off or catch line, and it needs no supports
  frame back_face = place(origin: [%(lbx).2f mm, 30.6 mm, 0], z: [0, 1, 0], x: [-1, 0, 0])
  sketch label_plan on back_face {
    name = text("Cave Line Counter", height: %(lh1).1f mm, font: bold, at: [0, %(lz1).2f mm], align: center)
    maker = text("by Andrey Manolov", height: %(lh2).1f mm, font: bold, at: [0, %(lz2).2f mm], align: center)
    site = text("www.manolov.tech", height: %(lh2).1f mm, font: bold, at: [0, %(lz3).2f mm], align: center)
  }
  name_label = cut(label_plan, depth: 0.6 mm)

  frame origin0 = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
%(axes)s  frame ax_link = place(origin: [%(xlink).3f mm, 0, 0], z: [1, 0, 0], x: [0, %(uy).5f, %(uz).5f])
  frame ax_guard = place(origin: [%(xw0).3f mm, 0, 0], z: [-1, 0, 0], x: [0, %(uy).5f, %(uz).5f])
  frame nut_1 = place(origin: [%(xnut2).3f mm, %(b1y).3f mm, %(b1z).3f mm], z: [1, 0, 0], x: [0, 0.70711, 0.70711])
  frame nut_2 = place(origin: [%(xnut2).3f mm, %(b2y).3f mm, %(b2z).3f mm], z: [1, 0, 0], x: [0, 1, 0])
  frame print_bed = place(origin: [%(xw0).3f mm, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
}
''' % dict(xw0=XW0, len=XE - XW0, xe=XE, cav=XE - XIN, xin=XIN, xlip=XLIP, so=poly(SO, [6, 6, 6, 4, 4]), si=poly(SI, [3, 3, 3, 2, 2]),
           pc=pt(PIN_Y, PIN_Z), py=PIN_Y, pz=PIN_Z, stroke=STROKE, rp=R_POCKET, bore=BORE,
           stopsec=dsector(HOME + 113, HOME + 338.7, 14), keysec=dsector(HOME - 21.3, HOME + 21.3, 14),
           xroof=X_ROOF, xroof2=X_ROOF - 2.4, zbay=Z_BAY, dot=(X_MET + L_DRUM + 0.25) + 10, b1=pt(*B1), b2=pt(*B2), xnut=XE - 3.6, xnut2=XE - 6.3,
           b1y=B1[0], b1z=B1[1], b2y=B2[0], b2z=B2[1], xlink=X_LINK, uy=UY, uz=UZ,
           arx=ARROW_X, ary=ARROW_Y, arh=ARROW_H, arrow=poly(ARROW, ARROW_C), lbx=LABEL_X, lh1=LABEL_H1, lh2=LABEL_H2, lz1=LABEL_Z[0], lz2=LABEL_Z[1], lz3=LABEL_Z[2],
           gsl=TAB_L + 0.6, gsw=TAB_T + 0.2, gs1=pt(*dev(TAB_U, TAB_V)), ga1=slot_turn(1), gs2=pt(*dev(TAB_U, -TAB_V)), ga2=slot_turn(-1), wallt=XIN - XW0,
           axes=frame_ax("ax_tens", X_TENS) + frame_ax("ax_metres", X_MET) + frame_ax("ax_tenths", X_TEN) + frame_ax("ax_wheel", X_WH)))

# ============================================================ end plate
Z_TOP = ZH + 4.75                                   # crest of the hinge ridge
Z_GAP = ZH - 4.75 - 0.45                            # slab top under the flap's barrel
Z_GUS = 15.0                                        # where the ear gussets meet the slab; the wheel flange passes 1 mm under them
EPO = [(-21.4, -26.7), (30.6, -26.7), (30.6, 13.0), (18.8, Z_TOP), (14.3, Z_TOP), (14.3, Z_GAP), (-10.3, Z_GAP), (-10.3, Z_TOP), (-14.8, Z_TOP), (-14.8, 15.46), (-21.4, 8.86)]
EPC = [6, 6, 2, 0, 0, 0.4, 0.4, 0, 1, 1, 4]
FLANK = XH + ZH + 4.75 * math.sqrt(2)               # the 45 degree flank is the line x + z = FLANK
def crown_keep():
    q = 4.75 / math.sqrt(2)
    return "circle(r: 4.75 mm, center: %s) + %s" % (pt(XH, ZH), poly([(XH, ZH - 1), (XEO + 1, ZH - 1), (XEO + 1, FLANK - XEO - 1), (XH + q, ZH + q), (XH, ZH + q)]))
def nose(name, yplane):
    return ('''  sketch nose_plan_%(n)s on xz(%(yp).2f mm) {
    round = (circle(r: 4.75 mm, center: %(c)s) + rect(4.9 mm, 4.75 mm, center: [%(xn).3f mm, %(zn).3f mm])) & rect(8 mm, 20 mm, center: [%(xk).3f mm, %(zh).2f mm])
    gusset = %(g)s
    outline = round + gusset
  }
  nose_%(n)s = extrude(nose_plan_%(n)s, 4.5 mm)
''' % dict(n=name, yp=yplane, c=pt(XH, ZH), xn=XH - 4.75 + 2.45, zn=ZH - 2.375, xk=XE + 0.15 - 4.0, zh=ZH,
           g=poly([(XH - 4.75, ZH - 4.75), (XE, Z_GUS), (XE + 0.15, Z_GUS), (XE + 0.15, ZH - 4.6), (XH - 4.75, ZH - 4.6)])))
w("end_plate.part", HEAD + '''part "End plate" {
''' + PRINT % ("#1f6f8b", 4, 40) + '''
  // why: the outline carries both hinge ears and a ramp behind them, so line sliding forward along the right edge rides up over the hinge instead of stopping against it
  sketch slab_plan on yz(%(xe).3f mm) { outline = %(epo)s }
  slab = extrude(slab_plan, 5 mm)
  right_rim = chamfer(edges(slab.end, slab.sides), 1.2 mm)
  // why: rounds the top of the ears and the ramp to the hinge's own radius, with a 45 degree flank that prints from the bed without supports
  sketch crown_plan on xz(14.80 mm) { waste = rect(8 mm, 6 mm, center: [%(xcw).3f mm, %(zcw).3f mm]) - (%(keep)s) }
  crown = cut(crown_plan)
  // why: this boss keeps hold of the drum shaft's end while the knob is pulled out
  sketch journal_plan on yz(%(xe).3f mm) { boss = circle(r: 8.5 mm) }
  shaft_boss = extrude(journal_plan, 5 mm, down: true)
  // why: long guide for the pinion shaft, which slides %(stroke).1f mm; cut back where the wheel passes
  sketch guide_plan on yz(%(xe).3f mm) { boss = circle(r: 7 mm, center: %(pc)s) - circle(r: 17.9 mm) }
  shaft_guide = extrude(guide_plan, 7.75 mm, down: true)
  // why: the ears reach inward over the bay to carry the flap; a sloping gusset under each one leaves no ledge for line to hook under
%(noses)s  // why: the two ear faces that look outward get a bevel; the faces beside the flap stay square so the 0.3 mm gap stays even
  front_nose_rim = chamfer(edges(near: [33 mm, -14.8 mm, %(zarc).3f mm]) + edges(near: [31.25 mm, -14.8 mm, 21 mm]) + edges(near: [33.5 mm, -14.8 mm, %(zgus).3f mm]), 0.6 mm)
  back_nose_rim = chamfer(edges(near: [33 mm, 18.8 mm, %(zarc).3f mm]) + edges(near: [31.25 mm, 18.8 mm, 21 mm]) + edges(near: [33.5 mm, 18.8 mm, %(zgus).3f mm]), 0.6 mm)
  frame hinge_way = place(origin: [%(xh).3f mm, -15.5 mm, %(zh).2f mm], z: [0, -1, 0])
  hinge_hole = hole(hinge_way, at: [0, 0], d: 5.2 mm, depth: 34.3 mm)
  // why: a 2.5 mm rod through this small hole pushes the hinge pin back out
  knock_out_hole = hole(hinge_way, at: [0, 0], d: 2.6 mm)
  drum_shaft_hole = hole(slab.end, at: [0, 0], d: %(bore).2f mm)
  pinion_shaft_hole = hole(slab.end, at: %(pc)s, d: 9.9 mm)
  screw_holes = hole(slab.end, at: [%(b1)s, %(b2)s], d: 3.4 mm, countersink_d: 6.4 mm)

  frame origin0 = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame hinge = place(origin: [%(xh).3f mm, 0, %(zh).2f mm], z: [0, 1, 0], x: [1, 0, 0])
  frame hinge_pin_seat = place(origin: [%(xh).3f mm, -14.8 mm, %(zh).2f mm], z: [0, 1, 0], x: [1, 0, 0])
  frame screw_1 = place(origin: [%(xeo).3f mm, %(b1y).3f mm, %(b1z).3f mm], z: [1, 0, 0], x: [0, 1, 0])
  frame screw_2 = place(origin: [%(xeo).3f mm, %(b2y).3f mm, %(b2z).3f mm], z: [1, 0, 0], x: [0, 1, 0])
  frame print_bed = place(origin: [%(xeo).3f mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
''' % dict(xe=XE, xeo=XEO, epo=poly(EPO, EPC), stroke=STROKE, pc=pt(PIN_Y, PIN_Z), noses=nose("back", -18.8) + nose("front", 10.3),
           keep=crown_keep(), xcw=XEO - 3.0, zcw=ZH + 3.0, zarc=ZH + math.sqrt(4.75 ** 2 - 9), zgus=(ZH - 4.75) - (33.5 - 31.25) * ((ZH - 4.75) - Z_GUS) / 4.5,
           xh=XH, zh=ZH, bore=BORE, b1=pt(*B1), b2=pt(*B2), b1y=B1[0], b1z=B1[1], b2y=B2[0], b2z=B2[1]))

# ============================================================ drums
def teeth_shape():
    return "turn(%s, %.1f deg) & circle(r: %.2f mm) & %s" % (G20, A_T1, TIP_CARRY, sector(A_T2 - 9, A_T1 + 9))
def carry(z0):
    return '''  // why: two teeth turn the next pinion a quarter turn, once per turn of this part
  sketch seg_plan on xy(%(z0).2f mm) {
    core = circle(r: %(root).2f mm)
    teeth = %(teeth)s
    outline = core + teeth
  }
  carry_teeth = extrude(seg_plan, %(wt).2f mm)
  // why: the pinion's long teeth ride on this ring, which holds the next drum still between carries
  sketch lock_plan on xy(%(z1).2f mm) {
    rim = circle(r: %(rlock).2f mm) - %(notch)s
    core = circle(r: %(root).2f mm)
    teeth = %(teeth)s
    outline = rim + core + teeth
  }
  lock_ring = extrude(lock_plan, %(wl).2f mm)
  // why: bevels steer the pinion's teeth back in when the knob is pushed home
  ring_lead = chamfer(edges(lock_ring.start, lock_ring.sides), 0.4 mm)
  tooth_lead = chamfer(edges(carry_teeth.start, carry_teeth.sides), 0.4 mm)
''' % dict(z0=z0, z1=z0 + W_T, wt=W_T, wl=W_L, root=ROOT, rlock=RLOCK, teeth=teeth_shape(), notch=sector(A_T2, A_T1))
def digits(zc):
    out = []
    for d in range(10):
        a = (TH_W - 36 * d) % 360
        rel = a - 270
        while rel <= -180: rel += 360
        while rel > 180: rel -= 360
        out.append('    d%d = move(turn(text("%d", height: 7 mm, font: bold, at: [0, -3.5 mm], align: center), 90 deg), by: [%.3f mm, %.3f mm])' % (d, d, ROOT * rad(rel), zc))
    return "\n".join(out)
def fin(z_lo, z_full, z_apex):
    wf = 10.9 * math.tan(rad(FIN_H))
    return '''  // why: the reset peg slides in beside this rib and carries the drum round to 0; its point prints with no supports and steers a drum that stopped mid-step
  frame fin_base = place(origin: [%(ox).4f mm, %(oy).4f mm, 0], z: [%(zx).5f, %(zy).5f, 0], x: [0, 0, 1])
  sketch fin_plan on fin_base { rib = polygon([[%(a).3f mm, %(wn).4f mm], [%(b).3f mm, %(wn).4f mm], [%(c).3f mm, 0], [%(b).3f mm, %(wp).4f mm], [%(a).3f mm, %(wp).4f mm]]) }
  reset_rib = extrude(fin_plan, %(h).2f mm, draft: %(dr).1f deg)
''' % dict(ox=10.9 * math.cos(rad(FIN_A)), oy=10.9 * math.sin(rad(FIN_A)), zx=-math.cos(rad(FIN_A)), zy=-math.sin(rad(FIN_A)),
           a=z_lo, b=z_full, c=z_apex, wn=-wf, wp=wf, h=10.9 - R_FIN_TIP, dr=FIN_H)
KEY = "%s & circle(r: %.2f mm) + turn(rect(7.5 mm, 5.2 mm, center: [3.75 mm, 0]), %.1f deg)" % (sector(FIN_A + 180 - 14, FIN_A + 180 + 14), R_POCKET, FIN_A + 180)
w("drum.part", HEAD + '''part "Number drum" {
''' + PRINT % ("#f4f1e8", 4, 40) + '''
%(carry)s  // why: the 45 degree cone lets the lock ring print over the barrel with no supports
  sketch cone_plan on xz { half = polygon([[0, 5.3 mm], [14 mm, 5.3 mm], [14 mm, 5.5 mm], [%(rlock).2f mm, 5.5 mm], [14 mm, 8.9 mm], [0, 8.9 mm]]) }
  cone = revolve(cone_plan, axis: y)
  sketch barrel_plan on xy(8.7 mm) { rim_outer = circle(r: 14 mm) }
  barrel = extrude(barrel_plan, 6.8 mm)
  // Twenty teeth driven by the pinion on the right
  sketch gear_plan on xy(15.3 mm) { teeth = turn(%(g20)s, %(hub).1f deg) & circle(r: %(tip).2f mm) }
  drum_gear = extrude(gear_plan, %(wg).2f mm)
  // why: bearing lands at both ends, and a free ring-shaped pocket between them where the reset peg rests
  sketch bore_plan on xz { half = polygon([[0, -1 mm], [6.35 mm, -1 mm], [6.35 mm, 2.5 mm], [%(rp).2f mm, 6.55 mm], [%(rp).2f mm, 17.4 mm], [6.35 mm, 17.4 mm], [6.35 mm, 21 mm], [0, 21 mm]]) }
  bore = cut(bore_plan, axis: y)
%(fin)s  // why: the shaft's pegs, with their wider feet, pass the lands through this keyway when the drum slides on
  sketch key_plan on xy { key = %(key)s }
  keyway = cut(key_plan)
  sketch digit_plan on xz {
%(digits)s
  }
  numerals = cut(digit_plan, depth: 0.6 mm, wrap: barrel.side(rim_outer.rim))

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, %(len).2f mm], z: [0, 0, 1], x: [1, 0, 0])
}
''' % dict(carry=carry(0), rlock=RLOCK, g20=G20, hub=HUB0 - LAG, tip=TIP, wg=W_G, rp=R_POCKET, fin=fin(5.0, 10.6, 11.8), key=KEY, digits=digits(12.1), len=L_DRUM))

w("drum_tens.part", HEAD + '''part "Tens drum" {
''' + PRINT % ("#f4f1e8", 4, 40) + '''
  // why: the neck runs in the left wall, so the pocket can stay open at this end
  sketch neck_plan on xy { neck = circle(r: 13 mm) }
  neck = extrude(neck_plan, 2.5 mm)
  sketch barrel_plan on xy(2.3 mm) { rim_outer = circle(r: 14 mm) }
  barrel = extrude(barrel_plan, 6.8 mm)
  sketch gear_plan on xy(8.9 mm) { teeth = turn(%(g20)s, %(hub).1f deg) & circle(r: %(tip).2f mm) }
  drum_gear = extrude(gear_plan, %(wg).2f mm)
  sketch bore_plan on xz { half = polygon([[0, -1 mm], [%(rp).2f mm, -1 mm], [%(rp).2f mm, 11 mm], [6.35 mm, 11 mm], [6.35 mm, 15 mm], [0, 15 mm]]) }
  bore = cut(bore_plan, axis: y)
%(fin)s  sketch key_plan on xy { key = %(key)s }
  keyway = cut(key_plan)
  sketch digit_plan on xz {
%(digits)s
  }
  numerals = cut(digit_plan, depth: 0.6 mm, wrap: barrel.side(rim_outer.rim))

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, %(len).2f mm], z: [0, 0, 1], x: [1, 0, 0])
}
''' % dict(g20=G20, hub=HUB0 - LAG, tip=TIP, wg=W_G, rp=R_POCKET, fin=fin(0.45, 4.2, 5.4), key=KEY, digits=digits(5.6), len=L_TENS))

# ============================================================ pinion and spacer
w("pinion.part", HEAD + '''part "Transfer pinion" {
''' + PRINT % ("#f2c230", 4, 100) + '''
  // Eight teeth mesh with the drum gear and the two carry teeth
  sketch full_plan on xy { teeth = %(g8)s & circle(r: %(ptip).2f mm) }
  full_teeth = extrude(full_plan, 7.85 mm)
  // why: only every other tooth is long; two of them straddle the lock ring and hold the drum still
  sketch long_plan on xy(7.85 mm) {
    long_teeth = %(g8)s & circle(r: %(ptip).2f mm) & spin(%(sec)s, count: 4)
    core = circle(r: 5.2 mm)
    outline = long_teeth + core
  }
  lock_teeth = extrude(long_plan, 2.35 mm)
  // why: bevels steer the long teeth back onto the lock ring when the knob is pushed home
  tooth_lead = chamfer(edges(lock_teeth.end, lock_teeth.sides), 0.4 mm)
  sketch bore_plan on xy { bore = circle(d: %(pbore).2f mm) }
  shaft_bore = cut(bore_plan)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(full_teeth.start, at: [0, 0])
}
''' % dict(g8=G8, ptip=P_TIP, sec=sector(-22.5, 22.5, 12.0), pbore=PBORE))
L_SPACER = (X_P2 - (X_P3 + L_PIN)) - 0.1
w("spacer.part", HEAD + '''part "Pinion spacer" {
''' + PRINT % ("#c9ced6", 3, 100) + '''
  // why: keeps the three pinions one drum apart, so they all slide together
  sketch ring_plan on xy { ring = circle(d: 9.5 mm) - circle(d: %(pbore).2f mm) }
  tube = extrude(ring_plan, %(len).2f mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(tube.start, at: [0, 0])
}
''' % dict(pbore=PBORE, len=L_SPACER))

# ============================================================ line wheel
w("wheel.part", HEAD + '''part "Line wheel" {
''' + PRINT % ("#e07a3f", 4, 60) + '''
  param floor_r = %(floor).3f mm in 14.665..15.6 mm "Groove radius at the rib tops"

%(carry)s  // why: one turn pays out 100 mm of a 2 mm line pinched to 1.2 mm, whose middle runs 0.6 mm above the ribs; each 0.16 mm on floor_r is 1 percent
  sketch groove_plan on xz {
    half = polygon([[0, 5.3 mm], [14 mm, 5.3 mm], [14 mm, 5.5 mm], [%(rlock).2f mm, 5.5 mm], [floor_r - 0.6 mm, 8.185 mm], [floor_r - 0.6 mm, 10.385 mm], [%(rlock).2f mm, 28.385 mm - floor_r], [%(rlock).2f mm, %(len).2f mm], [0, %(len).2f mm]])
  }
  groove = revolve(groove_plan, axis: y)
  // why: ribs across the flat floor bite the line
  sketch rib_plan on xy(7.4 mm) { ribs = spin(rect(1.3 mm, 1.2 mm, center: [0, floor_r - 0.6 mm]), count: 20) }
  floor_ribs = extrude(rib_plan, 3.6 mm)
  // why: the wheel runs on the shaft, whose small radius keeps drag low; the recess clears the end plate's boss, and its cone prints with no supports
  sketch bore_plan on xz { half = polygon([[0, -1 mm], [6.35 mm, -1 mm], [6.35 mm, 8.85 mm], [9.1 mm, 11.6 mm], [9.1 mm, 18 mm], [0, 18 mm]]) }
  bore = cut(bore_plan, axis: y)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, %(len).2f mm], z: [0, 0, 1], x: [1, 0, 0])
}
''' % dict(floor=FLOOR_R, carry=carry(0), rlock=RLOCK, len=L_WHEEL))

# ============================================================ reset shaft
def peg(n, z0):
    wp = R_PEG * math.tan(rad(PEG_H))
    return '''  sketch peg_plan_%(n)s on peg_tip { wedge = polygon([[%(b).3f mm, %(wn).4f mm], [%(z1).3f mm, %(wn).4f mm], [%(z1).3f mm, %(wp).4f mm], [%(b).3f mm, %(wp).4f mm], [%(z0).3f mm, 0]]) }
  peg_%(n)s = extrude(peg_plan_%(n)s, 4.4 mm, draft: %(dr).1f deg)
  sketch foot_plan_%(n)s on xy(%(b).3f mm) { foot = rect(2.2 mm, 4.4 mm, center: [5.8 mm, 0]) }
  peg_foot_%(n)s = extrude(foot_plan_%(n)s, %(fl).3f mm)
''' % dict(n=n, z0=z0, b=z0 + 1.9, z1=z0 + 4.6, wn=-wp, wp=wp, dr=PEG_H, fl=2.7)
ZS = lambda x: x - X_SH
D_CUT = "rect(15.1 mm, 24 mm, center: [2.45 mm, 0])"      # leaves the print flat 5.1 mm below the axis
Z_KNOB_MID = ZS(X_KNOB + T_KNOB / 2)
w("reset_shaft.part", HEAD + '''part "Reset shaft" {
''' + PRINT % ("#c9ced6", 6, 100) + '''
  // why: one flat lets it print lying down, pegs up, with its layers running along the shaft
  sketch shaft_plan on xy { round = circle(d: %(d).2f mm) & %(dcut)s }
  shaft = extrude(shaft_plan, %(len).3f mm)
  // why: this collar sits in the link plate and pulls the pinions out with the knob
  sketch collar_plan on xy(%(zc).3f mm) { disc = circle(r: 8.5 mm) & %(dcut)s }
  collar = extrude(collar_plan, 2.4 mm)
  // why: the lug sits behind the wall's keyhole lip, so the knob can't be pulled until it is turned to the keyhole
  sketch lug_plan on xy(%(zl).3f mm) { lug = %(lugsec)s & circle(r: 10 mm) }
  seat_lug = extrude(lug_plan, 2.9 mm)
  // why: one thick peg per drum; pointed toward the pull so it steers past a rib it meets end-on
  frame peg_tip = place(origin: [%(rpeg).2f mm, 0, 0], z: [-1, 0, 0], x: [0, 0, 1])
%(pegs)s  // why: the knob's screw lies in this notch and keeps the knob on
  frame notch_way = place(origin: [6 mm, -12 mm, %(zk).3f mm], z: [0, -1, 0])
  knob_notch = hole(notch_way, at: [0, 0], d: 3.5 mm)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame knob_seat = place(origin: [0, 0, -1 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [-5.1 mm, 0, %(mid).2f mm], z: [-1, 0, 0], x: [0, 0, 1])
}
''' % dict(d=SH_D, dcut=D_CUT, len=L_SH, zc=ZS(XW0 - 2.5), zl=ZS(XLIP + 0.3), lugsec=sector(HOME - 20, HOME + 20, 12), rpeg=R_PEG,
           pegs=peg("tens", ZS(X_TENS + L_TENS - 2.9 - 4.6)) + peg("metres", ZS(X_MET + L_DRUM - 2.9 - 4.6)) + peg("tenths", ZS(X_TEN + L_DRUM - 2.9 - 4.6)),
           zk=Z_KNOB_MID, mid=L_SH / 2))

# ============================================================ knob
w("knob.part", HEAD + '''part "Reset knob" {
''' + PRINT % ("#e07a3f", 4, 40) + '''
  // why: eight deep scallops give a gloved hand something to turn and pull
  sketch knob_plan on xy { outline = circle(r: 15 mm) - spin(circle(r: 3.4 mm, center: %(sc)s), count: 8) }
  grip = extrude(knob_plan, %(t).2f mm)
  rim = chamfer(edges(grip.start, grip.sides), 1 mm)
  inner_rim = chamfer(edges(grip.end, grip.sides), 0.4 mm)
  // why: the bore's flat takes the turning force from the shaft's flat
  sketch bore_plan on xy(%(t).2f mm) { socket = circle(d: 12.3 mm) & rect(15.3 mm, 24 mm, center: [2.5 mm, 0]) }
  socket = cut(bore_plan, depth: %(bd).2f mm)
  // why: one M3 screw crosses the shaft's notch and holds the knob on
  sketch way_plan on xy(%(zm).3f mm) { profile = polygon([[6 mm, -16 mm], [9.2 mm, -16 mm], [9.2 mm, -8 mm], [7.7 mm, -6.5 mm], [7.7 mm, 9 mm], [6 mm, 9 mm]]) }
  screw_way = cut(way_plan, axis: y, at: 6 mm)
  sketch nut_plan on xy(%(t).2f mm) { slot = rect(5.8 mm, 2.7 mm, center: [6 mm, 6.9 mm]) }
  nut_slot = cut(nut_plan, depth: %(nd).2f mm)
  // why: the knob pulls out only with this arrow straight up; from there one clockwise turn zeroes the drums
  sketch mark_plan on xy(0.6 mm) { arrow = polygon([[13.6 mm, 0], [9 mm, -2.8 mm], [9 mm, 2.8 mm]]) }
  home_arrow = cut(mark_plan, depth: 0.6 mm)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_seat = place(origin: [6 mm, -8 mm, %(zm).3f mm], z: [0, -1, 0], x: [1, 0, 0])
  frame nut_seat = place(origin: [6 mm, 5.7 mm, %(zm).3f mm], z: [0, 1, 0], x: [0, 0, 1])
  frame print_bed = place(grip.start, at: [0, 0])
}
''' % dict(sc=P(16.6, 22.5), t=T_KNOB, bd=T_KNOB - 1.0, zm=T_KNOB / 2, nd=T_KNOB / 2 + 3.4))

# ============================================================ link plate
w("link_plate.part", HEAD + '''part "Link plate" {
''' + PRINT % ("#e07a3f", 4, 60) + '''
  // why: joins the two shafts outside the left wall, so pulling the knob slides the pinions out of the carry teeth
  // why: the round end is nearly as wide as the knob, so pulling the knob opens no ledge under its rim
  sketch link_plan on xy { outline = slot(from: [0, 0], to: [%(c).2f mm, 0], width: %(w0).2f mm, end_width: %(w1).2f mm) }
  link = extrude(link_plan, %(t).2f mm)
  // why: this tube reaches through the wall and pushes the pinions back into mesh
  sketch tube_plan on xy(%(t).2f mm) { tube = circle(d: 9.5 mm, center: [%(c).2f mm, 0]) }
  push_tube = extrude(tube_plan, %(tl).3f mm)
  drum_shaft_hole = hole(link.start, at: [0, 0], d: %(bore).2f mm)
  sketch collar_plan on xy(%(t).2f mm) { seat = circle(r: 8.9 mm) }
  collar_seat = cut(collar_plan, depth: 2.6 mm)
  frame pin_way = place(origin: [%(c).2f mm, 0, -1 mm], z: [0, 0, -1])
  pinion_shaft_hole = hole(pin_way, at: [0, 0], d: 6.4 mm)
  // why: one M3 screw lies across a notch in the pinion shaft and locks plate and shaft together
  sketch way_plan on xy(%(zm).3f mm) { profile = polygon([[%(cx).2f mm, -12 mm], [%(cx2).2f mm, -12 mm], [%(cx2).2f mm, %(vs).2f mm], [%(cx1).2f mm, %(vs1).2f mm], [%(cx1).2f mm, 9.6 mm], [%(cx).2f mm, 9.6 mm]]) }
  screw_way = cut(way_plan, axis: y, at: %(cx).2f mm)
  // why: the screw head sits in this notch, inside the plate's outline, so it clears the guard ring as the plate slides
  sketch head_plan on xy { notch = rect(6.4 mm, 4 mm, center: [%(cx).2f mm, %(vn).2f mm]) }
  head_notch = cut(head_plan)
  sketch nut_plan on xy { slot = rect(5.8 mm, 2.7 mm, center: [%(cx).2f mm, 4.85 mm]) }
  nut_slot = cut(nut_plan)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame shaft_seat = place(origin: [0, 0, %(zs).3f mm], z: [0, 0, 1], x: [%(sx).5f, %(sy).5f, 0])
  frame carrier_seat = place(origin: [%(c).2f mm, 0, 0.2 mm], z: [0, 0, 1], x: [0, -1, 0])
  frame screw_seat = place(origin: [%(cx).2f mm, %(vs).2f mm, %(zm).3f mm], z: [0, -1, 0], x: [1, 0, 0])
  frame nut_seat = place(origin: [%(cx).2f mm, 3.65 mm, %(zm).3f mm], z: [0, 1, 0], x: [0, 0, 1])
  frame print_bed = place(link.start, at: [0, 0])
}
''' % dict(c=C, t=T_LINK, tl=(X_P3 - 0.1) - XW0, bore=BORE, cx=C + 2.9, cx1=C + 2.9 + 1.7, cx2=C + 2.9 + 3.05, zm=T_LINK / 2, zs=X_SH - X_LINK, sx=UZ, sy=UY, w0=2 * R_LINK0, w1=2 * R_LINK1, vs=V_LSCREW, vs1=V_LSCREW + 1.35, vn=V_LSCREW - 2.0))
# shaft_seat x axis: device up, written in the plate's own axes (plate x = u, plate y = v)

# ============================================================ knob guard
w("knob_guard.part", HEAD + '''part "Knob guard" {
''' + PRINT % ("#1f6f8b", 4, 60) + '''
  // why: this ring stands on the left wall around the link plate; when the knob is pulled the plate rises inside it, so no gap opens behind the knob for line to get into
  sketch guard_plan on xy {
    around = slot(from: [0, 0], to: [%(c).2f mm, 0], width: %(wo0).2f mm, end_width: %(wo1).2f mm)
    wall_flat = %(flat)s
    outline = around & wall_flat
  }
  guard = extrude(guard_plan, %(h).2f mm)
  top_bevel = chamfer(edges(guard.end, guard.sides), 0.8 mm)
  sketch room_plan on xy { room = slot(from: [0, 0], to: [%(c).2f mm, 0], width: %(wi0).2f mm, end_width: %(wi1).2f mm) }
  plate_room = cut(room_plan)
  // why: with the knob pulled, the link plate's screw passes over the ring here
  sketch notch_plan on xy(%(h).2f mm) { notch = rect(7.5 mm, 7 mm, center: [%(cx).2f mm, 11 mm]) }
  screw_notch = cut(notch_plan, depth: 0.7 mm)
  // why: two tabs reach %(th).1f mm into the wall, more than the ring can lift under a pulled knob, so it cannot come off
  sketch tab_plan on xy {
    back = rect(%(tl).2f mm, %(tt).2f mm, center: [%(tu).3f mm, %(tvn).3f mm], turn: %(ang).3f deg)
    front = rect(%(tl).2f mm, %(tt).2f mm, center: [%(tu).3f mm, %(tv).3f mm], turn: %(angn).3f deg)
  }
  tabs = extrude(tab_plan, %(th).2f mm, down: true)
  // rough: slightly fatter bands are the push fit; sand them if tight
  sketch band_plan on xy(-0.6 mm) {
    back = rect(%(tl).2f mm, %(tb).2f mm, center: [%(tu).3f mm, %(tvn).3f mm], turn: %(ang).3f deg)
    front = rect(%(tl).2f mm, %(tb).2f mm, center: [%(tu).3f mm, %(tv).3f mm], turn: %(angn).3f deg)
  }
  grip_bands = extrude(band_plan, 3.4 mm, down: true)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, %(h).2f mm], z: [0, 0, 1], x: [1, 0, 0])
}
''' % dict(c=C, h=G_H, wo0=2 * (R_LINK0 + G_CL + G_WALL), wo1=2 * (R_LINK1 + G_CL + G_WALL), wi0=2 * (R_LINK0 + G_CL), wi1=2 * (R_LINK1 + G_CL1),
           flat=poly(WALL_FLAT_G, [5.4, 5.4, 5.4, 3.4, 3.4]), cx=C + 2.9, tl=TAB_L, tt=TAB_T, tb=TAB_T + 0.3, th=TAB_H, tu=TAB_U, tv=TAB_V, tvn=-TAB_V, ang=G_ANG, angn=-G_ANG))

# ============================================================ pinion shaft (carrier)
ZC = lambda x: x - X_CAR
w("pinion_shaft.part", HEAD + '''part "Pinion shaft" {
''' + PRINT % ("#c9ced6", 6, 100) + '''
  // why: one flat along both diameters lets it print lying down
  sketch thin_plan on xy { round = circle(d: %(d).2f mm) & rect(20 mm, 12.55 mm, center: [0, 3.725 mm]) }
  shaft = extrude(thin_plan, %(len).3f mm)
  // why: the thick end pulls the pinions out by its shoulder and stays in the end plate's guide through the whole pull
  sketch fat_plan on xy(%(zf).3f mm) { round = circle(r: %(rf).2f mm) & rect(20 mm, 12.55 mm, center: [0, 3.725 mm]) }
  guide_end = extrude(fat_plan, %(fl).3f mm)
  // why: the link plate's screw lies in this notch
  frame notch_way = place(origin: [-10 mm, 2.9 mm, %(zn).3f mm], z: [-1, 0, 0])
  screw_notch = hole(notch_way, at: [0, 0], d: 3.5 mm)

  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame p1 = place(origin: [0, 0, %(z1).3f mm], z: [0, 0, 1], x: [%(ux).5f, %(uy).5f, 0])
  frame p2 = place(origin: [0, 0, %(z2).3f mm], z: [0, 0, 1], x: [%(ux).5f, %(uy).5f, 0])
  frame p3 = place(origin: [0, 0, %(z3).3f mm], z: [0, 0, 1], x: [%(ux).5f, %(uy).5f, 0])
  frame s1 = place(origin: [0, 0, %(zs1).3f mm], z: [0, 0, 1], x: [1, 0, 0])
  frame s2 = place(origin: [0, 0, %(zs2).3f mm], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, -2.55 mm, %(mid).2f mm], z: [0, -1, 0], x: [0, 0, 1])
}
''' % dict(d=CAR_D, len=L_CAR, zf=ZC(X_SHOULDER), rf=R_FAT, fl=L_CAR - ZC(X_SHOULDER), zn=T_LINK / 2 - 0.2,
           z1=ZC(X_P1), z2=ZC(X_P2), z3=ZC(X_P3), zs1=ZC(X_P2 + L_PIN + 0.05), zs2=ZC(X_P3 + L_PIN + 0.05), ux=-UY, uy=UZ, mid=L_CAR / 2))
# pinion frames' x axis: device up written in the shaft's own axes (shaft x = -v, shaft y = u)

# ============================================================ rollers, flap, pins
# Two grooved rollers on the flap. All roller geometry is laid out in the flap's working pose, PHI_W above the roof,
# which is where the flap sits when a 2 mm line is pinched to T_PINCH under both rollers; there the roller pins are level.
PHI_W = 5.5; T_PINCH = 1.2; FLANK_GAP = 1.1
W_ROLL = 5.2; R_POCK = R_ROLL + 0.4
Y_RF, Y_RB = -4.55, 8.55                                  # front and back roller, device y
D_W = FLOOR_R + T_PINCH + R_ROLL                        # roller centre to wheel centre, working pose
LAND = (1.7 + T_PINCH) - FLANK_GAP * math.sqrt(2)       # half width of the roller's flat rim
DROP = W_ROLL / 2 - LAND                                # how far the 45 degree flanks fall to the roller's end faces
R_CHEEK = RLOCK + 0.4                                   # underside of the cheeks, about the wheel's centre, with the flap on the roof
CW, SW = math.cos(rad(PHI_W)), math.sin(rad(PHI_W))
def w2l(xw, zw): return (xw * CW - zw * SW, xw * SW + zw * CW)      # working pose (hinge at 0, 0) to the flap's own axes
def l2w(xl, zl): return (xl * CW + zl * SW, -xl * SW + zl * CW)
# why: on the roof the rollers hang lower and their rims swing 0.7 mm to the right, so they sit 0.2 mm left of the groove's middle when level; side play lets them centre on the line
xr = X_GROOVE - XH - 0.2
ZF = math.sqrt(D_W ** 2 - Y_RF ** 2) - ZH; ZB = math.sqrt(D_W ** 2 - Y_RB ** 2) - ZH
X_CL = -13.6; X_SL = xr - W_ROLL / 2 - 0.3; X_SR = xr + W_ROLL / 2 + 0.3; X_CR = -1.5; X_PINEND = X_CL + 9.85    # the roller pin is the one already printed: 9.6 mm long, with 0.25 mm to spare
HOOD_TOP = 4.75; HOOD_LOW = -6.9; A_IN = 30.0   # the rollers slide in along A_IN below level
L_RPIN = (X_PINEND - 0.25) - X_CL
def channel(yc, zc, sgn):
    # the strip a roller slides in along, from its outer side and A_IN below level; a hair narrower than the pocket so the two outlines cross cleanly
    dy, dz = sgn * math.cos(rad(A_IN)), -math.sin(rad(A_IN)); ny, nz = -dz * sgn, dy * sgn; h = R_POCK - 0.03
    return poly([(yc + h * ny, zc + h * nz), (yc + h * ny + 22 * dy, zc + h * nz + 22 * dz), (yc - h * ny + 22 * dy, zc - h * nz + 22 * dz), (yc - h * ny, zc - h * nz)])
def wframe(name, xw, zw=0.0, y=0.0, flip=False):
    ox, oz = w2l(xw, zw); sg = -1 if flip else 1
    return "  frame %s = place(origin: [%.4f mm, %.3f mm, %.4f mm], z: [%.6f, 0, %.6f], x: [0, 1, 0])\n" % (name, ox, y, oz, sg * CW, sg * SW)
def wseat(name, xw, y, zw):
    ox, oz = w2l(xw, zw)
    return "  frame %s = place(origin: [%.4f mm, %.3f mm, %.4f mm], z: [%.6f, 0, %.6f], x: [%.6f, 0, %.6f])\n" % (name, ox, y, oz, CW, SW, -SW, CW)
w("roller.part", HEAD + '''part "Pinch roller" {
''' + PRINT % ("#e07a3f", 4, 100) + '''
  // why: the rim and its two 45 degree flanks copy the wheel's groove, so there is no room beside the roller for the line to sit in; either end can go in first
  sketch half_plan on xz { half = polygon([[0, 0], [%(r1).3f mm, 0], [%(r).2f mm, %(d).3f mm], [%(r).2f mm, %(d2).3f mm], [%(r1).3f mm, %(w).2f mm], [0, %(w).2f mm]]) }
  body = revolve(half_plan, axis: y)
  sketch bore_plan on xy { bore = circle(d: 4.6 mm) }
  pin_bore = cut(bore_plan)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}
''' % dict(r=R_ROLL, r1=R_ROLL - DROP, d=DROP, d2=W_ROLL - DROP, w=W_ROLL))
_a = w2l(X_CL, HOOD_TOP); _p2 = (_a[0] - 0.25, _a[1] + 0.05); _p3 = w2l(X_CL + 1.2, HOOD_TOP - 0.1)
ramp = [(_p2[0] - (_p2[1] - 0.9), 0.9), _p2, _p3, (_p3[0], 0.9)]   # its foot is below the pad's bevelled rim, so it leaves no fin over the bevel
w("flap.part", HEAD + '''part "Thumb flap" {
''' + PRINT % ("#f2c230", 4, 50) + '''
  // Thumb pad; it rests on the roof when there is no line under the rollers
  sketch pad_plan on xy(-1.8 mm) { pad = polygon([[-40 mm, -10 mm], [0, -10 mm], [0, 14 mm], [-40 mm, 14 mm]], corner: [3 mm, 0, 0, 3 mm]) }
  pad = extrude(pad_plan, 3.6 mm)
  // why: no sharp top edge on the pad for line or a glove to catch
  pad_rim = chamfer(edges(pad.end, pad.sides), 0.8 mm)
  sketch barrel_plan on xz(-14 mm) { barrel = circle(r: 4.75 mm) }
  hinge_barrel = extrude(barrel_plan, 24 mm)
  // why: one closed hood carries both rollers and covers them from above; it is laid out %(phi).1f degrees off the pad, so the roller pins are level when a 2 mm line is pinched
%(f_hood)s  sketch hood_plan on hood_base {
    side = polygon([[-9.4 mm, %(low).2f mm], [-10 mm, %(low0).2f mm], [-10 mm, %(t1).2f mm], [-9.4 mm, %(top).2f mm], [13.4 mm, %(top).2f mm], [14 mm, %(t1).2f mm], [14 mm, %(low1).2f mm], [12.5 mm, %(low).2f mm]])
  }
  hood = extrude(hood_plan, %(lhood).3f mm)
  // why: with the flap on the roof the underside follows the wheel's flanges %(cl).1f mm off, closing the space above the groove beside each roller
  sketch wheel_plan on yz(0 mm) { room = circle(r: %(rch).2f mm, center: [0, %(zw).2f mm]) }
  wheel_room = cut(wheel_plan, depth: 16 mm)
  // why: the hood's lower left edge is cut to an arc about the hinge, so it clears the roof's edge by 0.4 mm all the way up
  sketch swing_plan on xz(-14 mm) { outside = rect(12 mm, 8.5 mm, center: [-14 mm, -7.75 mm]) - circle(r: 14.3 mm) }
  swing_room = cut(swing_plan)
  // why: a short ramp up to the hood leaves no step for a thumb, a glove or line to catch on
  sketch ramp_plan on xz(-14 mm) { wedge = %(ramp)s }
  hood_ramp = extrude(ramp_plan, 24 mm)
  // why: each roller sits in its own round pocket, open below and to its outer side, where the line runs in and out; the roof comes down over the roller's outer side, and the web between the pockets ties the two cheeks together
%(f_pock)s  sketch pocket_plan on pocket_base {
    front = circle(r: %(rp).2f mm, center: [%(yf).2f mm, %(zf).4f mm]) + %(chf)s
    back = circle(r: %(rp).2f mm, center: [%(yb).2f mm, %(zb).4f mm]) + %(chb)s
    room = front + back
  }
  roller_pockets = cut(pocket_plan, depth: %(wslot).3f mm)
%(f_pinf)s  front_pin_hole = hole(front_pin_way, at: [0, 0], d: 4.2 mm, depth: %(dpin).3f mm)
%(f_pinb)s  back_pin_hole = hole(back_pin_way, at: [0, 0], d: 4.2 mm, depth: %(dpin).3f mm)
  frame hinge_way = place(origin: [0, -10 mm, 0], z: [0, -1, 0])
  hinge_hole = hole(hinge_way, at: [0, 0], d: 5.7 mm)
  // Grooves for the thumb
  sketch grip_plan on xy(1.8 mm) { grooves = repeat(rect(1.6 mm, 18 mm, center: [-36 mm, 2 mm], corner: 0.6 mm), at: [[0, 0], [4 mm, 0], [8 mm, 0], [12 mm, 0], [16 mm, 0]]) }
  thumb_grip = cut(grip_plan, depth: 0.8 mm)

  frame hinge = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
%(seats)s  frame print_bed = place(origin: [-25 mm, 14 mm, 0], z: [0, 1, 0], x: [1, 0, 0])
}
''' % dict(phi=PHI_W, f_hood=wframe("hood_base", X_CL), low=HOOD_LOW, low0=HOOD_LOW + 0.6, low1=HOOD_LOW + 1.5, t1=HOOD_TOP - 0.6, top=HOOD_TOP, rch=R_CHEEK, cl=R_CHEEK - RLOCK, zw=-ZH, lhood=X_CR - X_CL,
           ramp=poly(ramp), f_pock=wframe("pocket_base", X_SR), rp=R_POCK,
           yf=Y_RF, zf=ZF, chf=channel(Y_RF, ZF, -1),
           yb=Y_RB, zb=ZB, chb=channel(Y_RB, ZB, 1), wslot=X_SR - X_SL,
           f_pinf=wframe("front_pin_way", X_CL, ZF, Y_RF, flip=True), f_pinb=wframe("back_pin_way", X_CL, ZB, Y_RB, flip=True), dpin=X_PINEND - X_CL,
           seats=wseat("roller_front_seat", xr - W_ROLL / 2, Y_RF, ZF) + wseat("roller_back_seat", xr - W_ROLL / 2, Y_RB, ZB)
                 + wseat("pin_front_seat", X_CL, Y_RF, ZF) + wseat("pin_back_seat", X_CL, Y_RB, ZB)))
def plain_pin(name, title, d, flat, length, bands):
    b = "\n".join("  sketch band%d_plan on xy(%.2f mm) { band = circle(d: %.2f mm) & rect(%.2f mm, %.2f mm) }\n  grip_band%d = extrude(band%d_plan, %.2f mm)"
                  % (i, z0, d + 0.3, d + 4, flat, i, i, z1 - z0) for i, (z0, z1) in enumerate(bands))
    w(name + ".part", HEAD + '''part "%(title)s" {
''' % dict(title=title) + PRINT % ("#c9ced6", 6, 100) + '''
  // why: two flats let it print lying down, with its layers running along the pin
  sketch pin_plan on xy { round = circle(d: %(d).2f mm) & rect(%(big).2f mm, %(flat).2f mm) }
  pin_body = extrude(pin_plan, %(len).2f mm)
  // rough: slightly fatter bands are the push fit; sand them if tight
%(bands)s
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, %(half).3f mm, %(mid).3f mm], z: [0, 1, 0], x: [0, 0, 1])
}
''' % dict(d=d, big=d + 4, flat=flat, len=length, bands=b, half=flat / 2, mid=length / 2))
plain_pin("hinge_pin", "Hinge pin", 5.0, 4.2, 33.6, [(0.4, 4.2), (29.4, 33.2)])
plain_pin("roller_pin", "Roller pin", 4.0, 3.4, round(L_RPIN, 2), [(0.3, 2.3)])

# ============================================================ bought parts
w("screw_m3x16.part", HEAD + '''part "M3 x 16 countersunk screw" {
  material "316 stainless" (density: 8000 kg/m3)
  color "#b9bdc4"
  bought
  designation "ISO 10642 M3 x 16 countersunk screw, A4 stainless"
  sketch half_plan on xz { half = polygon([[0, 0], [3 mm, 0], [1.5 mm, -1.5 mm], [1.5 mm, -16 mm], [0, -16 mm]]) }
  body = revolve(half_plan, axis: y)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w("nut_m3.part", HEAD + '''part "M3 nut" {
  material "316 stainless" (density: 8000 kg/m3)
  color "#b9bdc4"
  bought
  designation "ISO 4032 M3 nut, A4 stainless"
  sketch nut_plan on xy { hex = ngon(6, across: 5.5 mm) - circle(d: 3 mm) }
  body = extrude(nut_plan, 2.4 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')

# ============================================================ assembly
big = "-360000..360000 deg"
asm = [HEAD + 'assembly "Dive line counter, compact reset-shaft version" {',
 '  use body = part("body.part")', '  use plate = part("end_plate.part")', '  use wheel = part("wheel.part")',
 '  use drum_tenths = part("drum.part")', '  use drum_metres = part("drum.part")', '  use drum_tens = part("drum_tens.part")',
 '  use guard = part("knob_guard.part")', '  use link = part("link_plate.part")', '  use pinion_shaft = part("pinion_shaft.part")', '  use reset_shaft = part("reset_shaft.part")', '  use knob = part("knob.part")',
 '  use pinion_1 = part("pinion.part")', '  use pinion_2 = part("pinion.part")', '  use pinion_3 = part("pinion.part")',
 '  use spacer_1 = part("spacer.part")', '  use spacer_2 = part("spacer.part")',
 '  use flap = part("flap.part")', '  use roller_front = part("roller.part")', '  use roller_back = part("roller.part")', '  use roller_pin_front = part("roller_pin.part")', '  use roller_pin_back = part("roller_pin.part")', '  use hinge_pin = part("hinge_pin.part")',
 '  use screw_plate_1 = part("screw_m3x16.part")', '  use screw_plate_2 = part("screw_m3x16.part")', '  use screw_link = part("screw_m3x16.part")', '  use screw_knob = part("screw_m3x16.part")',
 '  use nut_plate_1 = part("nut_m3.part")', '  use nut_plate_2 = part("nut_m3.part")', '  use nut_link = part("nut_m3.part")', '  use nut_knob = part("nut_m3.part")',
 '',
 '  joint plate_fix = fixed(body.origin0, plate.origin0, same_way: true)',
 '  // why: the guard ring is pushed onto the left wall and stays there; the link plate slides inside it',
 '  joint guard_fix = fixed(body.ax_guard, guard.seat, same_way: true)',
 '  // The line turns the wheel: 360 degrees is 10 cm of line',
 '  joint line_feed = revolute(body.ax_wheel, wheel.seat, same_way: true, limit: %s, at: 0 deg)' % big,
 '  // The number drums: 36 degrees is one digit',
 '  joint tenths_turn = revolute(body.ax_tenths, drum_tenths.seat, same_way: true, limit: %s, at: 0 deg)' % big,
 '  joint metres_turn = revolute(body.ax_metres, drum_metres.seat, same_way: true, limit: %s, at: 0 deg)' % big,
 '  joint tens_turn = revolute(body.ax_tens, drum_tens.seat, same_way: true, limit: %s, at: 0 deg)' % big,
 '  // why: pulling the knob slides plate, pinion shaft and pinions %.1f mm left, out of the lock rings and carry teeth' % STROKE,
 '  joint pull = prismatic(body.ax_link, link.seat, same_way: true, limit: %.1f..0 mm, at: 0 mm)' % -STROKE,
 '  // why: 0 degrees is the pull position, screw head up; the knob rests a quarter turn on, against its stop',
 '  joint reset_turn = revolute(link.shaft_seat, reset_shaft.seat, same_way: true, limit: %s, at: 90 deg)' % big,
 '  joint knob_fix = fixed(reset_shaft.knob_seat, knob.seat, same_way: true)',
 '  joint shaft_fix = fixed(link.carrier_seat, pinion_shaft.seat, same_way: true)',
 '  // why: each pinion rests with a short tooth pointing at the drum shaft',
 '  joint pinion_1_turn = revolute(pinion_shaft.p1, pinion_1.seat, same_way: true, limit: %s, at: %g deg)' % (big, PIN0 + LAG),
 '  joint pinion_2_turn = revolute(pinion_shaft.p2, pinion_2.seat, same_way: true, limit: %s, at: %g deg)' % (big, PIN0 + LAG),
 '  joint pinion_3_turn = revolute(pinion_shaft.p3, pinion_3.seat, same_way: true, limit: %s, at: %g deg)' % (big, PIN0 + LAG),
 '  joint spacer_1_fix = fixed(pinion_shaft.s1, spacer_1.seat, same_way: true)',
 '  joint spacer_2_fix = fixed(pinion_shaft.s2, spacer_2.seat, same_way: true)',
 '  // The thumb flap lifts right off the line',
 '  joint pinch = revolute(plate.hinge, flap.hinge, same_way: true, limit: 0..110 deg, at: 0 deg)',
 '  joint roller_front_turn = revolute(flap.roller_front_seat, roller_front.seat, same_way: true, limit: %s, at: 0 deg)' % big,
 '  joint roller_back_turn = revolute(flap.roller_back_seat, roller_back.seat, same_way: true, limit: %s, at: 0 deg)' % big,
 '  joint roller_pin_front_fix = fixed(flap.pin_front_seat, roller_pin_front.seat, same_way: true)',
 '  joint roller_pin_back_fix = fixed(flap.pin_back_seat, roller_pin_back.seat, same_way: true)',
 '  joint hinge_pin_fix = fixed(plate.hinge_pin_seat, hinge_pin.seat, same_way: true)',
 '  joint screw_plate_1_fix = fixed(plate.screw_1, screw_plate_1.seat, same_way: true)',
 '  joint screw_plate_2_fix = fixed(plate.screw_2, screw_plate_2.seat, same_way: true)',
 '  joint nut_plate_1_fix = fixed(body.nut_1, nut_plate_1.seat, same_way: true)',
 '  joint nut_plate_2_fix = fixed(body.nut_2, nut_plate_2.seat, same_way: true)',
 '  joint screw_link_fix = fixed(link.screw_seat, screw_link.seat, same_way: true)',
 '  joint nut_link_fix = fixed(link.nut_seat, nut_link.seat, same_way: true)',
 '  joint screw_knob_fix = fixed(knob.screw_seat, screw_knob.seat, same_way: true)',
 '  joint nut_knob_fix = fixed(knob.nut_seat, nut_knob.seat, same_way: true)',
 '  fit plate_thread_1 = threaded(screw_plate_1, nut_plate_1)', '  fit plate_thread_2 = threaded(screw_plate_2, nut_plate_2)',
 '  fit link_thread = threaded(screw_link, nut_link)', '  fit knob_thread = threaded(screw_knob, nut_knob)',
 '  pose pulled = [pull: %.1f mm, reset_turn: 0 deg]' % -STROKE,
 '}']
w("main.asm", "\n".join(asm))
json.dump({"title": "Two grooved pinch rollers", "reason": "The single narrow roller left room beside it in the wheel's groove, so the line could slide there without turning the wheel. Two rollers shaped to the groove hold the line on the ribs and bend it round the wheel."}, open(os.path.join(OUT, "change.json"), "w"))
print("stack: wall %.2f..%.2f tens %.2f metres %.2f tenths %.2f wheel %.2f end plate %.2f..%.2f groove %.3f knob %.2f shaft %.2f len %.2f carrier len %.2f spacer %.2f" % (XW0, XIN, X_TENS, X_MET, X_TEN, X_WH, XE, XEO, X_GROOVE, X_KNOB, X_SH, L_SH, L_CAR, L_SPACER))
print("pinions", X_P3, X_P2, X_P1, "roller xr", xr, "ZF", ZF, "ZB", ZB, "LAND", LAND, "L_RPIN", L_RPIN, "A_T1", A_T1, "HUB0", HUB0, "PIN0", PIN0, "pin", PIN_Y, PIN_Z)

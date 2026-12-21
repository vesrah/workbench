"""Workbench frame, 92 x 22 in, three leg pairs. Plain Python so Blender and the page builder share it.

Standing coordinates in mm (the renderer works in mm): x runs left to right
along the length, y runs front (-) to back (+), z is up from the floor. Parts
are boxes given by centre and size. Every size below is written in inches and
converted with IN.

Changes from mikecann/workbench v3.1:
- The frame is 92 in long and 22 in deep, outside face to outside face of the pine.
- No casters: posts and feet stand on the floor.
- Deck screws replace the M8 bolts. Each rail-to-leg joint gets four
  2-1/2 in screws from the outer face into the post, plus glue.
- No top. The frame top is flat and ready for whatever top you choose.
- A third pair of legs in the middle. The long rails run past it in the same
  gap in the outer layer, and the shelf is split into one panel per bay.
- US lumber: 2x4 (1-1/2 x 3-1/2 in) and 15/32 in (1/2 in nominal) ply.
"""

IN = 25.4

# ---- inputs, in inches ----
LENGTH, DEPTH = 90.0, 22.0       # outside of the pine frame
PINE_W, PINE_T = 3.5, 1.5        # 2x4
T_PLY = 15 / 32                  # "1/2 in" ply
FRAME_TOP = 36.0                 # top of rails and posts; add your top's thickness for working height
LOW_Z = (3.5, 7.0)               # lower rail, from the floor
UP_Z = (FRAME_TOP - PINE_W, FRAME_TOP)
OUTSIDE_PLY = False              # rear brace J; off for now
SIDE_BOARDS = True               # N: two 2x4s across the right end, spacing it off the wall and its 7 in molding
TOP_LEN = 92.0                   # top length, flush with the right side boards
TOP = True                       # A: 3/4 in MDF top, flush at the back and sides, overhanging the front
T_TOP = 0.75
TOP_D = 25.0                     # top depth, front to back
END_PANELS = True                # H: 15/32 in ply over each end, shelf bottom to frame top
REAR_H = 12.0                    # rear brace height, down from the frame top
CLEAR = 1 / 16                   # shelf clearance to each leg
BACK_BOARDS = True               # K: two 2x4s on the back face, one on the shelf line, one doubling the upper rail
BACK_PANEL = True                # L: ply on the back face, between the two back boards
T_BACK = T_PLY                   # 15/32 in, from the 5 x 5 ft sheet on hand (was 1/8 in)
BACK_HALVES = True               # two 46 in halves meeting on the middle leg, so they fit a 5 x 5 ft sheet
SHELF_ONE_PIECE = True           # one shelf notched round the middle legs, not two panels
SHELF_TO_ENDS = True             # one-piece shelf runs to the outside of the end legs, on flat 2x4 supports M

# ---- derived, in inches ----
POST = FRAME_TOP                 # C: post, floor to frame top
FOOT = LOW_Z[0]                  # E: foot, floor to lower rail
SPACER = UP_Z[0] - LOW_Z[1]      # D: between the rails
RAIL = LENGTH                    # B: long rail, flush with the end legs
XRAIL = DEPTH - 2 * PINE_T       # F: cross rail, between the long rails
HALF_L, HALF_D = LENGTH / 2, DEPTH / 2
LEG_XS = (-(HALF_L - PINE_W / 2), 0.0, HALF_L - PINE_W / 2)  # leg centres
OUT_Y = HALF_D - PINE_T / 2      # outer layer centre
IN_Y = HALF_D - 1.5 * PINE_T     # post centre
LEG_Y = HALF_D - PINE_T          # leg centre
END_IN = HALF_L - PINE_W         # inner face of an end leg
MID_OUT = PINE_W / 2             # outer face of the middle leg
_xe, _xm = END_IN - PINE_T / 2, MID_OUT + PINE_T / 2
XR_XS = [-_xe, -(_xe + _xm) / 2, -_xm, _xm, (_xe + _xm) / 2, _xe]  # cross rail centres
SHELF_L = END_IN - MID_OUT - 2 * CLEAR
SHELF_X = (END_IN + MID_OUT) / 2
END_H = FRAME_TOP - LOW_Z[1]                  # end panel: covers the shelf edge up to the top, 29 in
END_BACK = PINE_T if BACK_BOARDS else (T_BACK if BACK_PANEL else 0)  # end panel also covers the back boards' ends
END_D = DEPTH + END_BACK
BACK_FACE = HALF_D + (END_BACK if not OUTSIDE_PLY else T_PLY)  # outside of the back
LEFT_FACE = HALF_L + (T_PLY if END_PANELS else 0)              # outside of the left end
RIGHT_FACE = HALF_L + (PINE_T if SIDE_BOARDS else (T_PLY if END_PANELS else 0))  # outside of the right end
TOP_L = TOP_LEN
TOP_X = RIGHT_FACE - TOP_L / 2                                 # top centre: flush at the right
LEFT_OVER = TOP_L - RIGHT_FACE - LEFT_FACE                     # top past the left end panel
TOP_Y = BACK_FACE - TOP_D / 2                                  # top centre: flush at the back
FRONT_OVER = TOP_D - BACK_FACE - HALF_D                        # overhang past the front of the frame
BACK_PANEL_H = 21.5                           # between the back boards: 10.97 to 32.5 in, less a hair
SHELF_FULL = LENGTH if SHELF_TO_ENDS else 2 * END_IN - 2 * CLEAR  # one-piece shelf length
NOTCH_E = PINE_W + CLEAR                      # corner notch along the length, round an end leg
SUPPORT = 2 * (IN_Y - PINE_T / 2)             # M: flat 2x4 between the end posts, 16 in
NOTCH_W = PINE_W + 2 * CLEAR                  # notch along the length, round the middle leg
NOTCH_D = 2 * PINE_T + CLEAR                  # notch in from each long edge, to the post's inner face

assert not (OUTSIDE_PLY and BACK_BOARDS), 'the rear brace and back boards sit in the same place'
assert (POST, FOOT, SPACER, XRAIL) == (36, 3.5, 25.5, 19)


def mm(*v):
    return tuple(round(a * IN, 3) for a in v)


# Exported in mm for the renderer and shots.
FRAME_TOP_MM = FRAME_TOP * IN
LEG_X = LEG_XS[2] * IN
XR_X = [x * IN for x in XR_XS]


def parts():
    """Every timber and sheet part, with letter, size and centre, all in mm."""
    p = []

    def add(pid, letter, kind, size, centre, **kw):
        p.append(dict(id=pid, letter=letter, kind=kind, size=mm(*size), centre=mm(*centre), **kw))

    legs = (('l', LEG_XS[0]), ('m', LEG_XS[1]), ('r', LEG_XS[2]))
    for fy, sy in (('f', -1), ('b', 1)):
        for fx, x in legs:
            add(f'C_{fx}{fy}', 'C', 'pine', (PINE_W, PINE_T, POST), (x, sy * IN_Y, POST / 2), frame=fy)
            add(f'E_{fx}{fy}', 'E', 'pine', (PINE_W, PINE_T, FOOT), (x, sy * OUT_Y, FOOT / 2), frame=fy)
            add(f'D_{fx}{fy}', 'D', 'pine', (PINE_W, PINE_T, SPACER), (x, sy * OUT_Y, LOW_Z[1] + SPACER / 2), frame=fy)
        add(f'B_u{fy}', 'B', 'pine', (RAIL, PINE_T, PINE_W), (0, sy * OUT_Y, sum(UP_Z) / 2), frame=fy)
        add(f'B_l{fy}', 'B', 'pine', (RAIL, PINE_T, PINE_W), (0, sy * OUT_Y, sum(LOW_Z) / 2), frame=fy)
    for i, x in enumerate(XR_XS):
        add(f'F_u{i}', 'F', 'pine', (PINE_T, XRAIL, PINE_W), (x, 0, sum(UP_Z) / 2))
        add(f'F_l{i}', 'F', 'pine', (PINE_T, XRAIL, PINE_W), (x, 0, sum(LOW_Z) / 2))
    if BACK_BOARDS:
        ky = HALF_D + PINE_T / 2
        add('K_l', 'K', 'pine', (RAIL, PINE_T, PINE_W), (0, ky, LOW_Z[1] + T_PLY + PINE_W / 2))
        add('K_u', 'K', 'pine', (RAIL, PINE_T, PINE_W), (0, ky, sum(UP_Z) / 2))
    if BACK_PANEL:
        z0, z1 = LOW_Z[1] + T_PLY + PINE_W, UP_Z[0]
        if BACK_HALVES:
            for fx, sx in (('l', -1), ('r', 1)):
                add(f'L_{fx}', 'L', 'ply', (HALF_L, T_BACK, BACK_PANEL_H), (sx * HALF_L / 2, HALF_D + T_BACK / 2, (z0 + z1) / 2))
        else:
            add('L', 'L', 'ply', (RAIL, T_BACK, BACK_PANEL_H), (0, HALF_D + T_BACK / 2, (z0 + z1) / 2))
    if SHELF_ONE_PIECE:
        n = [mm(-NOTCH_W / 2, NOTCH_W / 2, -HALF_D, -HALF_D + NOTCH_D), mm(-NOTCH_W / 2, NOTCH_W / 2, HALF_D - NOTCH_D, HALF_D)]
        if SHELF_TO_ENDS:
            for sx in (-1, 1):
                x0, x1 = sorted((sx * HALF_L, sx * (HALF_L - NOTCH_E)))
                n += [mm(x0, x1, -HALF_D, -HALF_D + NOTCH_D), mm(x0, x1, HALF_D - NOTCH_D, HALF_D)]
            for fx, sx in (('l', -1), ('r', 1)):
                add(f'M_{fx}', 'M', 'pine', (PINE_W, SUPPORT, PINE_T), (sx * (HALF_L - PINE_W / 2), 0, LOW_Z[1] - PINE_T / 2))
        add('G', 'G', 'ply', (SHELF_FULL, DEPTH, T_PLY), (0, 0, LOW_Z[1] + T_PLY / 2), notches=n)
    for fx, sx in (('l', -1), ('r', 1)):
        if not SHELF_ONE_PIECE:
            add(f'G_{fx}', 'G', 'ply', (SHELF_L, DEPTH, T_PLY), (sx * SHELF_X, 0, LOW_Z[1] + T_PLY / 2))
        if END_PANELS and (sx < 0 or not SIDE_BOARDS):
            add(f'H_{fx}', 'H', 'ply', (T_PLY, END_D, END_H), (sx * (HALF_L + T_PLY / 2), END_BACK / 2, FRAME_TOP - END_H / 2))
        elif END_PANELS:
            # Right end panel sits recessed between the side boards, like the back panel.
            z0 = LOW_Z[1] + T_PLY + PINE_W
            add(f'H_{fx}', 'H', 'ply', (T_PLY, END_D, BACK_PANEL_H), (HALF_L + T_PLY / 2, END_BACK / 2, (z0 + UP_Z[0]) / 2))
    if SIDE_BOARDS:
        nx = HALF_L + PINE_T / 2
        add('N_l', 'N', 'pine', (PINE_T, END_D, PINE_W), (nx, END_BACK / 2, LOW_Z[1] + T_PLY + PINE_W / 2))
        add('N_u', 'N', 'pine', (PINE_T, END_D, PINE_W), (nx, END_BACK / 2, sum(UP_Z) / 2))
    if OUTSIDE_PLY:
        add('J', 'J', 'ply', (RAIL, T_PLY, REAR_H), (0, HALF_D + T_PLY / 2, FRAME_TOP - REAR_H / 2))
    if TOP:
        add('A', 'A', 'mdf', (TOP_L, TOP_D, T_TOP), (TOP_X, TOP_Y, FRAME_TOP + T_TOP / 2))
    return p


SCREW = {  # kind: (length mm, shank diameter mm, head diameter mm, label)
    'd350': (3.5 * IN, 4.8, 9.5, '#10 x 3-1/2" deck screw'),
    'd250': (2.5 * IN, 4.5, 9.0, '#9 x 2-1/2" deck screw'),
    'd158': (1.625 * IN, 4.2, 8.2, '#8 x 1-5/8" deck screw'),
    'p075': (0.75 * IN, 3.5, 7.5, '#6 x 3/4" washer-head screw'),
}


def casters():
    """No casters on this version."""
    return []


def fasteners():
    """Every screw: head point, unit direction, kind and step, all in mm."""
    f = []

    def add(kind, head, d, step, group):
        f.append(dict(kind=kind, head=mm(*head), dir=d, step=step, group=group))

    q = 0.875  # screw offset from a joint centre
    for sy in (-1, 1):
        fy = 'f' if sy < 0 else 'b'
        for x in LEG_XS:
            # Rail to leg: four screws in a square through the rail into the post.
            for zc in (sum(UP_Z) / 2, sum(LOW_Z) / 2):
                for dx in (-q, q):
                    for dz in (-q, q):
                        add('d250', (x + dx, sy * HALF_D, zc + dz), (0, -sy, 0), 'joint', fy)
            # Lamination: foot and spacer into the post, staggered.
            for z, dx in ((1.75, q), (10, -q), (16, q), (23, -q), (29.5, q)):
                add('d250', (x + dx, sy * HALF_D, z), (0, -sy, 0), 'laminate', fy)
        # Cross rails: two screws through the long rail into each end.
        for x in XR_XS:
            for zc, step in ((sum(UP_Z) / 2, 'upper'), (sum(LOW_Z) / 2, 'lower')):
                for dz in (-0.8, 0.8):
                    add('d350', (x, sy * HALF_D, zc + dz), (0, -sy, 0), step, fy)
    if BACK_BOARDS:
        back = HALF_D + PINE_T
        # Lower back board: two screws into the spacer of each back leg, clear of the lamination screws.
        for x in LEG_XS:
            for dx, dz in ((-q, 0.75), (q, 2.25)):
                add('d250', (x + dx, back, LOW_Z[1] + T_PLY + dz), (0, -1, 0), 'back', 'b')
        # Upper back board: pairs along the rail, between the legs and cross rails.
        for x in (-34, -27, -14, -7, 7, 14, 27, 34):
            for dz in (-1.0, 1.0):
                add('d250', (x, back, sum(UP_Z) / 2 + dz), (0, -1, 0), 'back', 'b')
    if BACK_PANEL:
        # Back panel: a column of screws into the spacer of each back leg. Where two halves
        # meet on the middle leg, each edge gets its own column.
        kind = 'p075' if T_BACK < 0.25 else 'd158'
        cols = [LEG_XS[0], LEG_XS[2]] + ([-PINE_W / 4, PINE_W / 4] if BACK_HALVES else [0.0])
        for x in cols:
            for z in (12.5, 17, 20.5, 24.5, 28, 31.5):
                add(kind, (x, HALF_D + T_BACK, z), (0, -1, 0), 'panel', 'b')
    # Shelves: into the lower long rails and the lower cross rails.
    top = LOW_Z[1] + T_PLY
    for sx in (-1, 1):
        for sy in (-1, 1):
            for dx in (-13, -4, 4, 13):  # clear of the mid-bay cross rail screws
                add('d158', (sx * (SHELF_X + dx), sy * OUT_Y, top), (0, 0, -1), 'shelf', '')
    for x in XR_XS:
        for y in (-6, 6):
            add('d158', (x, y, top), (0, 0, -1), 'shelf', '')
    if SHELF_ONE_PIECE and SHELF_TO_ENDS:
        for sx in (-1, 1):
            # Shelf down into the flat support, and the support's edge screwed through the end cross rail.
            for y in (-4, 4):
                add('d158', (sx * (HALF_L - PINE_W / 2), y, top), (0, 0, -1), 'shelf', '')
            for y in (-5, 0, 5):
                add('d250', (sx * (END_IN - PINE_T), y, LOW_Z[1] - PINE_T / 2), (sx, 0, 0), 'support', '')
    if END_PANELS:
        # End panels: a grid into both layers of each end leg, plus the rail and back board ends.
        for sx in (-1, 1):
            recessed = sx > 0 and SIDE_BOARDS
            zs = (12.5, 17, 20.5, 25.5, 30.5) if recessed else (12.5, 17, 20.5, 25.5, 30.5, 34.25)
            for y in (-OUT_Y, -IN_Y, IN_Y, OUT_Y):
                for z in zs:  # clear of the lamination screws
                    add('d158', (sx * (HALF_L + T_PLY), y, z), (-sx, 0, 0), 'ends', '')
            if BACK_BOARDS and not recessed:
                for z in (LOW_Z[1] + T_PLY + PINE_W / 2, sum(UP_Z) / 2):
                    add('d158', (sx * (HALF_L + T_PLY), HALF_D + PINE_T / 2, z), (-sx, 0, 0), 'ends', '')
    if SIDE_BOARDS:
        # Side boards: through into both right end legs, clear of the lamination and back board screws.
        sx_face = HALF_L + PINE_T
        for y in (-OUT_Y, -IN_Y, IN_Y, OUT_Y):
            add('d250', (sx_face, y, 8.6 if abs(y) < OUT_Y else 10.3), (-1, 0, 0), 'side', '')
            add('d250', (sx_face, y, sum(UP_Z) / 2), (-1, 0, 0), 'side', '')
    if TOP:
        # Top: down into both upper long rails, clear of the cross rail and back board screws, and into each upper cross rail.
        ztop = FRAME_TOP + T_TOP
        for sy in (-1, 1):
            for x in (-37.5, -31, -17.5, -10.5, 10.5, 17.5, 31, 37.5):
                add('d158', (x, sy * OUT_Y, ztop), (0, 0, -1), 'top', '')
        for x in XR_XS:
            for y in (-6, 0, 6):
                add('d158', (x, y, ztop), (0, 0, -1), 'top', '')
        if SIDE_BOARDS:
            for y in (-5, 0, 5):
                add('d158', (HALF_L + PINE_T / 2, y + END_BACK / 2, ztop), (0, 0, -1), 'top', '')
    if not OUTSIDE_PLY:
        return f
    # Rear brace: along the upper rail, and into all three rear legs.
    back = HALF_D + T_PLY
    for x in (-38, -30, -16, -8, 8, 16, 30, 38):
        add('d158', (x, back, sum(UP_Z) / 2), (0, -1, 0), 'rear', '')
    for x in LEG_XS:
        for z in (25.5, 28.5, 31.5):
            add('d158', (x, back, z), (0, -1, 0), 'rear', '')
    return f


def _box(p):
    (sx, sy, sz), (cx, cy, cz) = p['size'], p['centre']
    return (cx - sx / 2, cy - sy / 2, cz - sz / 2), (cx + sx / 2, cy + sy / 2, cz + sz / 2)


def _in_notch(p, x0, x1, y0, y1):
    """True if the xy rectangle lies inside one of the part's notches."""
    return any(nx0 - 0.01 <= x0 and x1 <= nx1 + 0.01 and ny0 - 0.01 <= y0 and y1 <= ny1 + 0.01
               for nx0, nx1, ny0, ny1 in p.get('notches', ()))


def _inside(pt, p, pad=0.0):
    lo, hi = _box(p)
    if _in_notch(p, pt[0], pt[0], pt[1], pt[1]):
        return False
    return all(lo[i] + pad < pt[i] < hi[i] - pad for i in range(3))


def _seg_dist(p, q, a, b):
    import math
    def sub(u, v): return [u[i] - v[i] for i in range(3)]
    def dot(u, v): return sum(u[i] * v[i] for i in range(3))
    def pt_seg(c, x, y):
        d = sub(y, x); t = max(0, min(1, dot(sub(c, x), d) / dot(d, d)))
        return math.dist(c, [x[i] + t * d[i] for i in range(3)])
    u, v, w = sub(q, p), sub(b, a), sub(p, a)
    cands = [pt_seg(p, a, b), pt_seg(q, a, b), pt_seg(a, p, q), pt_seg(b, p, q)]
    aa, bb, cc, dd, ee = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w)
    det = aa * cc - bb * bb
    if abs(det) > 1e-9:
        s, t = (bb * ee - cc * dd) / det, (aa * ee - bb * dd) / det
        if 0 <= s <= 1 and 0 <= t <= 1:
            cands.append(math.dist([p[i] + s * u[i] for i in range(3)], [a[i] + t * v[i] for i in range(3)]))
    return min(cands)


def audit():
    """Check the model the way a builder would find problems."""
    P, F = parts(), fasteners()
    problems = []
    for i, a in enumerate(P):
        alo, ahi = _box(a)
        for b in P[i + 1:]:
            blo, bhi = _box(b)
            pen = [min(ahi[k], bhi[k]) - max(alo[k], blo[k]) for k in range(3)]
            ilo = [max(alo[k], blo[k]) for k in range(3)]
            ihi = [min(ahi[k], bhi[k]) for k in range(3)]
            if any(_in_notch(q, ilo[0], ihi[0], ilo[1], ihi[1]) for q in (a, b)):
                continue
            if min(pen) > 0.01:
                problems.append(f'overlap {a["id"]} {b["id"]} {pen}')
    segs = []
    for f in F:
        L, dia, head, _ = SCREW[f['kind']]
        h, d = f['head'], f['dir']
        tip = [h[i] + d[i] * L for i in range(3)]
        segs.append((f, h, tip, dia / 2))
        # The tip must end in timber, the head must start on a part's face,
        # and the tip must stop at least 3 mm short of the far face.
        if not [p for p in P if _inside([tip[i] - d[i] * 2 for i in range(3)], p)]:
            problems.append(f'screw tip in air {f["kind"]} {h} {f["step"]}')
        if not [p for p in P if _inside([h[i] + d[i] * 2 for i in range(3)], p)]:
            problems.append(f'screw head not on a part {f["kind"]} {h} {f["step"]}')
        if not [p for p in P if _inside([tip[i] + d[i] * 3 for i in range(3)], p)]:
            problems.append(f'screw tip near or through a face {f["kind"]} {h} {f["step"]}')
    worst = 1e9
    for i, (f, p, q, r) in enumerate(segs):
        for g, a, b, rr in segs[i + 1:]:
            gap = _seg_dist(p, q, a, b) - r - rr
            worst = min(worst, gap)
            if gap < 3:
                problems.append(f'shafts too close {f["kind"]}@{p} {g["kind"]}@{a} gap {gap:.1f}')
    counts = {}
    for f in F:
        counts[f['kind']] = counts.get(f['kind'], 0) + 1
    return dict(problems=problems, min_shaft_gap_mm=round(worst, 1), counts=counts, parts=len(P))


# 2x4 cutting plan from 8 ft (96 in) boards, 1/8 in kerf. Each tuple is (letter, length in inches).
BOARD, KERF = 96.0, 0.125
# This plan is for the current settings; change a setting and the check below says what to recut.
PINE_PLAN = [
    dict(count=4, cuts=[('B', 90), ('E', 3.5)]),
    dict(count=2, cuts=[('K', 90), ('E', 3.5)]),
    dict(count=2, cuts=[('C', 36), ('C', 36), ('F', 19)]),
    dict(count=2, cuts=[('C', 36), ('F', 19), ('F', 19), ('M', 16)]),
    dict(count=3, cuts=[('D', 25.5), ('D', 25.5), ('F', 19), ('F', 19)]),
    dict(count=1, cuts=[('N', 23.5), ('N', 23.5)]),
]

# Ply: one 4 x 8 ft sheet and one 2 x 4 ft project panel, both 15/32 in. (letter, length, width) in inches.
_SHELF_CUTS = [('G', SHELF_FULL, DEPTH)] if SHELF_ONE_PIECE else [('G', SHELF_L, DEPTH), ('G', SHELF_L, DEPTH)]
_END_CUTS = ([('H', END_H, END_D), ('H', BACK_PANEL_H if SIDE_BOARDS else END_H, END_D)]) if END_PANELS else []
PLY_PLAN = [
    dict(sheet='15/32" ply, 4 x 8 ft', size=(96, 48), cuts=[('J', RAIL, REAR_H)] + _SHELF_CUTS),
    dict(sheet='15/32" ply, 4 x 8 ft', size=(96, 48), cuts=_END_CUTS),
] if OUTSIDE_PLY else [
    dict(sheet='15/32" ply, 4 x 8 ft', size=(96, 48), cuts=_SHELF_CUTS + _END_CUTS),
]
if TOP:
    PLY_PLAN.append(dict(sheet='3/4" MDF, 4 x 8 ft', size=(96, 48), cuts=[('A', TOP_L, TOP_D)]))
if BACK_PANEL:
    PLY_PLAN.append(dict(sheet='15/32" ply, 5 x 5 ft (on hand)', size=(60, 60), cuts=[('L', HALF_L, BACK_PANEL_H)] * 2)
                    if BACK_HALVES else dict(sheet='1/8" ply, 4 x 8 ft', size=(96, 48), cuts=[('L', RAIL, BACK_PANEL_H)]))


def frac(v):
    """Inches to the nearest 1/16 as a builder writes it."""
    w, s = int(v), round((v - int(v)) * 16)
    if s == 16:
        w, s = w + 1, 0
    if not s:
        return f'{w}"'
    n, d = s, 16
    while n % 2 == 0:
        n, d = n // 2, d // 2
    return f'{w}-{n}/{d}"' if w else f'{n}/{d}"'


if __name__ == '__main__':
    import json
    print(json.dumps(audit(), indent=1))
    need = {}
    for p in parts():
        if p['kind'] == 'pine':
            k = (p['letter'], round(max(p['size']) / IN, 3))
            need[k] = need.get(k, 0) + 1
    got = {}
    boards = 0
    for pl in PINE_PLAN:
        used = sum(c[1] for c in pl['cuts']) + KERF * (len(pl['cuts']) - 1)
        assert used <= BOARD, pl
        boards += pl['count']
        print(pl['count'], 'x 96" ->', [f'{l} {frac(v)}' for l, v in pl['cuts']], 'offcut', frac(BOARD - used))
        for c in pl['cuts']:
            k = (c[0], float(c[1]))
            got[k] = got.get(k, 0) + pl['count']
    assert need == got, (need, got)
    print(f'{boards} 2x4 x 8 ft. Cut list matches parts:', {f'{l} {frac(v)}': n for (l, v), n in sorted(need.items())})
    if SHELF_ONE_PIECE and SHELF_TO_ENDS:
        print('shelf corner notches:', frac(NOTCH_E), 'x', frac(NOTCH_D), 'at all four corners')
    if SHELF_ONE_PIECE:
        print('shelf notches:', frac(NOTCH_W), 'wide x', frac(NOTCH_D), 'deep, centred, both long edges')
    for pl in PLY_PLAN:
        print(pl['sheet'], 'ply ->', [f'{l} {frac(a)} x {frac(b)}' for l, a, b in pl['cuts']])
    print('frame', frac(LENGTH), 'x', frac(DEPTH), 'x', frac(FRAME_TOP), 'high; base outside', frac(LEFT_FACE + RIGHT_FACE), 'x', frac(BACK_FACE + HALF_D))
    if TOP:
        print('top', frac(TOP_L), 'x', frac(TOP_D), '; past left panel', frac(LEFT_OVER), '; front overhang', frac(FRONT_OVER), '; overall height', frac(FRAME_TOP + T_TOP))

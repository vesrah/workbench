"""Every picture in the guide. Offsets and points are standing mm coordinates."""
import model as M

IN = M.IN
IDS = [p['id'] for p in M.parts()]
FRONT = [i for i in IDS if i[0] in 'BCDE' and i.endswith('f')]
BACK = [i for i in IDS if i[0] in 'BCDE' and i.endswith('b')]
UPPER = [f'F_u{i}' for i in range(len(M.XR_X))]
LOWER = [f'F_l{i}' for i in range(len(M.XR_X))]
FRAMES = FRONT + BACK
SHELF = [i for i in IDS if i[0] == 'G']
BACKB = [i for i in IDS if i[0] == 'K']
TOPS = [i for i in IDS if i[0] == 'A']
ENDS = [i for i in IDS if i[0] == 'H']
REAR = [i for i in IDS if i[0] == 'J']
BACK_VIEW = (2.3, 3.1, 2.0)
FLAT_VIEW = (1.0, -0.75, 0.8)

HL, HD, TOP = M.HALF_L * IN, M.HALF_D * IN, M.FRAME_TOP_MM
LX = M.LEG_X
UPC, LOWC = sum(M.UP_Z) / 2 * IN, sum(M.LOW_Z) / 2 * IN


def state(new=(), old=()):
    s = {i: 'OLD' for i in old}
    s.update({i: 'NEW' for i in new})
    return s


def lift(ids, v):
    return {i: v for i in ids}


def part(pid, fx, fy, fz):
    return ('part', pid, (fx, fy, fz))


def pt(x, y, z):
    return ('pt', (x, y, z))


def front(kind, step=None, x=None):
    """Front-frame screws of one kind, optionally one step, optionally one leg (x sign)."""
    def flt(f):
        return (f['kind'] == kind and f['group'] == 'f' and (step is None or f['step'] == step)
                and (x is None or abs(f['head'][0] - x) < 60))
    return flt


SHOTS = {}

# ---- side frames, built lying flat ----
OUTER_F = ['B_uf', 'B_lf', 'D_lf', 'D_mf', 'D_rf', 'E_lf', 'E_mf', 'E_rf']
POSTS_F = ['C_lf', 'C_mf', 'C_rf']
SHOTS['s1_posts'] = dict(
    pose='flat', view=FLAT_VIEW,
    parts=state(new=POSTS_F),
    labels=[('C', part(c, 0, 0, 0.6)) for c in POSTS_F],
    dims=[(pt(-HL, -HD + 38, TOP), pt(HL, -HD + 38, TOP), (0, 0, 160), '92"')],
    points={'bl': pt(-HL, -HD + 38, 0), 'tr': pt(HL, -HD + 38, TOP), 'br': pt(HL, -HD + 38, 0),
            'tl': pt(-HL, -HD + 38, TOP)},
)
SHOTS['s1_layer'] = dict(
    pose='flat', view=FLAT_VIEW,
    parts=state(new=OUTER_F, old=POSTS_F),
    offsets=lift(OUTER_F, (0, -240, 0)),
    labels=[('B', part('B_uf', 0, -1, 1)), ('B', part('B_lf', 0, -1, 1)),
            ('D', part('D_rf', 1, -1, 0)), ('E', part('E_rf', 1, -1, 0))],
    no_arrow=['D_lf', 'D_mf', 'E_lf', 'E_mf'],
)
SHOTS['s2_glue'] = dict(
    pose='flat', view=FLAT_VIEW,
    parts=state(new=['D_lf', 'D_mf', 'D_rf', 'E_lf', 'E_mf', 'E_rf'], old=FRONT),
    fasteners=[(front('d250', 'laminate'), 'NEW', 110)],
    points={'zoom': pt(LX, -HD, 420)},
)
SHOTS['z2_leg'] = dict(
    pose='flat', view=FLAT_VIEW, res=(1400, 1400), line=1.3,
    parts=state(new=['D_rf', 'E_rf'], old=['C_rf', 'B_uf', 'B_lf']),
    fasteners=[(front('d250', 'laminate', LX), 'NEW', 90)],
    target=(LX, -HD + 20, 420), scale=1000,
)
SHOTS['s3_joints'] = dict(
    pose='flat', view=FLAT_VIEW,
    parts=state(old=FRONT),
    fasteners=[(front('d250', 'joint'), 'NEW', 120)],
    points={'zoom': pt(LX, -HD, UPC)},
)
SHOTS['z3_joint'] = dict(
    pose='flat', view=(0.9, -1.0, 0.45), res=(1400, 1400), line=1.4,
    parts=state(old=['C_rf', 'B_uf', 'D_rf']),
    fasteners=[(lambda f: front('d250', 'joint', LX)(f) and f['head'][2] > 500, 'NEW', 90)],
    target=(LX, -HD + 40, UPC), scale=520,
)

# ---- joining the frames, bench standing ----
SHOTS['s4_upper'] = dict(
    parts=state(new=UPPER, old=FRAMES),
    offsets=lift(UPPER, (0, 0, 320)),
    labels=[('F', part('F_u0', 0, -1, 1))],
    points={'zoom': pt(M.XR_X[-1], -HD, UPC)},
)
SHOTS['z4_joint'] = dict(
    view=(1.5, -2.2, 1.5), res=(1400, 1400), line=1.5,
    parts=state(new=['F_u5', 'F_u4'], old=['C_rf', 'D_rf', 'B_uf', 'C_rb', 'B_ub']),
    fasteners=[(lambda f: f['kind'] == 'd350' and f['head'][1] < 0 and f['step'] == 'upper'
                and f['head'][0] > 500, 'NEW', 70)],
    target=(850, -HD + 80, UPC), scale=760,
)
SHOTS['s5_lower'] = dict(
    parts=state(new=LOWER, old=FRAMES + UPPER),
    offsets=lift(LOWER, (0, 0, 170)),
    labels=[('F', part('F_l5', 0, -1, 1))],
)
SHOTS['s6_shelf'] = dict(
    parts=state(new=SHELF, old=FRAMES + UPPER + LOWER),
    offsets=lift(SHELF, (0, -820, 0)),
    labels=[('G', part(g, 0.6, -1, 1)) for g in SHELF],
)
if ENDS:
  SHOTS['s7_ends'] = dict(
    parts=state(new=ENDS, old=FRAMES + UPPER + LOWER + SHELF),
    offsets={'H_l': (-330, 0, 0), 'H_r': (330, 0, 0)},
    labels=[('H', part('H_r', 1, 0, 0.6)), ('H', part('H_l', -1, -0.6, 0.6))],
)
if REAR:
  SHOTS['s8_rear'] = dict(
    view=BACK_VIEW,
    parts=state(new=REAR, old=FRAMES + UPPER + LOWER + SHELF + ENDS),
    offsets={'J': (0, 360, 0)},
    labels=[('J', part('J', 0.3, 1, 1))],
)
if BACKB:
    SHOTS['s7_back'] = dict(
        view=BACK_VIEW,
        parts=state(new=BACKB, old=FRAMES + UPPER + LOWER + SHELF),
        offsets=lift(BACKB, (0, 360, 0)),
        labels=[('K', part(k, 0.3, 1, 1)) for k in BACKB],
    )
if TOPS:
    SHOTS['s9_top'] = dict(
        parts=state(new=TOPS, old=[i for i in IDS if i not in TOPS]),
        offsets={'A': (0, 0, 330)},
        labels=[('A', part('A', 0.7, -1, 1))],
    )
SHOTS['s10_done'] = dict(parts=state(new=IDS), res=(2400, 1700))
SHOTS['s0_frame'] = dict(parts=state(new=FRAMES + UPPER + LOWER), res=(2400, 1600))

# ---- one picture per part for the parts page ----
for letter, pid, view in ([('A', 'A', None)] if TOPS else []) + [('B', 'B_uf', None), ('C', 'C_lf', None), ('D', 'D_lf', None),
                          ('E', 'E_lf', None), ('F', 'F_u0', None), ('G', SHELF[-1], None)]\
        + ([('H', 'H_r', None)] if ENDS else []) + ([('J', 'J', BACK_VIEW)] if REAR else []):
    SHOTS[f'part_{letter}'] = dict(parts=state(new=[pid]), res=(900, 700), line=0.9, margin=1.05,
                                   **({'view': view} if view else {}))

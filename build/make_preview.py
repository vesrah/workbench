"""Write preview.html: an interactive 3D view, cut list and hardware list straight from model.py.

python3 build/make_preview.py
"""
import json
from pathlib import Path
import model as M

OUT = Path(__file__).resolve().parent.parent / 'preview.html'

NAMES = {'B': 'Long rail', 'C': 'Post', 'D': 'Spacer', 'E': 'Foot', 'F': 'Cross rail',
         'G': 'Shelf', 'H': 'End panel', 'J': 'Rear brace', 'K': 'Back board', 'L': 'Back panel', 'M': 'Shelf support', 'A': 'Top', 'N': 'Side board'}
USE = {'d250': 'rail-to-leg joints (4 each), laminating feet and spacers to the posts' + (', and the two back boards' if M.BACK_BOARDS else ''),
       'd350': 'through the long rails into the cross rail ends',
       'd158': 'shelf' + (', end panels' if M.END_PANELS else '') + (', back panel' if M.BACK_PANEL and M.T_BACK >= 0.25 else '') + (' and rear brace' if M.OUTSIDE_PLY else '') + (', and down through the top (countersink and pilot the MDF)' if M.TOP else ''),
       'p075': 'back panel into the three back legs, with glue on the legs'}

def outline(p):
    """Plan outline of a sheet with rectangular notches on its long edges, centred, counter-clockwise."""
    (L, W, _), (cx, cy, _) = p['size'], p['centre']
    e = 0.5
    def side(edge):
        out = []
        for x0, x1, y0, y1 in p['notches']:
            x0, x1, y0, y1 = x0 - cx, x1 - cx, y0 - cy, y1 - cy
            if edge < 0 and y0 <= -W / 2 + e:
                out.append((x0, x1, y1))
            if edge > 0 and y1 >= W / 2 - e:
                out.append((x0, x1, y0))
        return sorted(out)
    pts = []
    bot = side(-1)
    if not bot or bot[0][0] > -L / 2 + e:
        pts.append((-L / 2, -W / 2))
    for x0, x1, y in bot:
        if x0 > -L / 2 + e:
            pts += [(x0, -W / 2)]
        pts += [(max(x0, -L / 2), y), (min(x1, L / 2), y)]
        if x1 < L / 2 - e:
            pts += [(x1, -W / 2)]
    if not bot or bot[-1][1] < L / 2 - e:
        pts.append((L / 2, -W / 2))
    top = side(1)[::-1]
    if not top or top[0][1] < L / 2 - e:
        pts.append((L / 2, W / 2))
    for x0, x1, y in top:
        if x1 < L / 2 - e:
            pts += [(x1, W / 2)]
        pts += [(min(x1, L / 2), y), (max(x0, -L / 2), y)]
        if x0 > -L / 2 + e:
            pts += [(x0, W / 2)]
    if not top or top[-1][0] > -L / 2 + e:
        pts.append((-L / 2, W / 2))
    return [[round(a, 2), round(b, 2)] for a, b in pts]


parts = [dict(id=p['id'], l=p['letter'], k=p['kind'], s=p['size'], c=p['centre'],
              o=outline(p) if p.get('notches') else None) for p in M.parts()]
screws = [dict(k=f['kind'], h=f['head'], d=f['dir'], L=M.SCREW[f['kind']][0], r=M.SCREW[f['kind']][1] / 2)
          for f in M.fasteners()]

cuts = {}
for p in M.parts():
    if p['kind'] == 'pine':
        L = round(max(p['size']) / M.IN, 3)
        cuts.setdefault((p['letter'], L), 0)
        cuts[(p['letter'], L)] += 1
cut_rows = [dict(l=l, name=NAMES[l], len=M.frac(L), n=n) for (l, L), n in sorted(cuts.items())]
boards = [dict(n=pl['count'], cuts=[[l, v] for l, v in pl['cuts']],
               off=M.frac(M.BOARD - sum(v for _, v in pl['cuts']) - M.KERF * (len(pl['cuts']) - 1)))
          for pl in M.PINE_PLAN]
ply = [dict(sheet=pl['sheet'], W=pl['size'][0], H=pl['size'][1],
            cuts=[dict(l=l, a=a, b=b, t=f'{M.frac(a)} × {M.frac(b)}', o=[[x / M.IN + a / 2, y / M.IN + b / 2] for x, y in outline(next(q for q in M.parts() if q['id'] == 'G'))] if l == 'G' and M.SHELF_ONE_PIECE else None) for l, a, b in pl['cuts']]) for pl in M.PLY_PLAN]
counts = M.audit()['counts']
hw = [dict(k=k, name=M.SCREW[k][3], n=counts[k], use=USE[k]) for k in ('d350', 'd250', 'd158', 'p075') if k in counts]
audit = M.audit()

DATA = dict(parts=parts, screws=screws, cuts=cut_rows, boards=boards, ply=ply, hw=hw,
            names=NAMES, nboards=sum(pl['count'] for pl in M.PINE_PLAN),
            problems=audit['problems'], gap=audit['min_shaft_gap_mm'])

html = (Path(__file__).resolve().parent / 'preview.template.html').read_text()
# ---- plywood note ----
ply_note = 'one 4 × 8 ft sheet for the shelf and both end panels'
ply_note += f'. The shelf is one piece, notched {M.frac(M.NOTCH_W)} wide × {M.frac(M.NOTCH_D)} deep at the centre of both long edges'
ply_note += f', and {M.frac(M.NOTCH_E)} × {M.frac(M.NOTCH_D)} at all four corners round the end legs'
ply_note += f'. The back panel <b>L</b> is two {M.frac(M.HALF_L)} × {M.frac(M.BACK_PANEL_H)} halves from the 5 × 5 ft sheet of 15/32″ on hand, meeting on the middle leg'
ply_note += (f'. The left end panel <b>H</b> is {M.frac(M.END_H)} tall × {M.frac(M.END_D)} wide, from the bottom of the shelf to the top of the frame'
             ', wide enough to cover the ends of the back boards')
ply_note += f'. The right one is {M.frac(M.BACK_PANEL_H)} tall, recessed between the side boards'
ply_note += (f'. The top <b>A</b> is 3/4″ MDF, {M.frac(M.TOP_L)} × {M.frac(M.TOP_D)}: flush with the back, the right side boards and the left end panel, '
             f'overhanging the front by {M.frac(M.FRONT_OVER)}')

# ---- build steps, each drawn from the model: the parts fitted so far, with this step's parts in red ----
# Written for the current settings; check them again if you change any of these.
assert (M.SHELF_ONE_PIECE, M.SHELF_TO_ENDS, M.BACK_BOARDS, M.BACK_PANEL, M.BACK_HALVES,
        M.END_PANELS, M.SIDE_BOARDS, M.TOP, M.OUTSIDE_PLY) == (True,) * 8 + (False,), 'rewrite STEPS for these settings'
IDS = [q['id'] for q in M.parts()]
def pick(*pre, side=''):
    return [i for i in IDS if i.startswith(pre) and i.endswith(side)]
STEPS = [
    ('Build the back frame', 'back', pick('C_', 'D_', 'E_', side='b') + ['B_ub', 'B_lb'],
     'Lay three posts <b>C</b> flat, the end ones flush with the ends of the rails. Lay the outer layer on top: '
     'foot <b>E</b>, lower long rail <b>B</b>, spacer <b>D</b> and upper long rail <b>B</b>, butted end to end up each post. '
     'Glue everything. Drive four 2½″ screws through each rail into each post, in a square 1¾″ apart, and 2½″ screws through the feet and spacers.'),
    ('Build the front frame, but leave its upper rail off', 'iso', pick('C_', 'D_', 'E_', side='f') + ['B_lf'],
     'Same as the back, with posts, feet, spacers and the lower rail. Leave the front upper rail off for now: the one-piece shelf goes in through that gap.'),
    ('Join them with the lower cross rails', 'iso', pick('F_l'),
     'Stand both frames up, 22″ apart outside to outside. Fit six lower cross rails <b>F</b>: at each end leg, either side of the middle legs, '
     'and halfway along each bay. Drive two 3½″ screws through the long rail into each end of each cross rail.'),
    ('Add the shelf supports', 'iso', pick('M_'),
     'Lay a 16″ 2×4 <b>M</b> flat between the front and back legs at each end, its top level with the top of the lower rails. '
     'Hold it with three 2½″ screws through the end cross rail into its edge. These carry the shelf out to the ends.'),
    ('Drop in the shelf', 'iso', ['G'],
     'Tilt the one-piece shelf <b>G</b>, back edge first, under the back upper rail and lower it in through the open front. '
     'The centre notches go round the middle legs and the corner notches round the end legs. Don\'t screw it down yet.'),
    ('Close the top of the frame', 'iso', ['B_uf'] + pick('F_u'),
     'Screw on the front upper rail <b>B</b>, four 2½″ screws into each post. Fit the six upper cross rails <b>F</b> with two 3½″ screws into each end. '
     'Square the frame so the diagonals are equal, then screw the shelf down into the lower cross rails and supports with 1-5/8″ screws.'),
    ('Fit the back boards', 'back', pick('K_'),
     'Screw one 90″ back board <b>K</b> across the back legs with its bottom level with the top of the shelf, two 2½″ screws per leg. '
     'Double the other over the back upper rail, screwed through into it in pairs. Together they hold the bench 1½″ off the wall, above the 7″ molding.'),
    ('Fit the back panel', 'back', pick('L_'),
     'Check the frame is still square. Glue and screw the two 45″ halves <b>L</b> onto the back legs in the gap between the back boards, '
     'butting on the middle leg, with 1-5/8″ screws. The panel now holds the frame square along its length.'),
    ('Fit the left end panel', 'back', ['H_l'],
     f'Glue and screw the {M.frac(M.END_H)} × {M.frac(M.END_D)} end panel <b>H</b> onto the left end legs, from the bottom of the shelf to the frame top, '
     'covering the ends of the back boards. Use 1-5/8″ screws.'),
    ('Fit the right side boards', 'iso', pick('N_'),
     'Screw two 23½″ side boards <b>N</b> across the right end legs: one with its bottom level with the top of the shelf, one flush with the frame top. '
     'Use four 2½″ screws each. Like the back boards, they space the bench off the right wall, above the molding.'),
    ('Fit the right end panel', 'iso', ['H_r'],
     f'Glue and screw the {M.frac(M.BACK_PANEL_H)} × {M.frac(M.END_D)} panel <b>H</b> onto the right end legs, in the gap between the side boards, with 1-5/8″ screws. '
     'With the back panel and the left end, the frame is now square in both directions.'),
    ('Put the top on', 'iso', ['A'],
     f'Lay the {M.frac(M.TOP_L)} × {M.frac(M.TOP_D)} MDF top <b>A</b> flush with the back and both ends. It overhangs the front by {M.frac(M.FRONT_OVER)}. '
     'Pilot and countersink, then screw down into the upper rails, cross rails and the upper side board with 1-5/8″ screws. Keep screws at least 1″ from the edges, where MDF splits.'),
]
_seen = [i for _, _, ids, _ in STEPS for i in ids]
assert sorted(_seen) == sorted(IDS), ('every part in exactly one step', set(IDS) ^ set(_seen))
DATA['steps'] = [dict(t=t, v=v, add=ids, x=x) for t, v, ids, x in STEPS]
html = html.replace('/*DATA*/null', json.dumps(DATA, separators=(',', ':')))
html = html.replace('{{PLY_NOTE}}', ply_note)
html = html.replace('{{FRAME}}', f'{M.frac(M.LENGTH)} × {M.frac(M.DEPTH)} × {M.frac(M.FRAME_TOP)}')
html = html.replace('{{TOPLINE}}', f'With the 3/4″ MDF top: {M.frac(M.TOP_L)} × {M.frac(M.TOP_D)} × {M.frac(M.FRAME_TOP + M.T_TOP)} high overall.' if M.TOP else 'Ready for your top.')
OUT.write_text(html)
print('wrote', OUT, len(html), 'bytes;', 'audit clean' if not audit['problems'] else audit['problems'])

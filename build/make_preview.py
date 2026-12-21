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
html = html.replace('/*DATA*/null', json.dumps(DATA, separators=(',', ':')))
if M.OUTSIDE_PLY:
    ply_note, last = 'one 4 × 8 ft sheet and one 2 × 4 ft project panel', 'Drop in the two shelf panels <b>G</b>, then the end panels <b>H</b> and the rear brace <b>J</b>, which square the frame.'
else:
    ply_note, last = ('one 4 × 8 ft sheet for the shelf and both end panels' if M.END_PANELS else 'one 4 × 8 ft sheet for the shelf'), 'Square the frame (equal diagonals), then drop in the two shelf panels <b>G</b> and screw them down. With no end panels or rear brace, the shelves and screwed joints are all that keep it square.'
if M.SHELF_ONE_PIECE:
    last = ((f'First screw a flat 16″ 2×4 <b>M</b> between the end posts at each end, its top level with the lower rails, with three 2½″ screws through the end cross rail into its edge. ' if M.SHELF_TO_ENDS else '')
            + 'The one-piece shelf <b>G</b> drops in from the top, but only before the front upper long rail <b>B</b> goes on. '
            'So build the front frame without its upper rail, join the frames with the lower cross rails, then lower the shelf in, back edge first and tilted, under the back upper rail. '
            'Its notches slide down round the middle legs. Then screw on the front upper rail and fit the upper cross rails. '
            'Square the frame (equal diagonals) before screwing the shelf down.')
    ply_note += f'. The shelf is one piece, notched {M.frac(M.NOTCH_W)} wide × {M.frac(M.NOTCH_D)} deep at the centre of both long edges'
    if M.SHELF_TO_ENDS:
        ply_note += f', and {M.frac(M.NOTCH_E)} × {M.frac(M.NOTCH_D)} at all four corners round the end legs'
if M.BACK_BOARDS:
    last += (' Then screw the back boards <b>K</b> to the back face: one sitting level with the top of the shelf, into the three back legs, '
             'and one doubled over the back upper rail, screwed through into it in pairs.')
if M.BACK_PANEL:
    if M.BACK_HALVES:
        ply_note += f'. The back panel <b>L</b> is two {M.frac(M.HALF_L)} × {M.frac(M.BACK_PANEL_H)} halves from the 5 × 5 ft sheet of 15/32″ on hand, meeting on the middle leg'
    else:
        ply_note += f'. Plus one 4 × 8 ft sheet of 1/8″ ply for the back panel <b>L</b>, {M.frac(M.RAIL)} × {M.frac(M.BACK_PANEL_H)}'
    last += (' Then glue and screw the back panel <b>L</b> onto the back legs, in the gap between the two back boards' + (', the two halves butting on the middle leg' if M.BACK_HALVES else '') + '. '
             'Fit it with the frame square: once on, it holds the frame square along its length.')
if M.END_PANELS:
    ply_note += (f'. The left end panel <b>H</b> is {M.frac(M.END_H)} tall × {M.frac(M.END_D)} wide, from the bottom of the shelf to the top of the frame'
                 + (', wide enough to cover the ends of the back boards' if M.BACK_BOARDS else ''))
    if M.SIDE_BOARDS:
        ply_note += f'. The right one is {M.frac(M.BACK_PANEL_H)} tall, recessed between the side boards'
    last += ' Then the end panels <b>H</b>, glued and screwed into the end legs. With the back panel, they hold the frame square in both directions.'
if M.SIDE_BOARDS:
    last += (' On the right end, screw the two side boards <b>N</b> across the end legs, one level with the top of the shelf and one flush with the frame top, '
             'with the right end panel between them. Like the back boards, they hold the bench 1½″ off the wall, above the 7″ molding.')
if M.TOP:
    ply_note += (f'. The top <b>A</b> is 3/4″ MDF, {M.frac(M.TOP_L)} × {M.frac(M.TOP_D)}: flush with the back, the right side boards and the left end panel, '
                 f'overhanging the front by {M.frac(M.FRONT_OVER)}')
    last += (' Put the top <b>A</b> on last, flush at the back and both ends. Pilot and countersink every screw: MDF splits near its edges, '
             'so keep screws at least 1″ in.')
html = html.replace('{{PLY_NOTE}}', ply_note).replace('{{BUILD_LAST}}', last)
html = html.replace('{{FRAME}}', f'{M.frac(M.LENGTH)} × {M.frac(M.DEPTH)} × {M.frac(M.FRAME_TOP)}')
html = html.replace('{{TOPLINE}}', f'With the 3/4″ MDF top: {M.frac(M.TOP_L)} × {M.frac(M.TOP_D)} × {M.frac(M.FRAME_TOP + M.T_TOP)} high overall.' if M.TOP else 'Ready for your top.')
OUT.write_text(html)
print('wrote', OUT, len(html), 'bytes;', 'audit clean' if not audit['problems'] else audit['problems'])

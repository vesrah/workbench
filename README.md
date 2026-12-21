# Workbench, 92″ three-leg-pair version

A 92 in workbench with a 2×4 frame, held together with deck screws and glue. It has three pairs of legs, a one-piece plywood shelf, plywood end panels, a plywood back and a 3/4 in MDF top. There are no casters.

This is adapted from [mikecann/workbench](https://github.com/mikecann/workbench), a 1600 × 900 mm metric bench with casters, bolts and an 18 mm ply top. The original has a short build video: [I got Opus 5.5 to plan my first proper woodworking project](https://youtube.com/shorts/RM9BaDnaoLQ).

**[Open the 3D preview](preview.html)** (download it and open it in a browser). Turn the model, hide the plywood or show every screw, and tap a part to name it. It also has the cutting plans, screw list and build order.

> The build guide PDF, `cover.png`, `renders/` and `workbench.blend` still show the original metric bench. They haven't been regenerated for this version yet. Use the preview and `python3 build/model.py` for this one.

## Overall size

- Overall: 92-15/16 in long × 25 in deep × 36-3/4 in high
- Top: 3/4 in MDF, 92-15/16 × 25 in. Flush with the back and the end panels, overhanging the front by 1-1/2 in
- Frame: 92 × 22 in, 36 in to the top of the rails. With the end panels and back boards it is 92-15/16 × 23-1/2 in

## What you need

- 13 × 2×4 at 8 ft
- One 4 × 8 ft sheet of 15/32 in ("1/2 in") plywood: the shelf and both end panels
- One 5 × 5 ft sheet of 15/32 in plywood (already on hand): the two back panel halves
- One 4 × 8 ft sheet of 3/4 in MDF: the top
- Screws, plus about 10% spare:
  - 48 × #10 × 3-1/2 in deck screws: through the long rails into the cross rail ends
  - 106 × #9 × 2-1/2 in deck screws: rail-to-leg joints, laminating the legs, the back boards and shelf supports
  - 142 × #8 × 1-5/8 in deck screws: shelf, end panels, back panel and top
- Exterior wood glue

## Parts

| Part | What | Size | Qty |
|---|---|---|---|
| B | Long rail | 2×4, 92 in | 4 |
| C | Post | 2×4, 36 in | 6 |
| D | Spacer | 2×4, 25-1/2 in | 6 |
| E | Foot | 2×4, 3-1/2 in | 6 |
| F | Cross rail | 2×4, 19 in | 12 |
| K | Back board | 2×4, 92 in | 2 |
| M | Shelf support | 2×4, 16 in, laid flat | 2 |
| A | Top | 3/4 MDF, 92-15/16 × 25 in | 1 |
| G | Shelf | 15/32 ply, 92 × 22 in, notched round all six legs | 1 |
| H | End panel | 15/32 ply, 29 × 23-1/2 in | 2 |
| L | Back panel half | 15/32 ply, 46 × 21-1/2 in | 2 |

## How it's built

Each leg is two layers of 2×4: a full-height post, with a foot and a spacer outside it. The long rails sit in the gaps in that outer layer, at 3-1/2 in and 32-1/2 in off the floor. Each rail is glued and held to each post with four 2-1/2 in screws in a square. Six cross rails per level are screwed between the front and back frames: two at each end leg, two either side of the middle leg, and two mid-bay.

The shelf is one piece of ply. It is notched round the middle legs and at all four corners round the end legs, so it runs out flush with the ends. Flat 2×4 supports between the end posts carry its ends.

On the back, one 2×4 runs along the shelf line and a second is doubled onto the back upper rail. The back panel fills the gap between them. It is two 46 in halves of 15/32 in ply, cut from a 5 × 5 ft sheet, that butt together on the middle leg; each edge gets its own column of screws. Plywood end panels cover each end from the bottom of the shelf to the top. The MDF top is screwed down into both upper long rails and every upper cross rail. Pilot and countersink each screw, and keep them at least 1 in from the edges, because MDF splits.

### Order that matters

The one-piece shelf can only go in from the top, before the **front upper long rail** is fitted. Build the front frame without its upper rail. Join the frames with the lower cross rails, and screw in the end shelf supports. Then lower the shelf in, back edge first and tilted, under the back upper rail; its notches slide down round the legs. Fit the front upper rail and the upper cross rails, square the frame, and screw the shelf down. The back boards, back panel and end panels go on next, and the top last.

## Making changes

Every size and option lives in `build/model.py`, written in inches. Switches near the top turn parts on and off:

| Setting | What it does |
|---|---|
| `LENGTH`, `DEPTH`, `FRAME_TOP` | Outside size of the pine frame and its height |
| `LOW_Z` | Height of the lower rail, which sets the foot and shelf height |
| `SHELF_ONE_PIECE` | One notched shelf, or two panels that slide in from the front |
| `SHELF_TO_ENDS` | Shelf runs out to the outside of the end legs, on flat supports |
| `BACK_BOARDS` | The two 2×4s on the back |
| `BACK_PANEL`, `T_BACK`, `BACK_HALVES` | The back panel, its thickness, and whether it is two halves meeting on the middle leg |
| `END_PANELS` | The plywood end panels |
| `TOP`, `T_TOP`, `TOP_D` | The MDF top, its thickness and depth. It sits flush at the back and sides and overhangs the front |
| `OUTSIDE_PLY` | The original plywood rear brace. It can't be used with the back boards |

| File | What it does |
|---|---|
| `build/model.py` | All part sizes, screw positions, the 2×4 and plywood cutting plans, and a clash check. Run `python3 build/model.py` to check that no parts overlap, every screw tip ends in timber, and the cut list matches the parts. |
| `build/make_preview.py` | Writes `preview.html` from the model. Run `python3 build/make_preview.py` after any change. |
| `build/render.py` | Draws the guide's line-art renders in Blender 5.2 with Freestyle. Run `blender -b --factory-startup --python build/render.py`. Not yet run for this version. |
| `build/shots.py` | Camera angles and highlighted parts for each render. |
| `build/make_pages.py` | Builds the A4 guide pages as SVG in `pages/`. Its text still describes the original bench. |
| `build/snap.sh` | Prints the pages to the PDF with headless Chrome. macOS paths. |

## A word of caution

This is a DIY bench for general jobs. Nobody has load-tested it. Don't stand on it, and check the joints before mounting a big vice or machine. If you use pressure-treated lumber, wear a mask when cutting and don't burn the offcuts.

## License

The code is under the [MIT License](LICENSE). The build guide, renders and model are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), from the original by Mike Cann at [mikecann/workbench](https://github.com/mikecann/workbench). You can share and adapt them, including commercially, as long as you credit the original.

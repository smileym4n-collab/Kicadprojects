"""DRC for several boards drawn in one .kicad_pcb (POWER, AMP and CONTROL here).

KiCad cannot know that two connectors are joined by a cable, so every net that
crosses between boards appears as an "unconnected item". This script runs the
normal KiCad DRC and then:

- finds each board outline on Edge.Cuts and names it after the schematic sheet
  that owns most of the footprints inside it;
- for every net, counts the boards its pads sit on (N);
- accepts exactly N - 1 cross-board ratsnest links on that net as the cable;
- reports everything else: any further unconnected item on that net (a real
  break on one board, even if KiCad drew it as a cross-board link), every
  unconnected item on other nets, items whose end is off every board
  (parts not placed yet), and all non-connection violations.

Nothing in the design is changed. Exit status is 0 only when there are no
real unconnected items and no error-severity violations.

Usage (KiCad's bundled Python, which provides pcbnew):

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 \
        tools/drc_multiboard.py TPA3250PFFB.kicad_pcb [--json drc.json]

--json keeps KiCad's full DRC report at the given path.
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import tempfile

import pcbnew

KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pcb")
    ap.add_argument("--json", help="keep KiCad's DRC JSON report here")
    args = ap.parse_args()

    js = args.json or os.path.join(tempfile.mkdtemp(), "drc.json")
    subprocess.run(
        [KICAD_CLI, "pcb", "drc", "--severity-all", "--format", "json", "-o", js, args.pcb],
        check=True,
        capture_output=True,
    )

    board = pcbnew.LoadBoard(args.pcb)
    polys = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(polys, False)
    outlines = [polys.Outline(i) for i in range(polys.OutlineCount())]

    def board_at(x, y):
        p = pcbnew.VECTOR2I(int(round(x * 1e6)), int(round(y * 1e6)))
        for i, o in enumerate(outlines):
            if o.PointInside(p) or o.PointOnEdge(p):
                return i
        return None

    # Name each outline after the top-level sheet owning most footprints in it,
    # and record which boards each net's pads are on.
    sheet_votes = collections.defaultdict(collections.Counter)
    net_boards = collections.defaultdict(set)
    for fp in board.GetFootprints():
        pos = fp.GetPosition()
        bi = board_at(pos.x / 1e6, pos.y / 1e6)
        parts = [s for s in fp.GetSheetname().split("/") if s]
        if bi is not None and parts:
            sheet_votes[bi][parts[0]] += 1
        for pad in fp.Pads():
            net = pad.GetNetname()
            if not net:
                continue
            q = pad.GetPosition()
            pb = board_at(q.x / 1e6, q.y / 1e6)
            if pb is not None:
                net_boards[net].add(pb)

    def name(bi):
        if bi is None:
            return "OFF-BOARD"
        votes = sheet_votes.get(bi)
        if votes:
            return votes.most_common(1)[0][0]
        bb = outlines[bi].BBox()
        return "board@(%.0f,%.0f)" % (bb.GetX() / 1e6, bb.GetY() / 1e6)

    def item_board(item):
        return board_at(item["pos"]["x"], item["pos"]["y"])

    def short(item):
        return item["description"].split(" of ")[-1].split(" on ")[0]

    report = json.load(open(js))
    by_net = collections.defaultdict(list)
    for v in report["unconnected_items"]:
        net = v["items"][0]["description"].split("[", 1)[1].split("]", 1)[0]
        by_net[net].append(v)

    cables, real = [], []
    for net, items in by_net.items():
        allowed = max(len(net_boards.get(net, ())) - 1, 0)
        cross = [
            v for v in items
            if None not in (item_board(v["items"][0]), item_board(v["items"][1]))
            and item_board(v["items"][0]) != item_board(v["items"][1])
        ]
        if allowed and len(items) <= allowed and len(cross) == len(items):
            cables.extend((net, v) for v in items)
        else:
            note = f"  (cross-board net: {len(items)} links, {allowed} expected)" if allowed else ""
            real.extend((net, v, note) for v in items)

    cable_nets = sorted({n for n, _ in cables})
    print(f"Cable links accepted: {len(cables)} ({len(cable_nets)} nets)")
    for net in cable_nets:
        print(f"    {net} -> {', '.join(sorted(name(b) for b in net_boards[net]))}")

    print(f"\nReal unconnected items: {len(real)}")
    counts = collections.Counter(name(item_board(v["items"][0])) for _, v, _ in real)
    for where, n in sorted(counts.items()):
        print(f"    {where}: {n}")
    for net, v, note in sorted(real, key=lambda r: (name(item_board(r[1]["items"][0])), r[0])):
        a, c = v["items"]
        print(f"    [{name(item_board(a))}] {net}: {short(a)} -> {short(c)}{note}")

    vio = report["violations"]
    errors = [x for x in vio if x["severity"] == "error"]
    print(f"\nOther violations: {len(vio)} ({len(errors)} errors)")
    for kind, n in collections.Counter(x["type"] for x in vio).most_common():
        print(f"    {kind}: {n}")

    sys.exit(1 if real or errors else 0)


if __name__ == "__main__":
    main()

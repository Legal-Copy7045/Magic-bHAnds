#!/usr/bin/env python3
"""Import a Freerouting .ses (Specctra session) into a .kicad_pcb, headless.

KiCad 7's pcbnew.ImportSpecctraSES only works inside the editor, so this reads
the session's wires and vias and adds them as tracks and vias. (This board has
no copper pours: nothing to refill.)

Usage: import_ses.py board.kicad_pcb board.ses
"""

from __future__ import annotations

import re
import sys

import pcbnew


def tokens(text: str):
    for m in re.finditer(r'\(|\)|"[^"]*"|[^\s()]+', text):
        yield m.group(0)


def parse(text: str):
    stack: list[list] = [[]]
    for tok in tokens(text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(tok.strip('"'))
    return stack[0][0]


def find(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def main(pcb_path: str, ses_path: str) -> None:
    board = pcbnew.LoadBoard(pcb_path)
    session = parse(open(ses_path).read())
    routes = find(session, "routes")[0]
    res = find(routes, "resolution")[0]
    scale = {"um": 1000, "mm": 1_000_000, "mil": 25_400}[res[1]] / int(res[2])  # session units -> nm

    def pos(x: str, y: str) -> pcbnew.VECTOR2I:
        return pcbnew.VECTOR2I(int(round(float(x) * scale)), int(round(-float(y) * scale)))

    layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    vias_size = {}
    for ps in find(find(routes, "library_out")[0], "padstack"):
        m = re.search(r"_(\d+):(\d+)_um", ps[1])
        if m:
            vias_size[ps[1]] = (int(m.group(1)) * 1000, int(m.group(2)) * 1000)

    # Drop any existing tracks so re-running is safe (locked, hand-placed stubs stay).
    for t in list(board.GetTracks()):
        if not t.IsLocked():
            board.Remove(t)

    n_tracks = n_vias = 0
    for net_node in find(find(routes, "network_out")[0], "net"):
        net = board.FindNet(net_node[1])
        if net is None:
            raise SystemExit(f"net {net_node[1]} not on the board")
        for wire in find(net_node, "wire"):
            path = find(wire, "path")[0]
            layer, width, coords = path[1], int(float(path[2]) * scale), path[3:]
            pts = [pos(coords[i], coords[i + 1]) for i in range(0, len(coords) - 1, 2)]
            for a, b in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(a)
                t.SetEnd(b)
                t.SetWidth(width)
                t.SetLayer(layers[layer])
                t.SetNet(net)
                board.Add(t)
                n_tracks += 1
        for via in find(net_node, "via"):
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pos(via[2], via[3]))
            size, drill = vias_size.get(via[1], (600_000, 300_000))
            v.SetWidth(size)
            v.SetDrill(drill)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetNet(net)
            board.Add(v)
            n_vias += 1

    # Freerouting sometimes leaves a zero-length sliver where it meets a fixed track.
    for t in list(board.GetTracks()):
        if t.GetClass() == "PCB_TRACK" and t.GetLength() < pcbnew.FromMM(0.01):
            board.Remove(t)
            n_tracks -= 1

    # ...or a short spur with a loose end beside one.
    for _ in range(5):
        conn = board.GetConnectivity()
        conn.Build(board)
        loose = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and not t.IsLocked()
                 and t.GetLength() < pcbnew.FromMM(1.0) and conn.TestTrackEndpointDangling(t, False)]
        if not loose:
            break
        for t in loose:
            board.Remove(t)
            n_tracks -= 1

    board.Save(pcb_path)
    conn = board.GetConnectivity()
    conn.Build(board)
    print(f"imported {n_tracks} track segments and {n_vias} vias; "
          f"unrouted connections: {conn.GetUnconnectedCount(True)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

"""spice_export.py - Export an iot-wire netlist to a minimal SPICE .cir file.

Each component becomes a subcircuit stub and every net is recorded as a
node. The output is intentionally minimal and intended for inspection or
for feeding into a SPICE-compatible tool after hand-filling device models.

Usage:
    python spice_export.py sample.net export.cir
"""

from __future__ import annotations

import sys
from collections import defaultdict

from netlist import parse  # reuse the parser from netlist.py


def export(path: str, out: str) -> str:
    nodes, nets, _ = parse(path)
    node_names = sorted(nodes.keys())
    lines: list[str] = ["* iot-wire SPICE export", ".PARAM VCC=3.3"]

    # Declare a ground and a supply node.
    lines.append("VSUP VCC 0 DC 3.3")

    # Each node gets a placeholder resistor to ground.
    for nid in node_names:
        ntype = nodes[nid].type
        lines.append(f"R_{nid} {nid} 0 1k ; {ntype}")

    # Group terminals by net and tie them together with 0-ohm jumpers.
    net_members: dict[str, list[str]] = defaultdict(list)
    for net in nets:
        for term in net.terminals:
            net_members[net.id].append(term.split(".", 1)[0])

    for net_id, members in net_members.items():
        if len(members) < 2:
            continue
        anchor = members[0]
        for other in members[1:]:
            lines.append(f"R_{net_id}_{other} {anchor} {other} 0")

    lines.append(".END")
    text = "\n".join(lines) + "\n"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    return text


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else "sample.net"
    out = argv[2] if len(argv) > 2 else "export.cir"
    text = export(path, out)
    print(f"wrote {out}")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

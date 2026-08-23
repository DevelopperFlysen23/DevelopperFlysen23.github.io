"""netlist.py - Parse the iot-wire netlist format, build a connection
graph and simulate packet transmission between nodes.

Netlist format (see sample.net):
    NODE <id> <type> <pin> [<pin> ...]
    NET  <id> <node>.<pin> <node>.<pin> [ ... ]
    PACKET <src> <dst> <payload>

Usage:
    python netlist.py sample.net
"""

from __future__ import annotations

import sys
from collections import defaultdict, deque


class Node:
    def __init__(self, nid: str, ntype: str, pins: list[str]):
        self.id = nid
        self.type = ntype
        self.pins = pins

    def __repr__(self) -> str:
        return f"Node({self.id},{self.type},{self.pins})"


class Net:
    def __init__(self, nid: str, terminals: list[str]):
        # terminals look like "U1.p0"
        self.id = nid
        self.terminals = terminals

    @property
    def nodes(self) -> list[str]:
        return [t.split(".", 1)[0] for t in self.terminals]

    def __repr__(self) -> str:
        return f"Net({self.id},{self.terminals})"


class Packet:
    def __init__(self, src: str, dst: str, payload: str):
        self.src = src
        self.dst = dst
        self.payload = payload

    def __repr__(self) -> str:
        return f"Packet({self.src}->{self.dst}:{self.payload!r})"


def parse(path: str):
    nodes: dict[str, Node] = {}
    nets: list[Net] = []
    packets: list[Packet] = []
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            kw = parts[0].upper()
            if kw == "NODE" and len(parts) >= 3:
                nodes[parts[1]] = Node(parts[1], parts[2], parts[3:])
            elif kw == "NET" and len(parts) >= 3:
                nets.append(Net(parts[1], parts[2:]))
            elif kw == "PACKET" and len(parts) >= 4:
                payload = " ".join(parts[3:])
                if payload.startswith('"') and payload.endswith('"'):
                    payload = payload[1:-1]
                packets.append(Packet(parts[1], parts[2], payload))
    return nodes, nets, packets


def adjacency(nets: list[Net]) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for net in nets:
        ns = net.nodes
        for a in ns:
            for b in ns:
                if a != b:
                    adj[a].add(b)
    return adj


def reachable(adj: dict[str, set[str]], src: str, dst: str) -> bool:
    if src == dst:
        return True
    seen: set[str] = {src}
    queue: deque[str] = deque([src])
    while queue:
        cur = queue.popleft()
        for nb in adj.get(cur, ()):
            if nb == dst:
                return True
            if nb not in seen:
                seen.add(nb)
                queue.append(nb)
    return False


def simulate(packets: list[Packet], adj: dict[str, set[str]]) -> None:
    for p in packets:
        print(f"[PKT] {p.src} -> {p.dst} : \"{p.payload}\"")
        if p.src not in adj and p.src != p.dst:
            print("      [NACK] unknown source")
            continue
        if not reachable(adj, p.src, p.dst):
            print("      [NACK] no path")
            continue
        print(f"      [TX]  {p.src} drives net toward {p.dst}")
        print(f"      [RX]  {p.dst} receives frame")
        print(f"      [ACK] {p.src} <- {p.dst} ok")


def to_spice(nodes: dict[str, Node], nets: list[Net], out: str = "out.cir") -> str:
    """Minimal SPICE export: each node is a passive element wired on a net."""
    lines = ["* iot-wire netlist exported to SPICE-like format"]
    for nid, node in nodes.items():
        # Model every node as a 1k resistor to ground (placeholder device).
        lines.append(f"R_{nid} {nid} 0 1k ; {node.type}")
    for net in nets:
        # Tie each terminal's node name together with zero-ohm jumpers.
        for t in net.terminals[1:]:
            n = t.split(".", 1)[0]
            lines.append(f"R_{net.id}_{n} {net.terminals[0].split('.')[0]} {n} 0")
    lines.append(".END")
    text = "\n".join(lines) + "\n"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    return text


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else "sample.net"
    nodes, nets, packets = parse(path)
    print("=== Nodes ===")
    for n in nodes.values():
        print(f"  {n.id:6} type={n.type:12} pins={n.pins}")
    print("\n=== Nets ===")
    for net in nets:
        print(f"  {net.id:6} connects {net.nodes}")
    print("\n=== Simulation ===")
    simulate(packets, adjacency(nets))
    print("\n=== SPICE export ===")
    spice = to_spice(nodes, nets, "export.cir")
    print(spice)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

# iot-wire

A wired-node simulator in the spirit of an electronic design automation (EDA)
tool. A microcontroller (MCU U1) is connected to peripheral devices (sensor,
relay, LED, motor) through a textual netlist, and packets are exchanged over
the resulting connection graph.

This repository ships the existing browser frontend (index.html, css/, js/)
plus backend and firmware tooling that operate on the same netlist model.

## Netlist format

A netlist is a plain-text file with three statement types:

```
NODE <id> <type> <pin> [<pin> ...]
NET  <id> <node>.<pin> <node>.<pin> [ ... ]
PACKET <src> <dst> <payload>
```

* `NODE` declares a component and its pins (e.g. `NODE U1 MCU p0 p1 p2 p3`).
* `NET` joins one or more `node.pin` terminals onto a shared wire.
* `PACKET` declares a frame to simulate from a source node to a destination.

Lines beginning with `#` are comments. See `c/sample.net` and
`python/sample.net` for a complete example.

## C tooling

Build and run the netlist printer:

```
cd c
cc -std=c99 -O2 -o netlist netlist.c
./netlist sample.net
```

Build and run the packet simulator (BFS path lookup + TX/ACK trace):

```
cc -std=c99 -O2 -o sim sim.c
./sim sample.net
```

## Python tooling

The Python module mirrors the C tools and adds SPICE export:

```
cd python
python netlist.py sample.net
python spice_export.py sample.net export.cir
```

`spice_export.py` writes a minimal SPICE `.cir` file where each component is a
placeholder element and each net is tied together with zero-ohm jumpers.

## Verilog model

`verilog/node.v` is a synthesizable clocked device node with packet
input/output registers and a one-cycle acknowledge. It can be used as the
hardware counterpart to the simulated packets.

## Repository layout

```
iot-wire/
  c/            netlist.c, sim.c, sample.net
  python/       netlist.py, spice_export.py, sample.net
  verilog/      node.v
  index.html    existing frontend
  css/ js/      existing frontend assets
```

## License

MIT - see LICENSE.

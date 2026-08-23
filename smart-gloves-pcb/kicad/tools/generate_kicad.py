import re, uuid, os, math

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FP_DIR = os.path.join(BASE, "fp")

def S(*parts):
    out = []
    for p in parts:
        if isinstance(p, list):
            out.append(S(*p))
        elif isinstance(p, str):
            if p.startswith('"') and p.endswith('"') and len(p) >= 2:
                out.append(p)
            elif re.fullmatch(r"[-+]?[0-9]*\.?[0-9]+", p) or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", p):
                out.append(p)
            else:
                out.append('"' + p.replace('"', '\\"') + '"')
        else:
            out.append(str(p))
    return "(" + " ".join(out) + ")"

def Q(s):
    return '"' + str(s) + '"'

def FX(size=1.27):
    return ["effects", ["font", ["size", str(size), str(size)]]]

def FXH(size=1.27):
    return ["effects", ["font", ["size", str(size), str(size)]], ["hide", "yes"]]

# ------------------------------------------------------------------ symbols
SYMS = {}
SYMS["smartgloves:R"] = dict(rect=(-1.016, -2.54, 1.016, 2.54),
    pins=[("1", "~", 0, 3.81, 270, "passive"), ("2", "~", 0, -3.81, 90, "passive")], ref="R")
SYMS["smartgloves:C"] = dict(rect=(-1.016, -2.54, 1.016, 2.54),
    pins=[("1", "~", 0, 3.81, 270, "passive"), ("2", "~", 0, -3.81, 90, "passive")], ref="C")
SYMS["smartgloves:LED"] = dict(rect=(-1.016, -2.54, 1.016, 2.54),
    pins=[("1", "A", 0, 3.81, 270, "passive"), ("2", "K", 0, -3.81, 90, "passive")], ref="D")
SYMS["smartgloves:SW_PUSH"] = dict(rect=(-2.54, -2.54, 2.54, 2.54),
    pins=[("1", "1", -3.81, 0, 180, "passive"), ("2", "2", 3.81, 0, 0, "passive")], ref="SW")
SYMS["smartgloves:SW_SPST"] = dict(rect=(-2.54, -2.54, 2.54, 2.54),
    pins=[("1", "1", -3.81, 0, 180, "passive"), ("2", "2", 3.81, 0, 0, "passive")], ref="SW")
SYMS["smartgloves:CONN_2"] = dict(rect=(-2.54, -3.81, 2.54, 3.81),
    pins=[("1", "1", 0, 3.81, 270, "passive"), ("2", "2", 0, -3.81, 90, "passive")], ref="J")
SYMS["smartgloves:CONN_4"] = dict(rect=(-2.54, -3.81, 2.54, 3.81),
    pins=[("1", "1", 0, 3.81, 270, "passive"), ("2", "2", 0, 1.27, 270, "passive"),
          ("3", "3", 0, -1.27, 90, "passive"), ("4", "4", 0, -3.81, 90, "passive")], ref="J")
SYMS["smartgloves:CONN_6"] = dict(rect=(-2.54, -6.35, 2.54, 6.35),
    pins=[("1", "1", 0, 6.35, 270, "passive"), ("2", "2", 0, 3.81, 270, "passive"),
          ("3", "3", 0, 1.27, 270, "passive"), ("4", "4", 0, -1.27, 90, "passive"),
          ("5", "5", 0, -3.81, 90, "passive"), ("6", "6", 0, -6.35, 90, "passive")], ref="J")

usbc_pins = []
usbc_left = ["A1", "A4", "A5", "A6", "A7", "A8", "A9", "A12"]
usbc_right = ["B1", "B4", "B5", "B6", "B7", "B8", "B9", "B12"]
usbc_names = {"A1": "GND", "B1": "GND", "A12": "GND", "B12": "GND",
              "A4": "VBUS", "B4": "VBUS", "A9": "VBUS", "B9": "VBUS",
              "A5": "CC1", "B5": "CC2", "A6": "D+", "B6": "D+",
              "A7": "D-", "B7": "D-", "A8": "SBU1", "B8": "SBU2"}
for i, p in enumerate(usbc_left):
    usbc_pins.append((p, usbc_names[p], -10.16, 8.89 - i * 2.54, 180, "passive"))
for i, p in enumerate(usbc_right):
    usbc_pins.append((p, usbc_names[p], 10.16, 8.89 - i * 2.54, 0, "passive"))
usbc_pins.append(("S1", "SHIELD", 0, -11.43, 90, "passive"))
SYMS["smartgloves:USB_C"] = dict(rect=(-7.62, -11.43, 7.62, 8.89), pins=usbc_pins, ref="J")

esp32_pins = []
left_col = [(1, "GND"), (2, "3V3"), (3, "EN"), (4, "VP"), (5, "VN"), (6, "IO34"),
            (7, "IO35"), (8, "IO32"), (9, "IO33"), (10, "IO25"), (11, "IO26"),
            (12, "IO27"), (13, "IO14"), (14, "IO12"), (15, "GND"), (16, "IO13"),
            (17, "SD2"), (18, "SD3"), (19, "CMD"), (20, "5V0")]
right_col = [(21, "GND"), (22, "IO23"), (23, "IO22"), (24, "TXD0"), (25, "RXD0"),
             (26, "IO21"), (27, "GND"), (28, "IO19"), (29, "IO18"), (30, "IO5"),
             (31, "IO17"), (32, "IO16"), (33, "IO4"), (34, "IO0"), (35, "IO2"),
             (36, "IO15"), (37, "SD1"), (38, "SD0"), (39, "GND")]
for i, (num, name) in enumerate(left_col):
    etype = "power_in" if name in ("GND", "3V3", "5V0") else ("input" if name == "EN" else "bidirectional")
    esp32_pins.append((str(num), name, -15.24, 48.26 - i * 2.54, 180, etype))
for i, (num, name) in enumerate(right_col):
    etype = "power_in" if name == "GND" else "bidirectional"
    esp32_pins.append((str(num), name, 15.24, 48.26 - i * 2.54, 0, etype))
SYMS["smartgloves:ESP32"] = dict(rect=(-12.7, -2.54, 12.7, 43.18), pins=esp32_pins, ref="U")

SYMS["smartgloves:TP4056"] = dict(rect=(-7.62, -7.62, 7.62, 7.62),
    pins=[("1", "TEMP", -10.16, 7.62, 180, "passive"), ("2", "PROG", -10.16, 2.54, 180, "passive"),
          ("3", "GND", -10.16, -2.54, 180, "power_in"), ("4", "VCC", -10.16, -7.62, 180, "power_in"),
          ("5", "BAT", 10.16, -7.62, 0, "power_out"), ("6", "BAT", 10.16, -2.54, 0, "power_out"),
          ("7", "CHRG", 10.16, 2.54, 0, "power_out"), ("8", "STDBY", 10.16, 7.62, 0, "power_out")], ref="U")

SYMS["smartgloves:ME6211"] = dict(rect=(-5.08, -5.08, 5.08, 5.08),
    pins=[("1", "VIN", -7.62, 5.08, 180, "power_in"), ("2", "GND", -7.62, 0, 180, "power_in"),
          ("3", "EN", -7.62, -5.08, 180, "input"), ("4", "VOUT", 7.62, 5.08, 0, "power_out"),
          ("5", "BYP", 7.62, -5.08, 0, "passive")], ref="U")

SYMS["smartgloves:MAX98357A"] = dict(rect=(-7.62, -7.62, 7.62, 7.62),
    pins=[("1", "VIN", -10.16, 7.62, 180, "power_in"), ("2", "GND", -10.16, 5.08, 180, "power_in"),
          ("3", "SD", -10.16, 2.54, 180, "input"), ("4", "GAIN", -10.16, 0, 180, "input"),
          ("5", "DIN", -10.16, -2.54, 180, "input"), ("6", "BCLK", -10.16, -5.08, 180, "input"),
          ("7", "LRC", -10.16, -7.62, 180, "input"), ("8", "SPKP", 10.16, 2.54, 0, "output"),
          ("9", "SPKN", 10.16, -2.54, 0, "output")], ref="U")

def lib_symbol(name):
    d = SYMS[name]
    short = name.split(":")[1]
    x1, y1, x2, y2 = d["rect"]
    ref_y = y2 + 3.81
    val_y = y1 - 2.54
    pin_list = []
    for num, pname, px, py, ang, etype in d["pins"]:
        pin_list.append(["pin", etype, "line", ["at", px, py, ang], ["length", "2.54"],
                         ["name", Q(pname), FX()], ["number", Q(num), FX()]])
    return ["symbol", Q(name),
        ["pin_names", ["offset", "1.016"]], ["exclude_from_sim", "no"],
        ["in_bom", "yes"], ["on_board", "yes"],
        ["property", Q("Reference"), Q(d["ref"]), ["at", "0", str(ref_y), "0"], FX()],
        ["property", Q("Value"), Q(short), ["at", "0", str(val_y), "0"], FX()],
        ["property", Q("Footprint"), Q(""), ["at", "0", "0", "0"], FXH()],
        ["property", Q("Datasheet"), Q(""), ["at", "0", "0", "0"], FXH()],
        ["symbol", Q(short + "_0_1"), ["rectangle", ["start", x1, y1], ["end", x2, y2],
            ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]],
        ["symbol", Q(short + "_1_1")] + pin_list]

# ------------------------------------------------------------------ netlist
NC = None
COMPS = [
    ("U1", "ESP32-WROOM-32", "smartgloves:ESP32", "RF_Module:ESP32-WROOM-32", 150, 80, 0,
     {"2": "3V3", "3": "EN", "4": "FLEX1", "5": "FLEX2", "6": "FLEX3", "7": "FLEX4", "8": "FLEX5",
      "10": "I2S_LRC", "11": "I2S_BCLK", "23": "I2S_DIN", "24": "TXD", "25": "RXD", "34": "BOOT",
      "1": "GND", "15": "GND", "21": "GND", "27": "GND", "39": "GND"}),
    ("U2", "MAX98357A", "smartgloves:MAX98357A", "Connector_PinHeader_2.54mm:PinHeader_1x09_P2.54mm_Vertical", 230, 70, 0,
     {"1": "VBAT_SW", "2": "GND", "3": "3V3", "4": "3V3", "5": "I2S_DIN", "6": "I2S_BCLK", "7": "I2S_LRC",
      "8": "SPKP", "9": "SPKN"}),
    ("U3", "TP4056", "smartgloves:TP4056", "Package_SO:SOP-8_3.9x4.9mm_P1.27mm", 70, 60, 0,
     {"2": "PROG", "3": "GND", "4": "VBUS", "5": "VBAT", "6": "VBAT", "7": "CHRG", "8": "STDBY", "1": NC}),
    ("U4", "ME6211 3.3V", "smartgloves:ME6211", "Package_TO_SOT_SMD:SOT-23-5", 70, 140, 0,
     {"1": "VBAT_SW", "2": "GND", "3": "VBAT_SW", "4": "3V3", "5": "BYP"}),
    ("J1", "USB-C", "smartgloves:USB_C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", 30, 60, 0,
     {"A1": "GND", "A4": "VBUS", "A5": "CC1", "A6": NC, "A7": NC, "A8": NC, "A9": "VBUS", "A12": "GND",
      "B1": "GND", "B4": "VBUS", "B5": "CC2", "B6": NC, "B7": NC, "B8": NC, "B9": "VBUS", "B12": "GND", "S1": "GND"}),
    ("J2", "BATTERY", "smartgloves:CONN_2", "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", 120, 55, 0,
     {"1": "VBAT", "2": "GND"}),
    ("J3", "FLEX x5", "smartgloves:CONN_6", "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", 30, 170, 0,
     {"1": "3V3", "2": "FLEX1", "3": "FLEX2", "4": "FLEX3", "5": "FLEX4", "6": "FLEX5"}),
    ("J4", "SPEAKER", "smartgloves:CONN_2", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", 260, 100, 0,
     {"1": "SPKP", "2": "SPKN"}),
    ("J5", "UART", "smartgloves:CONN_4", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", 120, 20, 0,
     {"1": "TXD", "2": "RXD", "3": "GND", "4": "3V3"}),
    ("SW1", "POWER", "smartgloves:SW_SPST", "Button_Switch_SMD:SW_DIP_SPSTx02_Slide_6.7x6.64mm_W6.73mm_P2.54mm_LowProfile_JPin", 100, 55, 0,
     {"1": "VBAT", "2": "VBAT_SW"}),
    ("SW2", "BOOT", "smartgloves:SW_PUSH", "Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2", 120, 30, 0,
     {"1": "BOOT", "2": "GND"}),
    ("SW3", "RST", "smartgloves:SW_PUSH", "Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2", 140, 30, 0,
     {"1": "EN", "2": "GND"}),
    ("D1", "RED CHRG", "smartgloves:LED", "LED_SMD:LED_0603_1608Metric", 100, 78, 0, {"1": "CHRG_LED", "2": "CHRG"}),
    ("D2", "GREEN STDBY", "smartgloves:LED", "LED_SMD:LED_0603_1608Metric", 100, 92, 0, {"1": "STDBY_LED", "2": "STDBY"}),
    ("R1", "10k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 55, 165, 0, {"1": "FLEX1", "2": "GND"}),
    ("R2", "10k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 70, 165, 0, {"1": "FLEX2", "2": "GND"}),
    ("R3", "10k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 85, 165, 0, {"1": "FLEX3", "2": "GND"}),
    ("R4", "10k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 100, 165, 0, {"1": "FLEX4", "2": "GND"}),
    ("R5", "10k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 115, 165, 0, {"1": "FLEX5", "2": "GND"}),
    ("R6", "10k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 150, 40, 0, {"1": "3V3", "2": "EN"}),
    ("R7", "2k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 70, 45, 0, {"1": "PROG", "2": "GND"}),
    ("R8", "1k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 85, 78, 0, {"1": "VBUS", "2": "CHRG_LED"}),
    ("R9", "1k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 85, 92, 0, {"1": "VBUS", "2": "STDBY_LED"}),
    ("R10", "5.1k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 45, 55, 0, {"1": "CC1", "2": "GND"}),
    ("R11", "5.1k", "smartgloves:R", "Resistor_SMD:R_0603_1608Metric", 55, 55, 0, {"1": "CC2", "2": "GND"}),
    ("C1", "1uF", "smartgloves:C", "Capacitor_SMD:C_0603_1608Metric", 30, 40, 0, {"1": "VBUS", "2": "GND"}),
    ("C2", "10uF", "smartgloves:C", "Capacitor_SMD:C_0805_2012Metric", 80, 150, 0, {"1": "3V3", "2": "GND"}),
    ("C3", "10uF", "smartgloves:C", "Capacitor_SMD:C_0805_2012Metric", 60, 150, 0, {"1": "VBAT_SW", "2": "GND"}),
    ("C4", "1uF", "smartgloves:C", "Capacitor_SMD:C_0603_1608Metric", 80, 130, 0, {"1": "BYP", "2": "GND"}),
    ("C5", "100nF", "smartgloves:C", "Capacitor_SMD:C_0603_1608Metric", 150, 55, 0, {"1": "3V3", "2": "GND"}),
    ("C6", "100nF", "smartgloves:C", "Capacitor_SMD:C_0603_1608Metric", 165, 55, 0, {"1": "EN", "2": "GND"}),
    ("C7", "100nF", "smartgloves:C", "Capacitor_SMD:C_0603_1608Metric", 230, 50, 0, {"1": "VBAT_SW", "2": "GND"}),
    ("C8", "100uF", "smartgloves:C", "Capacitor_SMD:C_0805_2012Metric", 230, 40, 0, {"1": "VBAT_SW", "2": "GND"}),
]

# ------------------------------------------------------------------ schematic
def pin_tip(comp, pnum):
    sym = SYMS[comp[2]]
    for num, name, px, py, ang, etype in sym["pins"]:
        if num == pnum:
            return comp[4] + px, comp[5] + py, ang
    return None

def gen_schematic(path):
    root_uuid = str(uuid.uuid4())
    lines = []
    lines.append(S("kicad_sch", ["version", "20231120"], ["generator", Q("smart-gloves")],
                   ["generator_version", Q("8.0")], ["uuid", root_uuid], ["paper", "A4"]))
    lines.append(S("title_block", ["title", "Smart Gloves - LSR PCB"],
                   ["date", "2026-08-19"], ["rev", "1.0"], ["company", "SANI"]))
    lines.append(S("lib_symbols", *[lib_symbol(n) for n in SYMS]))

    labels = []
    no_connect = []
    comp_uuid = {}
    for comp in COMPS:
        ref, value, sym, fp, cx, cy, rot, pins = comp
        comp_uuid[ref] = str(uuid.uuid4())
        for pnum, net in pins.items():
            t = pin_tip(comp, pnum)
            if net is None:
                no_connect.append((t[0], t[1]))
            else:
                labels.append((t[0], t[1], net))

    for x, y, net in labels:
        lines.append(S("label", Q(net), ["at", x, y, "0"], FX(), ["uuid", str(uuid.uuid4())]))
    for x, y in no_connect:
        lines.append(S("no_connect", ["at", x, y], ["uuid", str(uuid.uuid4())]))

    for comp in COMPS:
        ref, value, sym, fp, cx, cy, rot, pins = comp
        cu = comp_uuid[ref]
        d = SYMS[sym]
        x1, y1, x2, y2 = d["rect"]
        sym_list = ["symbol", ["lib_id", Q(sym)], ["at", cx, cy, rot], ["unit", "1"],
                    ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"],
                    ["uuid", cu],
                    ["property", Q("Reference"), Q(ref), ["at", cx, cy + (y2 - y1) / 2 + 2.54, "0"], FX()],
                    ["property", Q("Value"), Q(value), ["at", cx, cy - (y2 - y1) / 2 - 2.54, "0"], FX()],
                    ["property", Q("Footprint"), Q(fp), ["at", cx, cy, "0"], FXH()],
                    ["property", Q("Datasheet"), Q(""), ["at", cx, cy, "0"], FXH()]]
        for pnum, name, px, py, ang, etype in d["pins"]:
            sym_list.append(["pin", Q(pnum), ["uuid", str(uuid.uuid4())]])
        sym_list.append(["instances",
            ["project", Q("smart-gloves"),
             ["path", Q("/" + root_uuid), ["reference", Q(ref)], ["unit", "1"]]]])
        lines.append(S(*sym_list))

    lines.append(S("sheet_instances", ["path", Q("/"), ["page", Q("1")]]))
    lines.append(S("embedded_fonts", "no"))

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Schematic written:", path)

# ------------------------------------------------------------------ pcb
def tokenize(s):
    toks, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c in " \t\r\n":
            i += 1
        elif c == "(":
            toks.append("("); i += 1
        elif c == ")":
            toks.append(")"); i += 1
        elif c == '"':
            j = s.find('"', i + 1)
            toks.append(s[i:j + 1]); i = j + 1
        else:
            j = i
            while j < n and s[j] not in " \t\r\n()":
                j += 1
            toks.append(s[i:j]); i = j
    return toks

def parse_expr(toks, pos=0):
    assert toks[pos] == "("
    out = []
    pos += 1
    while toks[pos] != ")":
        if toks[pos] == "(":
            sub, pos = parse_expr(toks, pos)
            out.append(sub)
        else:
            out.append(toks[pos].strip('"'))
            pos += 1
    return out, pos + 1

def load_mod(path):
    with open(path, encoding="utf-8-sig") as f:
        content = f.read()
    toks = tokenize(content)
    tree, _ = parse_expr(toks)
    return tree

def emit(v):
    if isinstance(v, list):
        return S(*v)
    if re.fullmatch(r"[-+]?[0-9]*\.?[0-9]+", v) or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", v):
        return v
    return '"' + v.replace('"', '\\"') + '"'

def fp_to_kicad_mod_name(libname):
    # map our custom footprint lib prefix to the real KiCad lib name
    return libname

# Build a footprint block for the PCB from a .kicad_mod tree
def build_footprint(mod_tree, ref, value, x, y, rot, pin_nets):
    # mod_tree: [ 'module', NAME, ['layer','F.Cu'], (tedit), ...items ]
    name = mod_tree[1]
    items = mod_tree[3:]
    out = ['footprint', name, ['layer', 'F.Cu'], ['at', x, y, rot], ['uuid', str(uuid.uuid4())]]
    for it in items:
        if not isinstance(it, list):
            continue
        head = it[0]
        if head == 'fp_text':
            # fp_text reference REF** / value NAME / user %R
            # it = ['fp_text', kind, text, ['at',...], ['layer',...], (effects...)]
            kind = it[1]
            if kind == 'reference':
                new_it = list(it)
                new_it[2] = ref
                out.append(new_it)
                continue
            elif kind == 'value':
                new_it = list(it)
                new_it[2] = value
                out.append(new_it)
                continue
            else:
                # drop user texts (RF-zone etc) to keep it simple but keep %R
                if it[2] == '%R':
                    out.append(it)
                continue
        elif head == 'pad':
            pad_num = it[1]
            net = pin_nets.get(str(pad_num))
            new_it = list(it)
            if net:
                new_it.append(['net', str(NET_INDEX[net]), net])
            new_it.append(['uuid', str(uuid.uuid4())])
            out.append(new_it)
            continue
        else:
            out.append(it)
    return out

# Layout coordinates for the PCB (board 60x40)
PCB_POS = {
    "U1": (30, 20), "U2": (48, 30), "U3": (16, 12), "U4": (18, 22),
    "J1": (7, 24), "J2": (52, 12), "J3": (12, 34), "J4": (40, 34), "J5": (48, 22),
    "SW1": (26, 12), "SW2": (42, 12), "SW3": (46, 18),
    "D1": (22, 18), "D2": (22, 24),
    "R1": (16, 32), "R2": (18, 32), "R3": (20, 32), "R4": (22, 32), "R5": (24, 32),
    "R6": (30, 26), "R7": (14, 14), "R8": (20, 18), "R9": (20, 24),
    "R10": (12, 28), "R11": (12, 30),
    "C1": (12, 26), "C2": (16, 24), "C3": (16, 20), "C4": (16, 26),
    "C5": (30, 28), "C6": (32, 28), "C7": (46, 34), "C8": (44, 34),
}

FP_FILE = {
    "U1": "ESP32-WROOM-32.kicad_mod", "U2": "HDR1x09.kicad_mod",
    "U3": "SOP8.kicad_mod", "U4": "SOT23-5.kicad_mod",
    "J1": "USB_C.kicad_mod", "J2": "JST-PH.kicad_mod",
    "J3": "HDR1x06.kicad_mod", "J4": "HDR1x02.kicad_mod", "J5": "HDR1x04.kicad_mod",
    "SW1": "SW_SPDT.kicad_mod", "SW2": "SW_Push.kicad_mod", "SW3": "SW_Push.kicad_mod",
    "D1": "LED0603.kicad_mod", "D2": "LED0603.kicad_mod",
    "R1": "R0603.kicad_mod", "R2": "R0603.kicad_mod", "R3": "R0603.kicad_mod",
    "R4": "R0603.kicad_mod", "R5": "R0603.kicad_mod", "R6": "R0603.kicad_mod",
    "R7": "R0603.kicad_mod", "R8": "R0603.kicad_mod", "R9": "R0603.kicad_mod",
    "R10": "R0603.kicad_mod", "R11": "R0603.kicad_mod",
    "C1": "C0603.kicad_mod", "C2": "C0805.kicad_mod", "C3": "C0805.kicad_mod",
    "C4": "C0603.kicad_mod", "C5": "C0603.kicad_mod", "C6": "C0603.kicad_mod",
    "C7": "C0603.kicad_mod", "C8": "C0805.kicad_mod",
}

# Collect nets
def collect_nets():
    nets = {"GND": 1}
    order = ["GND", "3V3", "VBUS", "VBAT", "VBAT_SW", "EN", "PROG", "CHRG", "STDBY",
             "CHRG_LED", "STDBY_LED", "CC1", "CC2", "BOOT", "TXD", "RXD",
             "I2S_BCLK", "I2S_LRC", "I2S_DIN", "SPKP", "SPKN",
             "FLEX1", "FLEX2", "FLEX3", "FLEX4", "FLEX5", "BYP"]
    for n in order:
        if n not in nets:
            nets[n] = len(nets) + 1
    return nets

NET_INDEX = collect_nets()

def comp_pin_nets(ref):
    for comp in COMPS:
        if comp[0] == ref:
            return comp[7]
    return {}

def gen_pcb(path):
    out = []
    out.append(S("kicad_pcb", ["version", "20240108"], ["generator", Q("smart-gloves")],
                 ["generator_version", Q("8.0")], ["uuid", str(uuid.uuid4())]))
    out.append(S("general", ["thickness", "1.6"]))
    out.append(S("paper", "A4"))
    layers = [["0", "F.Cu", "signal"], ["31", "B.Cu", "signal"],
              ["36", "B.Paste", "user", "B.Paste"], ["37", "F.Paste", "user", "F.Paste"],
              ["38", "B.Mask", "user", "B.Mask"], ["39", "F.Mask", "user", "F.Mask"],
              ["40", "B.SilkS", "user", "B.SilkS"], ["41", "F.SilkS", "user", "F.SilkS"],
              ["44", "Edge.Cuts", "user", "Edge.Cuts"], ["45", "Margin", "user", "Margin"],
              ["46", "B.CrtYd", "user", "B.CrtYd"], ["47", "F.CrtYd", "user", "F.CrtYd"],
              ["48", "B.Fab", "user", "B.Fab"], ["49", "F.Fab", "user", "F.Fab"]]
    out.append(S("layers", *layers))
    out.append(S("setup",
        ["last_trace_width", "0.25"], ["trace_clearance", "0.2"],
        ["zone_clearance", "0.3"], ["zone_45_only", "no"],
        ["trace_min", "0.2"], ["segment_width", "0.25"],
        ["edge_width", "0.05"], ["via_size", "0.6"], ["via_drill", "0.3"],
        ["via_min_size", "0.4"], ["via_min_drill", "0.2"],
        ["uvia_size", "0.3"], ["uvia_drill", "0.1"],
        ["uvias_allowed", "no"], ["uvia_min_size", "0.2"], ["uvia_min_drill", "0.1"],
        ["pcb_text_width", "0.3"], ["pcb_text_min_width", "0.1"],
        ["silk_text_width", "0.1"], ["silk_text_min_width", "0.1"],
        ["silk_line_width", "0.1"], ["silk_line_min_width", "0.0"],
        ["silk_pad_clearance", "0.2"],
        ["pad_to_mask_clearance", "0.051"], ["solder_mask_to_copper_clearance", "0.051"],
        ["solder_paste_margin", "0.0"], ["solder_paste_ratio", "0.0"],
        ["min_clearance", "0.2"],
        ["allow_soldermask_bridges_in_footprints", "no"]))
    for n, name in sorted(NET_INDEX.items(), key=lambda kv: kv[1]):
        out.append(S("net", str(n), name))
    out.append(S("net_class", "Default", ["clearance", "0.2"], ["trace_width", "0.25"],
                 ["via_dia", "0.6"], ["via_drill", "0.3"], ["uvia_dia", "0.3"], ["uvia_drill", "0.1"]))

    # board outline 60x40 mm
    BOX = [(0, 0), (60, 0), (60, 40), (0, 40), (0, 0)]
    for i in range(len(BOX) - 1):
        out.append(S("gr_line", ["start", BOX[i][0], BOX[i][1]], ["end", BOX[i + 1][0], BOX[i + 1][1]],
                     ["stroke", ["width", "0.05"], ["type", "default"]], ["layer", "Edge.Cuts"],
                     ["uuid", str(uuid.uuid4())]))

    # footprints
    for comp in COMPS:
        ref = comp[0]
        if ref not in FP_FILE:
            continue
        mod_tree = load_mod(os.path.join(FP_DIR, FP_FILE[ref]))
        px, py = PCB_POS[ref]
        rot = 0
        pin_nets = comp_pin_nets(ref)
        fp_block = build_footprint(mod_tree, ref, comp[1], px, py, rot, pin_nets)
        out.append(S(*fp_block))

    # GND pour zones both layers
    for layer in ["F.Cu", "B.Cu"]:
        out.append(S("zone", ["net", str(NET_INDEX["GND"]), "GND"], ["net_name", "GND"],
                     ["layer", layer], ["tstamp", str(uuid.uuid4())],
                     ["hatch", "edge", "0.508"],
                     ["connect_pads", ["clearance", "0.3"]],
                     ["min_thickness", "0.25"],
                     ["filled_areas_thickness", "no"],
                     ["fill", ["thermal_gap", "0.508"], ["thermal_bridge_width", "0.508"]],
                     ["polygon", ["pts", ["xy", "1", "1"], ["xy", "59", "1"], ["xy", "59", "39"], ["xy", "1", "39"]]]))

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("PCB written:", path)

if __name__ == "__main__":
    gen_schematic(os.path.join(BASE, "smart-gloves.kicad_sch"))
    gen_pcb(os.path.join(BASE, "smart-gloves.kicad_pcb"))
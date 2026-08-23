"""PLC tag table: I/O map with forcing support.

kind: 'I' (input, read from the process), 'O' (output, applied to the
process), 'M' (memory / internal bit). Inputs may be *forced* by the
dashboard or the recording harness — a forced input ignores the process.
"""


class Tag:
    __slots__ = ("name", "kind", "value", "forced", "forced_value")

    def __init__(self, name, kind, value=False):
        self.name = name
        self.kind = kind
        self.value = value
        self.forced = False
        self.forced_value = value

    def set(self, value):
        self.value = bool(value)

    def force(self, value):
        self.forced = True
        self.forced_value = bool(value)
        self.value = bool(value)

    def unforce(self):
        self.forced = False

    def raw(self):
        """Value used by the ladder program (forced value wins on inputs)."""
        return self.forced_value if (self.forced and self.kind == "I") else self.value


def build_tags():
    t = {}
    for name in ["START_PB", "STOP_PB", "RESET_PB", "E_STOP"]:
        t[name] = Tag(name, "I")
    for name in ["S1", "S2", "S3", "V1_PRESENT", "V_TYPE_A", "V_TYPE_B"]:
        t[name] = Tag(name, "I")
    for name in ["MOTOR", "PUSHER_A", "PUSHER_B", "LAMP_RUN", "LAMP_ALARM"]:
        t[name] = Tag(name, "O")
    t["RUN"] = Tag("RUN", "M")
    t["TYPE_A"] = Tag("TYPE_A", "M")
    t["TYPE_B"] = Tag("TYPE_B", "M")
    t["ALARM_JAM"] = Tag("ALARM_JAM", "M")
    t["T_JAM"] = Tag("T_JAM", "M")          # timer elapsed (s)
    t["T_JAM_DN"] = Tag("T_JAM_DN", "M")    # timer done bit
    t["T_JAM_TT"] = Tag("T_JAM_TT", "M")    # timer timing bit
    t["T_HOLD_A"] = Tag("T_HOLD_A", "M")    # diverter pulse (s)
    t["T_HOLD_A_DN"] = Tag("T_HOLD_A_DN", "M")
    t["T_HOLD_A_TT"] = Tag("T_HOLD_A_TT", "M")
    t["T_HOLD_B"] = Tag("T_HOLD_B", "M")
    t["T_HOLD_B_DN"] = Tag("T_HOLD_B_DN", "M")
    t["T_HOLD_B_TT"] = Tag("T_HOLD_B_TT", "M")
    t["CTU_A"] = Tag("CTU_A", "M")          # accumulated counter A
    t["CTU_A_DN"] = Tag("CTU_A_DN", "M")
    t["CTU_B"] = Tag("CTU_B", "M")
    t["CTU_B_DN"] = Tag("CTU_B_DN", "M")
    return t


def force_map(commands, tags):
    """Apply {'force': {'S2': True}} from a dashboard command."""
    forces = commands.get("force") or {}
    for name, val in forces.items():
        if name in tags and tags[name].kind == "I":
            tags[name].force(val)
    if commands.get("unforce"):
        for name in commands["unforce"]:
            if name in tags:
                tags[name].unforce()
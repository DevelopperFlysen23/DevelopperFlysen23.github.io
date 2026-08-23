"""BOTTLING-LINE LADDER PROGRAM — the PLC application itself.

A virtual PLC scans this program at 100 Hz (see config.SCAN_INTERVAL).
Classic IEC 61131-3 instructions: seal-in start/stop, latched product
classification, TON-based diverter pulses + jam watchdog, CTU counters.

I/O map:
    I: START_PB STOP_PB RESET_PB E_STOP
       S1 (entry) S2 (pre-pusher A) S3 (pre-pusher B)
       V1_PRESENT V_TYPE_A V_TYPE_B (vision classifier)
    O: MOTOR PUSHER_A PUSHER_B LAMP_RUN LAMP_ALARM
    M: RUN TYPE_A TYPE_B ALARM_JAM T_JAM* CTU_A* CTU_B* T_HOLD_A* T_HOLD_B*
"""

from config import JAM_TIMER_PRESET
from ladder import (XIC, XIO, OTE, OTL, OTU, Ton, Ctu, CtuReset,
                    Branch, Outputs, Rung)


def build_program():
    rungs = []

    # RUNG 0 : master start / stop (seal-in). RUN cut by alarm / E-STOP.
    rungs.append(Rung(
        "MASTER",
        [Branch([XIC("START_PB")], [XIC("RUN")]),
         XIO("STOP_PB"), XIO("E_STOP"), XIO("ALARM_JAM")],
        OTE("RUN"),
        "start || run seal-in, cut by STOP_PB / E_STOP / jam alarm"))

    # RUNG 1-3 : motor + lamps
    rungs.append(Rung("MOTOR", [XIC("RUN")], OTE("MOTOR"), "belt drive"))
    rungs.append(Rung("LAMP_RUN", [XIC("RUN")], OTE("LAMP_RUN"), "indicator"))
    rungs.append(Rung("LAMP_ALARM", [XIC("ALARM_JAM")], OTE("LAMP_ALARM"), "alarm"))

    # RUNG 4-5 : vision classification latch (A / B)
    rungs.append(Rung("CLASSIFY_A",
                      [XIC("V1_PRESENT"), XIC("V_TYPE_A")],
                      OTL("TYPE_A"), "latch type A while box at vision"))
    rungs.append(Rung("CLASSIFY_B",
                      [XIC("V1_PRESENT"), XIC("V_TYPE_B")],
                      OTL("TYPE_B"), "latch type B"))

    # RUNG 6-8 : diverter A — sealed pusher, held for 1.4 s, then released
    rungs.append(Rung("DIVERT_A",
                      [Branch([XIC("TYPE_A"), XIC("S2"), XIC("RUN")],
                              [XIC("PUSHER_A")])],
                      OTE("PUSHER_A"), "type-A -> chute A (sealed)"))
    rungs.append(Rung("HOLD_A", [XIC("PUSHER_A")],
                      Ton("T_HOLD_A", 1.4, "T_HOLD_A_DN", "T_HOLD_A_TT"),
                      "diverter pulse timer"))
    rungs.append(Rung("RELEASE_A", [XIC("T_HOLD_A_DN")],
                      Outputs(OTU("PUSHER_A"), OTU("TYPE_A")),
                      "end pulse, clear classification"))

    # RUNG 9-11 : diverter B
    rungs.append(Rung("DIVERT_B",
                      [Branch([XIC("TYPE_B"), XIC("S3"), XIC("RUN")],
                              [XIC("PUSHER_B")])],
                      OTE("PUSHER_B"), "type-B -> chute B (sealed)"))
    rungs.append(Rung("HOLD_B", [XIC("PUSHER_B")],
                      Ton("T_HOLD_B", 1.4, "T_HOLD_B_DN", "T_HOLD_B_TT"),
                      "diverter pulse timer"))
    rungs.append(Rung("RELEASE_B", [XIC("T_HOLD_B_DN")],
                      Outputs(OTU("PUSHER_B"), OTU("TYPE_B")),
                      "end pulse, clear classification"))

    # RUNG 12-13 : production counters (leading-edge)
    rungs.append(Rung("COUNT_A", [XIC("PUSHER_A")],
                      Ctu("CTU_A", 999, "CTU_A_DN"), "products in chute A"))
    rungs.append(Rung("COUNT_B", [XIC("PUSHER_B")],
                      Ctu("CTU_B", 999, "CTU_B_DN"), "products in chute B"))

    # RUNG 14-15 : jam watchdog — a box parked on S2 > 3 s (normal boxes
    #              clear the zone in < 1 s) latches the jam alarm
    rungs.append(Rung("JAM_TON",
                      [XIC("S2")],
                      Ton("T_JAM", JAM_TIMER_PRESET, "T_JAM_DN", "T_JAM_TT"),
                      "watchdog timer on S2"))
    rungs.append(Rung("JAM_ALARM", [XIC("T_JAM_DN")], OTL("ALARM_JAM"),
                      "jam alarm latch"))

    # RUNG 16 : reset clears alarm, counters, classification and pulsing
    rungs.append(Rung(
        "RESET", [XIC("RESET_PB")],
        Outputs(OTU("ALARM_JAM"),
                CtuReset("CTU_A", "CTU_A_DN"),
                CtuReset("CTU_B", "CTU_B_DN"),
                OTU("TYPE_A"), OTU("TYPE_B"),
                OTU("PUSHER_A"), OTU("PUSHER_B")),
        "acknowledge alarm + zero counters + reset diverters"))

    return rungs
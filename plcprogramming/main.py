"""PLC-PROGRAMMING entry point: 60 FPS HMI, 100 Hz PLC scan, 10 Hz MQTT.

Keys: 1 start · 2 stop · 3 reset · 4 E-STOP toggle · 5 jam sim · ESC quit
"""

import os
import time

import pygame

import config as C
from hmi import HMI
from ladder import PLC
from mqtt_gateway import MqttGateway
from process import Process
from program import build_program
from tags import build_tags


def create_system(on_command=None):
    tags = build_tags()
    plc = PLC(tags, build_program())
    process = Process(tags)
    gw = MqttGateway(plc, process, on_command=on_command)
    hmi = HMI(plc, process, gw)
    return plc, process, hmi, gw


def main():
    pygame.init()
    screen = pygame.display.set_mode((C.WIN_W, C.WIN_H))
    pygame.display.set_caption("VIRTUAL_PLC :: FACTORY-01")

    plc, process, hmi, gw = create_system()
    gw.start()

    clock = pygame.time.Clock()
    releases = []            # momentary button releases (tag, release_at)
    estop_state = False

    def pulse(tag_name):
        plc.tags[tag_name].set(True)
        releases.append((tag_name, time.time() + 0.18))

    def dispatch(payload):
        cmd = payload.get("cmd")
        if cmd == "start":
            plc.set_running(True)
            pulse("START_PB")
        elif cmd == "stop":
            pulse("STOP_PB")
        elif cmd == "reset":
            pulse("RESET_PB")
        elif cmd == "estop":
            nonlocal estop_state
            estop_state = not estop_state
            plc.tags["E_STOP"].set(estop_state)
        elif cmd == "jam":
            process.stick_box_at_s2()
        if payload.get("force"):
            from tags import force_map
            force_map(payload, plc.tags)
        if payload.get("unforce"):
            for n in payload["unforce"]:
                if n in plc.tags:
                    plc.tags[n].unforce()

    def handle_ui_action(action):
        if action == "START":
            plc.set_running(True)
            pulse("START_PB")
        elif action == "STOP":
            pulse("STOP_PB")
        elif action == "RESET":
            pulse("RESET_PB")
        elif action == "E-STOP":
            nonlocal estop_state
            estop_state = not estop_state
            plc.tags["E_STOP"].set(estop_state)
        elif action == "JAM SIM":
            process.stick_box_at_s2()

    gw.on_command = dispatch

    scan_acc = 0.0
    mqtt_acc = 0.0
    running = True
    while running:
        dt = clock.tick(C.FPS) / 1000.0
        now = time.time()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                else:
                    for b in hmi.buttons:
                        if b.key == e.key:
                            handle_ui_action(b.text)
                    if hmi._stuck_button.key == e.key:
                        handle_ui_action("JAM SIM")
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                act = hmi.handle_click(e.pos)
                if act:
                    handle_ui_action(act)

        # release momentary buttons
        for tag_name, at in list(releases):
            if now >= at:
                plc.tags[tag_name].set(False)
                releases.remove((tag_name, at))

        # PLC scan cycle
        scan_acc += dt
        while scan_acc >= C.SCAN_INTERVAL:
            plc.scan(C.SCAN_INTERVAL)
            scan_acc -= C.SCAN_INTERVAL

        # process (continuous physics at frame rate)
        process.update(dt)

        # telemetry
        mqtt_acc += dt
        if mqtt_acc >= C.MQTT_INTERVAL:
            gw.publish_tags()
            gw.publish_status()
            mqtt_acc = 0.0

        hmi.render(screen)
        pygame.display.flip()

    gw.stop()
    pygame.quit()


if __name__ == "__main__":
    main()
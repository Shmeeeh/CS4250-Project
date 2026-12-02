# On the Pi 3, /usr/local/bin/arcade_bridge.py
#!/usr/bin/env python3
import time, serial
from evdev import UInput, AbsInfo, ecodes as e

PORT = "/dev/ttyACM0"     # or a stable /dev/serial/by-id/... path
MODE = "gamepad"          # "gamepad" or "keyboard"
TIMEOUT_S = 1.5           # no data this long -> release everything

NAMES = ["UP", "DOWN", "LEFT", "RIGHT", "B1", "B2", "B3", "B4", "START", "COIN"]
BIT = {n: i for i, n in enumerate(NAMES)}      # must match PINS order on the Duo S

KEYBOARD_MAP = {   # MAME-style defaults
    "UP": e.KEY_UP, "DOWN": e.KEY_DOWN, "LEFT": e.KEY_LEFT, "RIGHT": e.KEY_RIGHT,
    "B1": e.KEY_LEFTCTRL, "B2": e.KEY_LEFTALT, "B3": e.KEY_SPACE, "B4": e.KEY_LEFTSHIFT,
    "START": e.KEY_1, "COIN": e.KEY_5,
}
PAD_MAP = {
    "B1": e.BTN_SOUTH, "B2": e.BTN_EAST, "B3": e.BTN_WEST, "B4": e.BTN_NORTH,
    "START": e.BTN_START, "COIN": e.BTN_SELECT,
}

if MODE == "keyboard":
    ui = UInput({e.EV_KEY: list(KEYBOARD_MAP.values())}, name="Mini Arcade Keyboard")
else:
    hat = AbsInfo(0, -1, 1, 0, 0, 0)
    ui = UInput({e.EV_KEY: list(PAD_MAP.values()),
                 e.EV_ABS: [(e.ABS_HAT0X, hat), (e.ABS_HAT0Y, hat)]},
                name="Mini Arcade Pad")

prev = 0

def apply(new):
    global prev
    if new == prev:
        return
    changed = new ^ prev
    bit = lambda n: (new >> BIT[n]) & 1
    table = KEYBOARD_MAP if MODE == "keyboard" else PAD_MAP
    for name, code in table.items():
        if (changed >> BIT[name]) & 1:
            ui.write(e.EV_KEY, code, bit(name))
    if MODE != "keyboard":
        ui.write(e.EV_ABS, e.ABS_HAT0X, bit("RIGHT") - bit("LEFT"))
        ui.write(e.EV_ABS, e.ABS_HAT0Y, bit("DOWN") - bit("UP"))
    ui.syn()
    prev = new

def open_port():
    while True:
        try:
            return serial.Serial(PORT, 115200, timeout=0.5)
        except (serial.SerialException, OSError):
            time.sleep(1)

def main():
    ser = open_port()
    last_rx = time.monotonic()
    while True:
        try:
            line = ser.readline()
        except (serial.SerialException, OSError):
            apply(0)
            ser.close()
            ser = open_port()
            last_rx = time.monotonic()
            continue
        now = time.monotonic()
        if line.startswith(b"S ") and line.endswith(b"\n"):
            try:
                apply(int(line[2:].strip(), 16))
                last_rx = now
            except ValueError:
                pass
        elif now - last_rx > TIMEOUT_S:
            apply(0)          # fail-safe: no stuck buttons if the link drops

if __name__ == "__main__":
    main()

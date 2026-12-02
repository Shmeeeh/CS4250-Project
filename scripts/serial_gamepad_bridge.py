#!/usr/bin/env python3
"""
serial_gamepad_bridge.py
CS4250 Mini-Arcade Project

Runs on the Raspberry Pi 3 host.
Reads 3-byte UART packets [0xAA, HighByte, LowByte] from the Milk-V Duo S
on /dev/serial0 (115200 baud) and injects Linux virtual gamepad events via python-uinput.
"""

import argparse
import serial
import uinput

DEFAULT_PORT = "/dev/serial0"
BAUD_RATE = 115200

BUTTON_MAP = [
    ("UP", uinput.BTN_DPAD_UP),         # Bit 0 (Duo S Pin 3)
    ("DOWN", uinput.BTN_DPAD_DOWN),     # Bit 1 (Duo S Pin 5)
    ("LEFT", uinput.BTN_DPAD_LEFT),     # Bit 2 (Duo S Pin 7)
    ("RIGHT", uinput.BTN_DPAD_RIGHT),   # Bit 3 (Duo S Pin 11)
    ("A", uinput.BTN_SOUTH),            # Bit 4 (Duo S Pin 12)
    ("B", uinput.BTN_EAST),             # Bit 5 (Duo S Pin 13)
    ("X", uinput.BTN_WEST),             # Bit 6 (Duo S Pin 15)
    ("Y", uinput.BTN_NORTH),            # Bit 7 (Duo S Pin 23)
    ("START", uinput.BTN_START),        # Bit 8 (Duo S Pin 19)
    ("SELECT", uinput.BTN_SELECT),      # Bit 9 (Duo S Pin 21)
]


def main():
    parser = argparse.ArgumentParser(description="Milk-V Duo S UART to uinput Gamepad Bridge")
    parser.add_argument("port", nargs="?", default=DEFAULT_PORT, help="Serial device (default: /dev/serial0)")
    parser.add_argument("--debug", action="store_true", help="Print decoded button press/release events")
    args = parser.parse_args()

    events = [btn for _, btn in BUTTON_MAP]
    print(f"[INFO] Creating virtual gamepad via uinput ({len(events)} inputs)...")

    with uinput.Device(events, name="DuoS-UART-Arcade-Encoder") as device:
        print(f"[INFO] Listening on {args.port} at {BAUD_RATE} baud...")
        with serial.Serial(args.port, BAUD_RATE, timeout=1) as ser:
            last_state = 0
            while True:
                header = ser.read(1)
                if not header or header[0] != 0xAA:
                    continue

                payload = ser.read(2)
                if len(payload) < 2:
                    continue

                state = (payload[0] << 8) | payload[1]
                changed = state ^ last_state

                if changed:
                    for bit_index, (label, uinput_btn) in enumerate(BUTTON_MAP):
                        if changed & (1 << bit_index):
                            pressed = 1 if (state & (1 << bit_index)) else 0
                            device.emit(uinput_btn, pressed, syn=False)
                            if args.debug:
                                action = "PRESS" if pressed else "RELEASE"
                                print(f"[DEBUG] {label}: {action} (bitmask=0x{state:03X})")
                    device.syn()
                    last_state = state


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[INFO] Shutting down arcade bridge.")

#On the Duo S, save this as /usr/local/bin/arcade_pad.py
#!/usr/bin/env python3
"""Duo S side: debounce arcade switches and stream their state over USB serial."""
import os, time, tty

GPIO_ROOT = "/sys/class/gpio"
SERIAL_DEV = "/dev/ttyGS0"
POLL_S = 0.002        # sample every 2 ms
DEBOUNCE = 4          # a pin must hold a new value for 4 samples (~8 ms)
HEARTBEAT_S = 0.25    # resend full state this often so the Pi can resync

# (name, sysfs GPIO number). Order = bit order. Use None for unused entries.
PINS = [
    ("UP",    498),   # A18
    ("DOWN",  499),   # A19
    ("LEFT",  500),   # A20
    ("RIGHT", 508),   # A28
    ("B1",    459),   # B11
    ("B2",    460),   # B12
    ("B3",    461),   # B13
    ("B4",    462),   # B14
    ("START", 463),   # B15
    ("COIN",  464),   # B16
]

def export(n):
    if n is None:
        return None
    path = f"{GPIO_ROOT}/gpio{n}"
    if not os.path.isdir(path):
        with open(f"{GPIO_ROOT}/export", "w") as f:
            f.write(str(n))
        for _ in range(50):
            if os.path.exists(f"{path}/direction"):
                break
            time.sleep(0.02)
    with open(f"{path}/direction", "w") as f:
        f.write("in")
    return open(f"{path}/value", "rb", buffering=0)

def pressed(f):
    if f is None:
        return 0
    f.seek(0)
    return 1 if f.read(1) == b"0" else 0      # active-low

def open_serial():
    while True:
        try:
            fd = os.open(SERIAL_DEV, os.O_WRONLY | os.O_NOCTTY | os.O_NONBLOCK)
            tty.setraw(fd)
            return fd
        except OSError:
            time.sleep(1)

def send(fd, mask):
    try:
        os.write(fd, f"S {mask:04X}\n".encode())
    except OSError:
        pass

def main():
    files = [export(n) for _, n in PINS]
    fd = open_serial()
    stable = [0] * len(files)
    count = [0] * len(files)
    last_sent, last_beat = None, 0.0
    while True:
        for i, f in enumerate(files):
            p = pressed(f)
            if p != stable[i]:
                count[i] += 1
                if count[i] >= DEBOUNCE:
                    stable[i], count[i] = p, 0
            else:
                count[i] = 0
        mask = sum(b << i for i, b in enumerate(stable))
        now = time.monotonic()
        if mask != last_sent or now - last_beat >= HEARTBEAT_S:
            send(fd, mask)
            last_sent, last_beat = mask, now
        time.sleep(POLL_S)

if __name__ == "__main__":
    main()

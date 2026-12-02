In this file is not code for put on the boards, but important commands to execute in their shells.

# Duo S:

**Make sure you have a WiFi or Ethernet connection, doing this will overwrite the USB-C port connect-ability.**
```
// Repurpose usb port \\
sudo rm /boot/usb.rndis
sudo touch /boot/usb.GS0
sudo reboot
```
Then, make the file `/etc/systemd/system/arcade-pad.service` and give it the following contents:
```
[Unit]
Description=Arcade pad (GPIO to USB serial)
After=multi-user.target

[Service]
ExecStartPre=/usr/bin/duo-pinmux -w B13/B13
ExecStartPre=/usr/bin/duo-pinmux -w B14/B14
ExecStartPre=/usr/bin/duo-pinmux -w B15/B15
ExecStartPre=/usr/bin/duo-pinmux -w B16/B16
ExecStart=/usr/bin/python3 /usr/local/bin/arcade_pad.py
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
```
Run `sudo systemctl daemon-reload && sudo systemctl enable --now arcade-pad.service`


# Pi 3:

Make the file `/etc/systemd/system/arcade-bridge.service` and give it the following contents:
```
[Unit]
Description=Arcade input bridge
Before=getty@tty1.service

[Service]
ExecStartPre=/sbin/modprobe uinput
ExecStart=/usr/bin/python3 /usr/local/bin/arcade_bridge.py
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
```
Run `sudo systemctl daemon-reload && sudo systemctl enable --now arcade-bridge.service`

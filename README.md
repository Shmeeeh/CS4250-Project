# Mini-Arcade Cabinet — Project Overview & Timeline

## Finished
## What We Are Building
Our goal is to build a working tabletop mini-arcade cabinet with a monitor display, speakers, and physical arcade controls (a joystick and buttons) that can play classic arcade and console games.

For the physical controls, we are using the [Thunderstick Studio GRS LED Single-Player Arcade DIY Kit](https://thunderstickstudio.com/products/grs-led-single-player-arcade-diy-kit?variant=43701902868709), which comes with the joystick, buttons, and wiring harnesses we need.

## Latest Project Updates & Design Changes

### 1. Switching to a Cardboard / DIY Cabinet Frame
In our original pitch, we planned to laser-cut a wooden frame in the campus makerspace. To keep the build simple, affordable, and easier to modify as we fit our parts together, we decided to build a custom cardboard/DIY cabinet frame instead. Using heavy-duty cardboard allows us to quickly cut mounting holes for the arcade joystick and buttons, route our wires cleanly, and adjust the layout around our monitor without waiting on laser-cutter scheduling.

### 2. Why We Are Using a Raspberry Pi 3 for the Display and Games
Originally, we looked into running everything on the Milk-V Duo S (SG2000) board, including testing DSI screen setups. However, the Milk-V Duo S does not have an HDMI port, and running full game emulation alongside high-resolution display output puts a heavy strain on the board.

To solve this, we are adding a **Raspberry Pi 3** to our setup:
- The **Raspberry Pi 3** has built-in HDMI output, so it will connect directly to our monitor display and run the game emulation software.
- The **Milk-V Duo S** will act as our dedicated **serial controller encoder board**, translating physical button presses and joystick movements into UART serial data that is sent to the Raspberry Pi 3.

### 3. How We Are Using the Arduino Core and Hardware UART for Input Handling
Instead of fighting with Linux device trees (`gpio-keys`) on the MilkV Duo S adding extra inter-core Linux software to share the USB-C port—we are using the **Arduino core (`remoteproc0`)** on the SG2000X to read all of the arcade controls and send them directly over Hardware UART:
1. **Wiring to GPIO:** Each directional switch on the joystick (Up, Down, Left, Right) and each arcade button is wired to a GPIO pin on the SG2000X Header J3 and a shared Ground (`GND`) pin.
2. **Polling with Pull-Up Resistors:** In our Arduino sketch, we configure each input pin as `INPUT_PULLUP`. When a button is not pressed, the pin reads `HIGH`. When a player presses a button or moves the joystick, the switch closes to ground and the pin reads `LOW`.
3. **Debouncing:** Physical arcade switches can "bounce" when pressed, registering multiple accidental clicks in a few milliseconds. Our Arduino loop checks that a pin state stays stable for 5–10 ms before registering a real press or release.
4. **Sending Data Over Hardware UART:** Because both the SG2000X Header J3 and the Raspberry Pi 3 use 3.3V logic, the Arduino core packages the state of all buttons and directions into a compact 3-byte serial packet (`[0xAA, HighByte, LowByte]`) and transmits it directly from `UART1_TX` (Pin 18) to the Raspberry Pi 3's `RXD` (Pin 10) over two jumper wires (TX and GND). A Python `uinput` bridge script on the Raspberry Pi 3 reads the serial stream and maps the inputs to virtual gamepad controls for the emulator.

### 4. Full 10-Input Controller Wiring & Firmware Complete
All ten inputs are now wired and running on the Arduino core (`remoteproc0`): four joystick directions (Pins 3, 5, 7, 11) plus Buttons A/B/X/Y and Start/Select (Pins 12, 13, 15, 23, 19, 21). The finished sketch lives at [`src/arcade_encoder/arcade_encoder.ino`](src/arcade_encoder/arcade_encoder.ino). It polls each pin with `INPUT_PULLUP`, debounces for 5 ms, packs the full controller state into a 16-bit value, lights the onboard blue LED while any input is held, and writes the 3-byte `[0xAA, HighByte, LowByte]` packet over `UART1` only when the state changes.

### 5. Alternative Last-Minute Method
As a sudden experiment, we attempted a method without using Arduino, instead having the Linux core on the Duo S directly send an emulation of a virtual gamepad over USB-C to the Pi 3. **Amazingly, this worked!** Now armed with two possible connection, we feel assured that we can test them both fully and utilize the one with the best performance.

This method was confirmed via testing it with a single button on the Pi 3 "RetroPie" interface, and having it recognize it the input as coming from a virtual gamepad.

The several scripts and instructions utilized in this method are in the folder [`alt_programs`](alt_programs/), with heading comments in each file explaining where they go.

### 6. Controller Communication Functional!
The alternative method worked wonders, being very responsive and very simple! We will move forward with this method.

---

## Project Timeline (Week 9 to Week 16)
We are currently in **Week 14** and have 2 weeks remaining until our final submission in **Week 16**.

| Week | Milestone & Tasks | Status |
| :--- | :--- | :--- |
| **Week 8** | Finalize the dual-board plan (SG2000X + Raspberry Pi 3), switch enclosure plan to a DIY cardboard cabinet, and document the Arduino core input handling design. | ✅ Completed |
| **Week 9** | Set up the Arduino core environment for the SG2000X and test reading a single arcade button and LED using a basic GPIO test sketch. A demo video of a button press powering the LED on the board and the button via the Arduino core is attached in the [`videos/`](videos/) folder. | ✅ Completed |
| **Week 10** | Wire all Thunderstick joystick directions and arcade buttons to the SG2000X GPIO header and write the full polling + debouncing Arduino code. | ✅ Completed |
| **Week 11** | Set up the Raspberry Pi 3 with the game emulator OS and verify HDMI video and speaker audio output on our monitor. | ✅ Completed |
| **Week 12** | Connect the SG2000X to the Raspberry Pi 3 over UART and configure the input so button presses on the SG2000X are recognized by the Raspberry Pi. | ✅ Completed |
| **Week 13** | Measure the monitor, speakers, and control layout, then cut and assemble the cardboard DIY arcade cabinet frame. | ✅ Completed |
| **Week 14 ** | Mount the joystick, buttons, SG2000X, Raspberry Pi 3, and monitor inside the cardboard cabinet and organize internal wiring. | ✅ Completed |
| **Week 15 (Current)** | Full system testing: playtest arcade games, fix any button lag or loose wires, and reinforce the cardboard frame where needed. | ✅ Completed |
| **Week 16 (Final Due Date)** | Final code cleanup, update all repository documentation, record demo/prepare final presentation, and submit project. | ✅ Completed |





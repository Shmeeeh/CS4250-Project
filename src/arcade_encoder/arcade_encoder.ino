#include <Arduino.h>

#define NUM_INPUTS 10
#define DEBOUNCE_DELAY_MS 5
#define UART_BAUD 115200
#define ONBOARD_LED_PIN 0

// 10 valid Milk-V Duo S Header J3 GPIO pins
// Skips Pin 0 (Blue LED), UART0 (8/10), Pin 16 (JTAG_CPU_TRST), and UART1 (18/22)
const uint8_t INPUT_PINS[NUM_INPUTS] = {
    3,  // Bit 0: Joystick UP
    5,  // Bit 1: Joystick DOWN
    7,  // Bit 2: Joystick LEFT
    11, // Bit 3: Joystick RIGHT
    12, // Bit 4: Button A
    13, // Bit 5: Button B
    15, // Bit 6: Button X
    23, // Bit 7: Button Y (swapped from Pin 16 to XGPIOB_15)
    19, // Bit 8: Start
    21  // Bit 9: Select / Coin
};

uint16_t currentButtonState = 0;
uint16_t lastSentState = 0;
uint8_t lastRawReading[NUM_INPUTS];
unsigned long lastDebounceTime[NUM_INPUTS];

void setup() {
    // UART1 maps to Header J3 Pin 18 (UART1_TX)
    Serial1.begin(UART_BAUD);

    pinMode(ONBOARD_LED_PIN, OUTPUT);

    // 3 quick flashes confirm the new 10-input sketch booted on remoteproc0
    for (uint8_t i = 0; i < 3; i++) {
        digitalWrite(ONBOARD_LED_PIN, HIGH);
        delay(80);
        digitalWrite(ONBOARD_LED_PIN, LOW);
        delay(80);
    }

    for (uint8_t i = 0; i < NUM_INPUTS; i++) {
        pinMode(INPUT_PINS[i], INPUT_PULLUP);
        lastRawReading[i] = HIGH;
        lastDebounceTime[i] = 0;
    }
}

void loop() {
    unsigned long now = millis();

    for (uint8_t i = 0; i < NUM_INPUTS; i++) {
        uint8_t reading = digitalRead(INPUT_PINS[i]);

        if (reading != lastRawReading[i]) {
            lastDebounceTime[i] = now;
            lastRawReading[i] = reading;
        }

        if ((now - lastDebounceTime[i]) >= DEBOUNCE_DELAY_MS) {
            if (reading == LOW) {
                currentButtonState |= (1 << i);
            } else {
                currentButtonState &= ~(1 << i);
            }
        }
    }

    // Light onboard blue LED whenever ANY of the 10 inputs is held
    digitalWrite(ONBOARD_LED_PIN, currentButtonState != 0 ? HIGH : LOW);

    // Send 3-byte packet [0xAA, HighByte, LowByte] over UART1 on state change
    if (currentButtonState != lastSentState) {
        uint8_t packet[3];
        packet[0] = 0xAA;
        packet[1] = (uint8_t)((currentButtonState >> 8) & 0xFF);
        packet[2] = (uint8_t)(currentButtonState & 0xFF);

        Serial1.write(packet, 3);
        lastSentState = currentButtonState;
    }

    delayMicroseconds(500);
}

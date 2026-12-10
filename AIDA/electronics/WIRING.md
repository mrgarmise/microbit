# D01 electrical design

Use isolated controller USB and actuator power with one low-voltage signal ground reference. The actuator supply uses an in-line DC fuse and physical disconnect. Size the plug, switch and wire for the actual protection parts and route both outgoing and return wires as pairs. Fuse and protect before testing. Make the selector guards and cover accessible only with the disconnect off.

```mermaid
flowchart LR
  USB[Charlie USB data and logic power] --> MB[micro:bit V2 and edge breakout]
  DC[Regulated 12 V SELV supply] --> F[5 A fuse and drive disconnect]
  F --> VM[A4988 VMOT with local 100 µF]
  F --> BUCK[5 V 5 A DC converter]
  BUCK --> SRV[4 A fused 5 V servo distribution]
  SRV --> EY[Three SG90 eye servos]
  SRV --> BUF[AHCT125 servo signals]
  MB -->|P0 P1 P2 and P9 arm| BUF
  BUF --> EY
  MB -->|P8 STEP P12 DIR P15 nEN| VM
  VM -->|two bipolar pairs| MOT[NEMA 17]
  MB -->|3.3 V and pull-ups| OPT[3 slit optos]
  OPT -->|P13 P14 P16| MB
  MB -->|internal| LED[5x5 red matrix]
  F --- GND((Signal star ground))
  MB --- GND
  VM --- GND
  BUCK --- GND
```

| Signal | Pin | Audit and final setup |
|---|---|---|
| Left yaw, right yaw, shared pitch | P0, P1, P2 | PWM on connector. Use the same 20 ms servo period and measured pulse window. Disable touch detection on these pins. P0 is an audio-routing candidate and must remain reserved for servo. |
| Servo arm | P9 | V2 GPIO, former V1 matrix sharing makes V1 incompatible with this assignment. Pull transistor base down. With P9 low or high-Z, OE at 5 V disables the three AHCT outputs. Add servo-side 47 kΩ pulldowns if idle level proves sensitive. |
| STEP/DIR | P8/P12 | Free GPIO in intended V2 mode, check accessory use. 10 kΩ STEP pulldown and DIR pulldown. Keep STEP low while disabled. |
| Stepper enable | P15 | SPI MOSI convention, used as GPIO. 10 kΩ pull up to the logic rail, active low; CE is disabled when VDD absent. Tie RESET/SLEEP high on the selected carrier as documented; strap MS1/MS2 high, MS3 low for 1/8 step. Verify actual translator timing. |
| Gray B0, B1 and strobe | P13, P14, P16 | External SPI convention; SPI stays unused. Opto collector to input with 10 kΩ pull-up to 3.3 V, emitter to GND, beam blocked reads high. Each IR LED gets 220 Ω from 3.3 V. Allow roughly 30 mA for optos + logic, verify actual breakout capability and thresholds before wiring. |
| Display / audio | Internal / host | Matrix stays enabled. Host plays Charlie speech and streams mouth frames. Documented API can disable audio on the edge and internal speaker separately. Verify pins remain under servo PWM before any onboard audio experiment. |

The 5 V power line never connects to the micro:bit edge 3V, USB rail or signal pins. Put local 1000 µF reservoir on the servo branch, 100 nF at the buffer, and ≥47 µF close to VMOT to suppress cable ringing. The A4988 handles winding recirculation. Never mate the stepper connector energized. Check phase pairs by resistance. Verify sense-resistor marking and use the carrier formula for current limit rather than copying a Vref from another board. At 0.9 A current limit the selected carrier still needs airflow and temperature validation.

**Power budget.** SG90 current has no lot measurement or confirmed vendor stall value here. Reserve 0.9 A per servo transient/stall, 2.7 A required and 5 A regulator rating, about 1.85× peak current margin. With 85% converter efficiency, 5 V × 2.7 A / (12 V × 0.85) = 1.32 A upstream. Add 2.0 A conservative driver input and 0.12 A distribution margin: 3.44 A reserved versus 5 A, about 1.45×. These estimates are distinct from micro:bit USB current and 0.9 A winding current. Log rail sag, idle current and simultaneous peak current with the gear disconnected before validating any loaded motion. Use short separated return wiring and keep the supply outside the enclosure. Add a screened vent path and confirm enclosure temperature during the first sustained runs.

**Runtime.** The selected MakeCode/CODAL candidate exposes PWM support on P0/P1/P2 and separate display resources on V2. Documentation does not establish that three active 50 Hz servos and a continuously refreshed matrix are clean across this exact firmware build. No on-device, compile or scope test was performed. Prove three distinct pulses under static, refresh and asynchronous serial loads, then check boot, reset, disconnect, P9 buffer state, and servo idle behavior. If the MakeCode runtime fails, evaluate a CODAL/nRF52 implementation with one three-channel PWM peripheral and the built-in matrix preserved. Keep Charlie-host audio in this revision.

Sources for pin mapping, audio routing and electrical requirements. [Micro:bit edge connector](https://tech.microbit.org/hardware/edge-connector/) · [V2 schematics](https://tech.microbit.org/hardware/schematic/) · [MakeCode PWM/servo APIs](https://makecode.microbit.org/reference/pins) · [MakeCode audio routing](https://makecode.microbit.org/reference/pins/set-audio-pin-enabled) · [A4988 carrier](https://www.pololu.com/product/1182)

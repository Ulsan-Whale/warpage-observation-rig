# U1 controller firmware (Rev.C)

Firmware for the main controller U1 in drawing WR-E01. Hardware safety (S1 E-stop, S2 door, TL1 independent limiter → K1) does not depend on this code: U1 can only switch SSR1, never close K1.

| Path | Content |
|---|---|
| `warpage_controller/warpage_controller.ino` | Arduino entry point: pins, sensors (MAX31865 Pt100, MAX31856 type K), serial commands, 1 s SSR time-proportioning |
| `warpage_controller/controller_core.{h,cpp}` | Hardware-free logic: cascade PI (CH3 outer → block set-point, CH1 inner → duty), latching interlock |
| `test/test_core.cpp` | Host tests with a block/specimen thermal plant |

## Control law
- **P mode** (simulator default): block command = ref + 10 + 0.65·(ref − CH3). The specimen settles below the target at high temperature: −8.2 °C at 245 °C, −2.2 °C at 150 °C, and +1.9 °C at 85 °C. This is the proportional offset that the browser simulator shows.
- **PI mode**: block command = ref + 2.0·e + ∫0.01·e dt. The integral only runs after the ramp ends and while |e| ≤ 10 °C, and it stops at the command limits (anti-windup).
- **Inner loop**: duty = 0.0125·e_block + ∫2×10⁻⁵·e_block dt. The plant is about 3.6 K/W and 175 J/K, which gives a closed-loop block response of τ ≈ 140 s, the same as the simulator's block lag.

## Interlock
Faults: 1 E-stop, 2 door, 3 sensor (NaN or chip fault), 4 over-temperature (software limit, or K1 dropped by TL1). Any fault latches with duty 0. `RESET` is accepted only when the cause is gone and both block and specimen are ≤ 45 °C. After a reset the heater stays off until a new `START`.

## Test
```
g++ -std=c++17 -Wall test/test_core.cpp warpage_controller/controller_core.cpp -o test_core && ./test_core
```
Expected output (2026-12-09):
```
P  245: 236.79   PI 245: 245.09 (max 245.13)   P 150: 147.79   PI 150: 150.00   P 85: 86.89   PI 85: 85.00 (max 86.34)
all tests passed
```
The P-mode steady states match the simulator: 236.78, 147.79 and 86.89 °C.

## Not yet verified
- The Arduino Uno target build and host tests passed in [Actions run 2](https://github.com/Ulsan-Whale/warpage-observation-rig/actions/runs/48252693452), commit ec4e03d. The sketch has not been flashed to a physical board. Check the pin polarity against the wired switches with the heater leads disconnected.
- Plant constants (3.6 K/W, 175 J/K, specimen gain 0.90, τ 115 s) are model values. Re-tune both loops from the first measured step response.

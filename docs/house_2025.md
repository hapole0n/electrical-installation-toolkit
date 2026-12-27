# The house of January 2025, calculated again

**Study tool. It does not replace a qualified designer, the standards in force and a measurement.** This page is written by `installkit report` from `design/house_2025.yaml`.

Installed 19305 W, with the demand factor 0.8 it is 15444 W, 23.5 A in each phase. Allowed 16000 W, main fuse 32 A.

## Circuits

| Nr | Circuit | Cable | Breaker | Current | The cable carries | Voltage drop 2025 | now | Fault current at the end | needed | longest cable |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | electric cooker | 20 m, 2.5 mm2 | B16 | 11.40 A | 20.2 A | 1.04 % | 1.05 % | 223 A | 80 A | 116 m |
| 2 | workstation | 10 m, 2.5 mm2 | B16 | 1.51 A | 20.2 A | 0.40 % | 0.45 % | 274 A | 80 A | 116 m |
| 3 | computer and printer | 10 m, 2.5 mm2 | B16 | 4.58 A | 20.2 A | 0.49 % | 0.64 % | 274 A | 80 A | 116 m |
| 4 | light in the rooms | 15 m, 1.5 mm2 | B10 | 1.14 A | 14.6 A | 0.45 % | 0.54 % | 204 A | 50 A | 123 m |
| 5 | light in kitchen and bathroom | 22 m, 1.5 mm2 | B10 | 0.69 A | 14.6 A | 0.43 % | 0.51 % | 170 A | 50 A | 123 m |
| 6 | sockets in the kitchen | 25 m, 2.5 mm2 | B16 | 10.41 A | 20.2 A | 1.09 % | 1.93 % | 204 A | 80 A | 116 m |
| 7 | sockets in the bathroom | 17 m, 2.5 mm2 | B16 | 6.09 A | 20.2 A | 0.67 % | 0.99 % | 236 A | 80 A | 116 m |
| 8 | general sockets | 50 m, 2.5 mm2 | B16 | 10.53 A | 20.2 A | 1.86 % | 3.53 % | 143 A | 80 A | 116 m |
| 9 | washing machine | 13 m, 2.5 mm2 | B16 | 8.24 A | 20.2 A | 0.68 % | 1.01 % | 256 A | 80 A | 116 m |
| 10 | fridge | 26 m, 2.5 mm2 | B16 | 0.46 A | 20.2 A | 0.39 % | 0.44 % | 201 A | 80 A | 116 m |
| 11 | air conditioning | 11 m, 2.5 mm2 | B16 | 10.39 A | 20.2 A | 0.77 % | 1.05 % | 268 A | 80 A | 116 m |

Voltage drop: with the main feeder, wires at 20 degrees, limit 4 %. Fault current: wires at 70 degrees, 0.9 of 230 V. Longest cable: up to this length the fault current opens the breaker at once.

## Cables and the energy of the fuses

| Cable | needed | chosen |
|---|---|---|
| overhead line | 4.36 mm2 | 70 mm2 |
| service cable | 4.36 mm2 | 25 mm2 |
| main feeder | 0.55 mm2 | 10 mm2 |

## What was different in 2025

| What | Report of 2025 | Now | Why |
|---|---|---|---|
| Fault current at the last general socket | 321 A | 170 A, with warm wires 143 A | The factor 2 for the way back was written down and not multiplied. The reactance of the feeder was mixed up with its resistance |
| Condition for the breaker B16 | 321 A < 680 A | 143 A > 80 A | The current has to be larger than five times 16 A. The 680 A have no source in the report |
| Voltage drop, general sockets | 1.86 % | 3.53 % | One wire was counted. In a one-phase circuit the current flows there and back |
| Reactance of the overhead line | 0.0704 ohm | 0.0246 ohm | The value for one kilometre was not multiplied by 0.35 km |
| Resistance of the transformer | 0.040 ohm | 0.0328 ohm | 2.05 % was rounded to 2.5 % |
| Peak current at the end of the overhead line | 2.55 kA | 1.60 kA | R/X is 1.458, the decimal point was one place too far left (0.1458) |
| Three-phase short circuit at the cooker | 203 A | 502 A | Three phases need no way back, and the sum of the reactances was made of resistances |
| List of materials: B16 one phase | 7 | 8 | Sum of the circuits in the table of the report |
| List of materials: B10 one phase | 1 | 2 | Sum of the circuits in the table of the report |
| List of materials: cable 1.5 mm2, m | 25 | 37 | Sum of the circuits in the table of the report |
| List of materials: cable 2.5 mm2 for one phase, m | 110 | 162 | Sum of the circuits in the table of the report |

Places where the report has two values for the same thing: service cable 35 and 25 mm2, cable of the cooker 4 and 2.5 mm2, length of the fridge circuit 26 and 22 m, power of the air conditioning 2270 and 2770 W, its breaker B16 in the text and B10 on the drawing, current of the computer 4.85 and 4.58 A, main feeder NYY-J 5x10 in the text and NA2XY 4x3,5 on the drawing. The currents of the two light circuits are exchanged in the table.

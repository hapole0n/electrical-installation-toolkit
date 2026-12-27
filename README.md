English | [Polski](README.pl.md)

# electrical-installation-toolkit

![A machine on a 50 m extension reel has a fault to its metal case. 71.5 A flow, the breaker stays on for 17 seconds. With a residual current device it is off after 22 ms. Beside it photos of the meters from our lab](docs/assets/banner.webp)

[![CI](https://github.com/hapole0n/electrical-installation-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/electrical-installation-toolkit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-000080)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.11%2B-008080)

**This is a study tool. It does not replace a qualified designer, the standards in force and a measurement. Electricity can kill.**

In January 2025 I designed the electrical installation of a house for a course. My report says that a fault to the metal case at the last socket draws 321 A and that the breaker opens at once. In December 2026 I looked at it again. I had written down the factor 2 for the way back and then not multiplied by it: with the same numbers it is 170 A, and with warm wires 143 A.

The breaker needs 80 A, so on paper this circuit still meets the condition. Whether a real house is safe is shown only by a measurement. With a 50 m extension reel in that socket only 71.5 A are left, and the slowest breaker that the standard allows then takes about **17 s**. A residual current device, measured in class, needs **22 ms**.

## A fault in the garden

![Four cases one after another: the last socket, a reel with the breaker only, the same reel with a residual current device, a reel with a broken protective wire. Below them the current as on an oscilloscope and the current through the person over time](docs/assets/fault.webp)

A wire inside the machine touches the metal case. Somebody has the left hand on the case and stands on a metal grate that is connected to the earth bar of the house.

| | Switched off | Fault current | On the case | Through the person |
|---|---|---|---|---|
| 1. Last socket, breaker only | by the breaker after 10 ms | 143 A | 62 V | 62 mA |
| 2. Reel, breaker only | by the breaker, up to 17 s. Allowed are 0.4 s | 71.5 A | 83 V | 83 mA |
| 3. Reel, residual current device | by the device after 22 ms | 71.5 A | 83 V | 83 mA |
| 4. Reel with a broken protective wire, residual current device | by the device after 22 ms. The breaker alone never opens | 0.2 A | 206 V | 206 mA |

The house of 2025 has residual current devices on all circuits. Cases 1 and 2 leave them out to show what the breaker does alone.

A longer cable makes the fault current smaller and the voltage on the case higher, because more of the loop lies between the case and the earth bar. Both changes go in the wrong direction.

![Trip curve of a B16 breaker: a band between the fastest and the slowest allowed breaker. 143 A lie where every breaker opens at once, 71.5 A lie inside the band](docs/assets/trip_curve.png)

A breaker B16 may open at once from 48 A and has to from 80 A. At 71.5 A one good breaker opens in a few milliseconds and another one waits until its bimetal is hot. The design has to count on the slow one. Behind this socket the limit is a reel of 39 m with 1.5 mm² or 65 m with 2.5 mm². This is calculated for this one socket and is not a rule for other houses.

With the slow breaker the cable of the reel may get too hot as well: 71.5 A for 17 s is about 87 000 A²s, and the formula for heating by a fault allows about 30 000 for 1.5 mm² of copper in PVC. Above 5 s it is only a rough guide, because it leaves out the heat that the wire gives off.

All this is the bad case: wires at 70 degrees and 0.9 of the voltage. With cold wires and the full 230 V the same reel gives 95 A, and the breaker opens at once. A test on a cool morning would not show the problem.

## The house

![Eleven circuits: fault current at the end of each one against the current that the breaker needs, voltage drop in the report and now](docs/assets/circuits.png)

All 11 circuits pass. The general sockets have the smallest reserve: the voltage drop is 3.53 % of the 4 % allowed, my report had 1.86 %. With 2300 W the cable may be 57 m long, and it is 50 m.

The whole house is one file, [design/house_2025.yaml](design/house_2025.yaml). The table with every circuit and the list of 11 differences to the report are in [docs/house_2025.md](docs/house_2025.md).

## Six residual current devices

![Our handwritten sheet: six devices, trip currents and times](docs/assets/rcd_sheet.webp)

In March 2025 four of us measured at which current and how fast six devices open. The report says that all of them are within the limits. The numbers say something else in three places:

![Measured times of the six devices against the allowed ranges, device 3 is too slow at five times the rated current](docs/assets/rcd.png)

- **Device 3 is too slow.** At five times the rated residual current it needs 52 ms, and as far as I know the limit is 40 ms. We compared all times with 300 ms, which is the limit for the rated current.
- **Device 4 opened too early**, twice: at 47 and 48.9 mA, allowed are 50 to 100. The report says on page 7 that no device did this and on page 15 that number 4 may be damaged.
- **Device 5 is another device.** In the report it is a selective one for 30 mA, but it opened at 224 mA. On the sheet it is 300 mA, type AC, and the measurement fits.

One column of the report is a "resistor in ohms" with 30, 60 and 150. These are milliamperes, 1, 2 and 5 times 30 mA. A larger resistor would make the current smaller.

## The display says 0.99

![Eleven photos of the green lab board as a film: the regulator switches capacitors, the meters show current and power factor](docs/assets/lab.webp)

In October 2024 three of us measured the compensation of reactive power. The film is made of the 11 photos in our report: the load changes and the regulator switches capacitors on and off. In row 10 the report repeats the numbers of row 11, and the photo still shows the right ones.

Before that we added capacitors step by step to a constant load. The display of the regulator went from 0.23 to 0.99, and our report says that the compensation works well.

![Power factor on the display and from wattmeter and ammeter, current from the grid measured and expected](docs/assets/power_factor.png)

The ammeter disagrees. At 0.99 the 600 W of this load need 0.88 A, and it showed 2.48 A. Power divided by volts and amperes gives 0.35.

I do not know where the rest of the current comes from. Harmonics would be the first thing to check, because the display and the wattmeters hardly notice them. But the current of the capacitors agrees with the formula within 2 %, and that leaves little room for them. The regulator has a display for harmonics, and we did not write it down.

With all six capacitors the pointer of the second wattmeter went below zero and the current from the grid was higher again, 2.51 A after 2.43 A: too many capacitors. For a power factor of 0.95 the formula gives 47 µF. On the board 46.5 µF gave 0.86 and 52.5 µF gave 0.99.

![The board: four digital meters, the regulator with its display, two wattmeters with pointers and many wires](docs/assets/board.webp)

## How the fault current is calculated

```mermaid
flowchart LR
    Y[house_2025.yaml] --> L[fault loop]
    L --> B[breaker: how fast]
    L --> V[voltage on the case]
    M[times measured in class] --> D[residual current device]
    B --> P[current and time through the person]
    V --> P
    D --> P
    P --> C[curve c1]
```

The current goes from the transformer through the phase wire to the fault and back through the protective wire. Every cable counts twice, with wires at 70 degrees:

```text
transformer 100 kVA and the grid              0.033 ohm    and 0.065 ohm of reactance
overhead line, 350 m, aluminium 70 mm2    2 x 0.182
service cable, 30 m, aluminium 25 mm2     2 x 0.044
main feeder, 20 m, copper 10 mm2          2 x 0.044
circuit 8, 50 m, copper 2.5 mm2           2 x 0.435
                                          ---------
loop with all reactances                      1.447 ohm

0.9 x 230 V / 1.447 ohm = 143 A,  on the case 143 A x 0.435 ohm = 62 V
```

The current over time is the exact solution for one resistance and one inductance. Nearly all of this loop is resistance, so the first wave is not higher than the others. For a person the program takes 1000 ohm and compares current and time with the curve c1 of IEC 60479-1, below which fibrillation of the heart is improbable.

### Numbers from standards

They are typed from memory or from the catalogues in my report. **All of them have to be compared with the standard in force before anybody uses them.**

| Number | Here | Where to check it |
|---|---|---|
| B16 opens at once | from 48 A possible, from 80 A certain | EN 60898-1 |
| Slow part of the breaker | 1 to 60 s at 2.55 times the rated current, more than an hour at 1.13 times | EN 60898-1 |
| Residual current device | 300, 150, 40 ms at 1, 2, 5 times, with S 130-500, 60-200, 50-150 ms | EN 61008-1 |
| Time to switch off a socket circuit | 0.4 s | PN-HD 60364-4-41 |
| Current capacity, 1.5 and 2.5 mm² | 19.5 and 27 A, times 0.75 for the way of laying, as in the report | PN-HD 60364-5-52 |
| Heating by the fault, copper and aluminium in PVC | 115 and 76 A s½/mm², for times up to 5 s | PN-HD 60364-4-43 |
| Curve c1, left hand to feet | 500 mA at 10 ms, 50 mA at 1 s, 40 mA from 3 s | IEC 60479-1 |

## What went wrong and what I changed

| Where | Mistake | Now |
|---|---|---|
| Fault current, 2025 | "2(...)" was written, the sum was made without the 2, and the resistance of one cable went into the reactances: 321 A | 170 A with the same numbers, 143 A with warm wires |
| Condition, 2025 | "321 A < 680 A", so it is fine | The current has to be larger than 80 A |
| Voltage drop, 2025 | One wire, the current needs two | 3.53 % in place of 1.86 % |
| Peak current, 2025 | R/X is 1.458, the report has 0.1458: 2.55 kA | 1.60 kA |
| List of materials, 2025 | 7 breakers B16 for 8 circuits, 110 m of cable for 162 m | Counted from the circuits |
| First film in this repository | The current went from hand to hand. The curve c1 is for the way from the left hand to the feet, hand to hand counts only 0.4 of it | The person stands on a grate |
| First table of the devices | Two times and one current came from the report | They are taken from the sheet |

## Run it

```bash
git clone https://github.com/hapole0n/electrical-installation-toolkit
cd electrical-installation-toolkit
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[pictures,dev]"
installkit check
installkit fault --length 50 --reel 50
installkit fault --length 50 --reel 50 --rcd
installkit compensation
installkit rcd
pytest
```

`fault` also knows `--cut-pe` (broken protective wire), `--cold`, `--breaker C16` and `--reel-section 2.5`. For another house copy the file in `design/` and run `installkit --house my.yaml check`. On Windows activate with `.venv\Scripts\activate`.

`installkit results` writes all numbers of this page to [results.json](results.json), `installkit report` writes the page of the house, `python tools/pictures.py fault` draws the film again. The films in full quality are in the [release](https://github.com/hapole0n/electrical-installation-toolkit/releases/latest).

| Folder | What |
|---|---|
| `design/`, `data/` | the house, the tables measured in the two labs |
| `src/installkit/` | cables, fault loop, breaker, fault in time, devices, compensation, command line |
| `tests/` | 50 tests, every formula with its calculation written out |
| `tools/` | films and charts |
| `docs/photos/` | photos from the lab reports |
| `coursework/` | three pictures of the report from October 2024, unchanged |

## Limits

- Nothing here was measured in a real house. A real fault loop is measured with an instrument before the installation is used.
- The body has 1000 ohm here. In reality it depends on the voltage, the skin, water and shoes, and it can be less.
- A reel that stays wound up gets hotter under load than a cable on the ground. Above 70 degrees its wires have more resistance than here, and the fault current is smaller.
- The slow part of the breaker is one bimetal with one time constant, set to one point of the standard. The curve of the maker is more exact.
- The 22 ms are the mean of three measurements on one device at five times its rated current.
- The transformer counts with the same impedance for all kinds of faults. An arc at the fault would make the current smaller.
- The fuse of the overhead line is not checked for a fault on the line itself.

## About

Coursework of my first degree at Lublin University of Technology: project of a house for Safety of Electrical Devices (January 2025, my own), compensation of reactive power for Design of Electrical Devices (October 2024, with Illia Lipsha and Krzysztof Lisek), residual current devices for Electrical Installations and Lighting (March 2025, with Illia Lipsha, Krzysztof Lisek and Dar Ulasik). The simulation, the tests and the films are from December 2026.

The reports are not here, they carry my album number and material of the university. Tables are typed from them. On the photos people in the background and numbers of the equipment are cut out or covered. The three files in `coursework/` were put into git in December 2026, their commits carry the date of the report. Everything else carries the day on which it was written.

Code, photos and pictures: [MIT](LICENSE). Fonts in `tools/style/fonts`: SIL Open Font License. Contact: mail@kropyva.com

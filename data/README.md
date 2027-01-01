# Tables measured in class

Typed from our reports and from the photos of the handwritten sheets. Where the two differ, the sheet or the photo of the meter counts.

| File | What |
|---|---|
| `compensation_constant_load.csv` | October 2024, constant load, capacitors added step by step |
| `compensation_variable_load.csv` | the same board, eight loads, each without and with capacitors |
| `compensation_automatic.csv` | the regulator works by itself, one row for each photo in `docs/photos/meters_NN.jpg` |
| `rcd_devices.csv` | March 2025, six residual current devices: `_sheet` from the handwritten sheet, `_report` from the typed report |
| `rcd_trip_current.csv` | current at which the device opened, three times, mA |
| `rcd_trip_time.csv` | time until it opened at 1, 2 and 5 times the rated residual current, three times, ms |

`U_V` is the voltage between two phases, `I1_A` the current from the grid, `I2_A` of the load, `I3_A` of the capacitors. `P1_W` is the wattmeter in one phase, the power of all three is three times as large. `Q_var` is the second wattmeter with the voltage of the two other phases: its reading times the root of three is the reactive power. `cos_meter` is the display of the regulator, `C_uF` the sum of the capacitors that were switched on.

Differences between sheet and report:

- `compensation_automatic.csv`, row 10: the report repeats row 11, the numbers here are read from the photo. The second ammeter reflects light, its 4.43 A are uncertain in the last digit. The power (135 W) is from the report.
- `compensation_variable_load.csv`: the report has 5 to 20 W more than the sheet, both columns are here. In row 1 with capacitors the report has 0.68 A for the load, the sheet 0.87 A. For three rows the sheet does not say which capacitors were on.
- `rcd_devices.csv`: device 2 is type A and not AC, device 5 is 300 mA AC and not a selective one for 30 mA.
- `rcd_trip_time.csv`, device 4 at five times: 26 and 25 ms on the sheet, 24 and 24 in the report. `rcd_trip_current.csv`, device 6: 208 mA on the sheet, 206 in the report.

#!/usr/bin/env python3
"""
Yaesu FT-5DR ADMS-14 memory-channel CSV generator.
Produces the 54-field-per-row format ADMS-14 imports (900 rows).

Key gotchas baked in (see README):
  - CTCSS must be exact standard tones ("94.8 Hz", not "94.0 Hz").
  - Channel names: plain alphanumeric only (no spaces, no underscores).
  - Airband (108-137 MHz): Operating Mode = AM, DIG/ANALOG = AM,
    DG-ID = "-" (dash), step 25.0KHz.
  - Never open/re-save the output in Excel (it corrupts "+RPT"/"-RPT").
"""

def row(ch, rx, tx, off, ofdir, opmode, digana, name, tonemode, tone,
        step, rxdg="RX 00", txdg="TX 00"):
    f = [str(ch), "OFF", rx, tx, off, ofdir, "ON", opmode, digana, "ON",
         name, tonemode, tone + " Hz", "023", "RX Normal TX Normal",
         "1600 Hz", rxdg, txdg, "High (5W)", "OFF", "ON", step]
    f += ["OFF"] * 30          # 24 memory-bank flags + spares
    f += ["", "0"]             # empty + Check (do not edit)
    return ",".join(f)

def empty(ch):
    return ",".join([str(ch)] + [""] * 52 + ["0"])

VHF, UHF, AIR = "5.0KHz", "25.0KHz", "25.0KHz"

# (name, RX, TX, offset, dir, tonemode, tone, step, kind)
#   kind: "A"=analog FM  "D"=C4FM digital (DN)  "M"=airband AM
channels = [
    ("SIMPLEX",  "146.52",  "146.52",  "0",   "OFF",   "OFF",  "88.5",  VHF, "A"),
    ("RPTMINUS", "145.24",  "144.64",  "0.6", "-RPT",  "OFF",  "88.5",  VHF, "A"),
    ("RPTPLUS",  "147.345", "147.945", "0.6", "+RPT",  "TONE", "88.5",  VHF, "A"),
    ("UHFSMPLX", "446.0",   "446.0",   "0",   "OFF",   "OFF",  "88.5",  UHF, "A"),
    ("UHFRPT",   "434.9",   "439.9",   "5.0", "+RPT",  "TONE", "123.0", UHF, "A"),
    ("AIRBAND",  "121.5",   "121.5",   "0",   "OFF",   "OFF",  "88.5",  AIR, "M"),
    ("C4FMDIG",  "438.8",   "438.8",   "0",   "OFF",   "OFF",  "88.5",  UHF, "D"),
    ("MARINE",   "156.8",   "156.8",   "0",   "OFF",   "OFF",  "88.5",  UHF, "A"),
]

lines = []
for i, c in enumerate(channels, start=1):
    name, rx, tx, off, ofdir, tm, tone, step, kind = c
    if kind == "M":     # airband: AM + dash DG-ID
        lines.append(row(i, rx, tx, off, ofdir, "AM", "AM", name, tm, tone, step, "-", "-"))
    elif kind == "D":   # C4FM digital
        lines.append(row(i, rx, tx, off, ofdir, "FM", "DN", name, tm, tone, step))
    else:               # analog FM
        lines.append(row(i, rx, tx, off, ofdir, "FM", "FM", name, tm, tone, step))
for ch in range(len(channels) + 1, 901):   # ADMS expects 900 rows
    lines.append(empty(ch))

with open("FT5D_example.csv", "w", newline="") as fh:
    fh.write("\n".join(lines) + "\n")
print("Wrote FT5D_example.csv (%d channels + empties = 900 rows)" % len(channels))

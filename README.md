# Yaesu FT-5DR — ADMS-14 CSV Import Guide & Gotchas

🌐 **English · [Português](README.pt.md) · [Español](README.es.md)**

Programming the **Yaesu FT-5DR/DE** by importing a CSV into **ADMS-14** often fails with a
cryptic **"Import error"** — no line number, no field, nothing. This repo documents the
non-obvious pitfalls (learned the hard way over a very long debugging session) so you don't
lose hours like we did.

It includes:
- This guide (the gotchas + the exact 54-field CSV format).
- [`FT5D_example.csv`](FT5D_example.csv) — a ready template with one channel of **every type** (2m/70cm simplex, +/- repeaters with tone, **airband AM**, C4FM digital, marine).
- [`generate_ft5d_csv.py`](generate_ft5d_csv.py) — a small Python generator you can adapt.

---

## The workflow (SD card, no cable needed)

1. **Radio:** hold `[F menu]` → **SD CARD** → **1 BACKUP** → **Write to SD** → wait for `COMPLETED`.
2. **PC / ADMS-14:** `Communications → Get Data from SD card` → open `FT5D/BACKUP/BACKUP.dat`
   (this loads your radio's current data — **required before importing**).
3. `File → Import → CSV` → your CSV.
4. Review in the **Memories** tab.
5. `File → Save` (keep a `.ft5d` backup) → `Communications → Send Data to SD card`.
6. **Radio:** hold `[F menu]` → **SD CARD** → **1 BACKUP** → **Read from SD** (radio restarts with the memories).

---

## The gotchas — each one fails the WHOLE import with no useful error

### 1. Invalid CTCSS tone kills everything
The CTCSS value must be an **exact standard EIA tone**. Typos that look fine will fail the
entire file:
- `94.0 Hz` ❌ → `94.8 Hz` ✅
- `141.8 Hz` ❌ → `141.3 Hz` ✅

Validate every tone against the standard list (67.0, 69.3, 71.9, … 250.3, 254.1).

### 2. Channel names: plain alphanumeric only
**No underscores, no spaces.** These fail:
- `SAN_FERN` ❌ · `SAN FERN` ❌ → `SANFERN` ✅

### 3. Airband (108–137 MHz) — the big one
Air-band frequencies **cannot** be stored as normal FM memories. They must use the exact
format the radio itself uses:

| Field | Value for airband |
|---|---|
| Operating Mode (field 8) | **`AM`** |
| DIG/ANALOG (field 9) | **`AM`** |
| RX DG-ID (field 17) | **`-`** (dash) |
| TX DG-ID (field 18) | **`-`** (dash) |
| Step (field 22) | `25.0KHz` |

Using `FM`, or DG-ID `RX 00` / `TX 00` on an airband frequency → **import fails**.

> **Pro tip:** for any tricky channel type, manually program **one** example on the radio,
> back it up to SD, `Get Data from SD` in ADMS, then `File → Export → CSV` and look at how the
> radio formatted it. Replicate that exactly. That's literally how we cracked the airband format.

### 4. Marine (156–162 MHz)
Regular **FM** — imports fine as a normal channel.

### 5. Frequencies & offset
- Decimal MHz, trailing zeros optional: `146.52`, `147.345`.
- **TX = RX ± offset** — compute the TX frequency (e.g. RX `147.345`, +0.6 → TX `147.945`).
- Offset direction: `+RPT`, `-RPT`, or `OFF`.

### 6. Never round-trip the CSV through Excel
Excel turns `+RPT` / `-RPT` into `#NAME?` formula errors and corrupts the file. Edit as
**plain text** or generate it programmatically.

---

## The 54-field row format

```
1  Channel number
2  Skip           (OFF)
3  RX frequency   (MHz, e.g. 146.52)
4  TX frequency   (MHz, RX±offset)
5  Offset freq    (0 / 0.6 / 5.0)
6  Offset dir     (OFF / +RPT / -RPT)
7  (constant)     ON
8  Operating Mode (FM / AM)
9  DIG/ANALOG     (FM / AMS / DN / AM)
10 (constant)     ON
11 Name           (plain alphanumeric)
12 Tone mode      (OFF / TONE)
13 CTCSS          ("88.5 Hz")
14 DCS            (023)
15 DCS polarity   (RX Normal TX Normal)
16 User CTCSS     (1600 Hz)
17 RX DG-ID       (RX 00  |  "-" for airband)
18 TX DG-ID       (TX 00  |  "-" for airband)
19 TX power       (High (5W))
20 (constant)     OFF
21 (constant)     ON
22 Step           (5.0KHz VHF / 25.0KHz UHF & airband)
23–52 Bank flags  (all OFF unless using memory banks)
53 (empty)
54 Check          (0 — do NOT edit)
```

An **empty** channel row is just: `N,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,0`
(channel number, 52 empty fields, then `0`). ADMS exports **900** rows (channels 1–900).

---

## Credits / License

Documented by a ham working through it with an AI assistant, June/July 2026. Free to use and
share (CC0 / public domain). 73!

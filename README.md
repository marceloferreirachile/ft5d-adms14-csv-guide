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

## Bonus: same channel list on a Baofeng UV-5R (via Chirp)

Keeping the **same channel number + name** across radios (FT-5DR, a mobile rig, a Baofeng
UV-5R...) makes it much easier to operate several radios without re-learning where each
repeater lives. [`CHIRP`](https://chirpmyradio.com/) is the open-source programmer most
Baofeng-family radios use, and it has its own, unrelated "Import error": on macOS,
**`File → Open` / Import-from-file for a `.csv` is broken** (stays greyed out / silently
fails to load).

**Workaround that works:** don't use File → Open. Instead:

1. Open your `.csv` as **plain text** and select everything (the header row + all data rows).
2. Copy it (`Cmd+C` / `Ctrl+C`).
3. In Chirp, with the radio's image/file already open on the **Memories** tab, click the
   first cell of row 1 (the `Location`/`Frequency` cell).
4. Paste (`Cmd+V` / `Ctrl+V`). Chirp fills in every row from the clipboard in one shot.
5. `Upload to radio`.

This also turned out to be the fastest way to **restore corrupted channel names**: if a UV-5R
loses its alpha tags (frequencies/tones intact, names blank — happened to us after some editing
in the radio's own menu), re-pasting the full table fixes it in one step instead of retyping
every name by hand.

Chirp's generic CSV header (for a Baofeng-family radio) is a bit different from the FT5D/ADMS-14
one above — see [`CHIRP_UV5R_example.csv`](CHIRP_UV5R_example.csv) for a minimal template
covering simplex, +/- repeaters with tone, a UHF repeater with a wider offset, and a simplex
satellite-style channel (no offset). Key columns:

```
Location, Name, Frequency, Duplex (+/-/blank), Offset, Tone (Tone/blank),
rToneFreq, cToneFreq, DtcsCode, DtcsPolarity, RxDtcsCode, CrossMode (Tone->Tone),
Mode (FM), TStep, Skip, Power (e.g. 4.0W), Comment, URCALL, RPT1CALL, RPT2CALL, DVCODE
```

Notes:
- `Name` is plain alphanumeric, same restriction as the FT5D (no spaces/underscores recommended).
- A cheap Baofeng UV-5R's RX/TX range is typically **136–174 MHz and 400–480 MHz only** — it
  cannot tune airband (108–137 MHz AM); those memories simply get skipped/rejected.
- Power is a literal value like `4.0W` / `1.0W` (not `High`/`Low` like on the FT5D side).

---

## Credits / License

Documented by a ham working through it with an AI assistant, June/July 2026. Free to use and
share (CC0 / public domain). 73!

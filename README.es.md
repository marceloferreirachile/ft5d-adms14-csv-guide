# Yaesu FT-5DR — Guía de importación CSV en ADMS-14 y sus trampas

🌐 **[English](README.md) · [Português](README.pt.md) · Español**

Programar el **Yaesu FT-5DR/DE** importando un CSV en **ADMS-14** suele fallar con un
**"Import error"** genérico — sin línea, sin campo, sin nada. Este repositorio documenta las
trampas no obvias (aprendidas a la fuerza en una depuración larga) para que no pierdas horas.

Incluye:
- Esta guía (las trampas + el formato exacto de 54 campos).
- [`FT5D_example.csv`](FT5D_example.csv) — plantilla lista con **un canal de cada tipo** (símplex 2m/70cm, repetidoras +/- con tono, **banda aérea AM**, digital C4FM, marina).
- [`generate_ft5d_csv.py`](generate_ft5d_csv.py) — generador en Python para adaptar.

---

## El flujo (por tarjeta SD, sin cable)

1. **Radio:** mantén `[F menu]` → **SD CARD** → **1 BACKUP** → **Write to SD** → espera `COMPLETED`.
2. **PC / ADMS-14:** `Communications → Get Data from SD card` → abre `FT5D/BACKUP/BACKUP.dat`
   (carga los datos actuales de la radio — **obligatorio antes de importar**).
3. `File → Import → CSV` → tu CSV.
4. Revisa en la pestaña **Memories**.
5. `File → Save` → `Communications → Send Data to SD card`.
6. **Radio:** mantén `[F menu]` → **SD CARD** → **1 BACKUP** → **Read from SD** (la radio reinicia con las memorias).

---

## Las trampas — cada una tira el import COMPLETO, sin error útil

### 1. Un tono CTCSS inválido lo arruina todo
El tono debe ser un **tono EIA estándar exacto**. Errores que parecen correctos hacen fallar todo el archivo:
- `94.0 Hz` ❌ → `94.8 Hz` ✅
- `141.8 Hz` ❌ → `141.3 Hz` ✅

Valida cada tono contra la tabla estándar (67.0, 69.3, 71.9, … 250.3, 254.1).

### 2. Nombres: solo alfanuméricos
**Sin guiones bajos, sin espacios.** Estos fallan:
- `SAN_FERN` ❌ · `SAN FERN` ❌ → `SANFERN` ✅

### 3. Banda aérea (108–137 MHz) — lo más importante
Las frecuencias de banda aérea **no** entran como memoria FM normal. Requieren el formato exacto
que usa la propia radio:

| Campo | Valor para banda aérea |
|---|---|
| Operating Mode (campo 8) | **`AM`** |
| DIG/ANALOG (campo 9) | **`AM`** |
| RX DG-ID (campo 17) | **`-`** (guion) |
| TX DG-ID (campo 18) | **`-`** (guion) |
| Step (campo 22) | `25.0KHz` |

Usar `FM`, o DG-ID `RX 00` / `TX 00` en una frecuencia aérea → **falla la importación**.

> **Truco de oro:** para cualquier tipo de canal difícil, graba **uno** de ejemplo **a mano en la
> radio**, haz backup a la SD, usa `Get Data from SD` en ADMS y `File → Export → CSV` — así ves cómo
> lo formateó la radio. Replícalo. Así fue exactamente como desciframos la banda aérea.

### 4. Marina (156–162 MHz)
**FM** normal — importa sin problema.

### 5. Frecuencias y offset
- MHz decimal, ceros a la derecha opcionales: `146.52`, `147.345`.
- **TX = RX ± offset** — calcula el TX (ej.: RX `147.345`, +0.6 → TX `147.945`).
- Dirección del offset: `+RPT`, `-RPT` u `OFF`.

### 6. Nunca pases el CSV por Excel
Excel convierte `+RPT` / `-RPT` en un error de fórmula `#NAME?` y corrompe el archivo. Edítalo como
**texto plano** o genéralo por código.

---

## El formato de 54 campos por línea

```
1  Número de canal
2  Skip           (OFF)
3  Frecuencia RX  (MHz, ej. 146.52)
4  Frecuencia TX  (MHz, RX±offset)
5  Offset         (0 / 0.6 / 5.0)
6  Dirección off. (OFF / +RPT / -RPT)
7  (constante)    ON
8  Operating Mode (FM / AM)
9  DIG/ANALOG     (FM / AMS / DN / AM)
10 (constante)    ON
11 Nombre         (solo alfanumérico)
12 Tone mode      (OFF / TONE)
13 CTCSS          ("88.5 Hz")
14 DCS            (023)
15 DCS polarity   (RX Normal TX Normal)
16 User CTCSS     (1600 Hz)
17 RX DG-ID       (RX 00  |  "-" en banda aérea)
18 TX DG-ID       (TX 00  |  "-" en banda aérea)
19 Potencia TX    (High (5W))
20 (constante)    OFF
21 (constante)    ON
22 Step           (5.0KHz VHF / 25.0KHz UHF y banda aérea)
23–52 Bancos      (todo OFF si no usas memory banks)
53 (vacío)
54 Check          (0 — NO editar)
```

Línea de canal **vacío**: `N,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,0`
(número de canal, 52 campos vacíos, luego `0`). ADMS exporta **900** líneas (canales 1–900).

---

## Créditos / Licencia

Documentado por un radioaficionado con ayuda de una IA, junio/julio 2026. Libre para usar y
compartir (CC0 / dominio público). ¡73!

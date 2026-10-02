# Yaesu FT-5DR — Guia de importação CSV no ADMS-14 e suas pegadinhas

🌐 **[English](README.md) · Português · [Español](README.es.md)**

Programar o **Yaesu FT-5DR/DE** importando um CSV no **ADMS-14** costuma falhar com um
**"Import error"** genérico — sem linha, sem campo, sem nada. Este repositório documenta as
armadilhas não óbvias (descobertas na marra, numa depuração longa) pra você não perder horas.

Inclui:
- Este guia (as pegadinhas + o formato exato de 54 campos).
- [`FT5D_example.csv`](FT5D_example.csv) — modelo pronto com **um canal de cada tipo** (simplex 2m/70cm, repetidoras +/- com tom, **airband AM**, digital C4FM, marina).
- [`generate_ft5d_csv.py`](generate_ft5d_csv.py) — gerador em Python pra você adaptar.

---

## O fluxo (pelo cartão SD, sem cabo)

1. **Rádio:** segure `[F menu]` → **SD CARD** → **1 BACKUP** → **Write to SD** → espere `COMPLETED`.
2. **PC / ADMS-14:** `Communications → Get Data from SD card` → abra `FT5D/BACKUP/BACKUP.dat`
   (carrega os dados atuais do rádio — **obrigatório antes de importar**).
3. `File → Import → CSV` → seu CSV.
4. Confira na aba **Memories**.
5. `File → Save` → `Communications → Send Data to SD card`.
6. **Rádio:** segure `[F menu]` → **SD CARD** → **1 BACKUP** → **Read from SD** (o rádio reinicia com as memórias).

---

## As pegadinhas — cada uma derruba o import INTEIRO, sem erro útil

### 1. Tom CTCSS inválido derruba tudo
O valor do tom precisa ser um **tom EIA padrão exato**. Erros que parecem certos falham o arquivo todo:
- `94.0 Hz` ❌ → `94.8 Hz` ✅
- `141.8 Hz` ❌ → `141.3 Hz` ✅

Valide cada tom contra a tabela padrão (67.0, 69.3, 71.9, … 250.3, 254.1).

### 2. Nomes: só letras/números
**Sem underscore, sem espaço.** Estes falham:
- `SAN_FERN` ❌ · `SAN FERN` ❌ → `SANFERN` ✅

### 3. Airband (108–137 MHz) — a grande sacada
Frequências da faixa aérea **não** entram como memória FM normal. Elas precisam do formato
exato que o próprio rádio usa:

| Campo | Valor pro airband |
|---|---|
| Operating Mode (campo 8) | **`AM`** |
| DIG/ANALOG (campo 9) | **`AM`** |
| RX DG-ID (campo 17) | **`-`** (traço) |
| TX DG-ID (campo 18) | **`-`** (traço) |
| Step (campo 22) | `25.0KHz` |

Usar `FM`, ou DG-ID `RX 00` / `TX 00` numa frequência de airband → **falha o import**.

> **Dica de ouro:** pra qualquer tipo de canal difícil, grave **um** exemplo **na mão no rádio**,
> faça backup no SD, use `Get Data from SD` no ADMS e `File → Export → CSV` — aí você vê como o
> rádio formatou. Replique isso. Foi exatamente assim que deciframos o airband.

### 4. Marina (156–162 MHz)
**FM** normal — importa sem problema.

### 5. Frequências e offset
- MHz decimal, zeros à direita opcionais: `146.52`, `147.345`.
- **TX = RX ± offset** — calcule o TX (ex.: RX `147.345`, +0.6 → TX `147.945`).
- Direção do offset: `+RPT`, `-RPT` ou `OFF`.

### 6. Nunca passe o CSV pelo Excel
O Excel transforma `+RPT` / `-RPT` em erro de fórmula `#NAME?` e corrompe o arquivo. Edite como
**texto puro** ou gere por código.

---

## O formato de 54 campos por linha

```
1  Número do canal
2  Skip           (OFF)
3  Frequência RX  (MHz, ex. 146.52)
4  Frequência TX  (MHz, RX±offset)
5  Offset         (0 / 0.6 / 5.0)
6  Direção offset (OFF / +RPT / -RPT)
7  (constante)    ON
8  Operating Mode (FM / AM)
9  DIG/ANALOG     (FM / AMS / DN / AM)
10 (constante)    ON
11 Nome           (só letras/números)
12 Tone mode      (OFF / TONE)
13 CTCSS          ("88.5 Hz")
14 DCS            (023)
15 DCS polarity   (RX Normal TX Normal)
16 User CTCSS     (1600 Hz)
17 RX DG-ID       (RX 00  |  "-" no airband)
18 TX DG-ID       (TX 00  |  "-" no airband)
19 Potência TX    (High (5W))
20 (constante)    OFF
21 (constante)    ON
22 Step           (5.0KHz VHF / 25.0KHz UHF e airband)
23–52 Bancos      (tudo OFF, se não usar memory banks)
53 (vazio)
54 Check          (0 — NÃO editar)
```

Linha de canal **vazio**: `N,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,0`
(número do canal, 52 campos vazios, depois `0`). O ADMS exporta **900** linhas (canais 1–900).

---

## Bônus: a mesma lista de canais num Baofeng UV-5R (via Chirp)

Manter o **mesmo número de memória + nome** em vários rádios (FT-5DR, um rádio móvel, um
Baofeng UV-5R...) facilita muito operar vários equipamentos sem ter que decorar onde cada
repetidora está em cada um. O [`CHIRP`](https://chirpmyradio.com/) é o programador open-source
mais usado pela família Baofeng, e ele tem o próprio "erro de importação" — diferente do da
ADMS-14: no macOS, **`File → Open` / importar um `.csv`** fica cinza ou simplesmente não
carrega.

**O jeito que funciona:** não usar File → Open. Em vez disso:

1. Abra seu `.csv` como **texto puro** e selecione tudo (linha de cabeçalho + todas as linhas de dados).
2. Copie (`Cmd+C` / `Ctrl+C`).
3. No Chirp, com o arquivo/imagem do rádio já aberto na aba **Memórias**, clique na primeira
   célula da linha 1 (coluna `Location`/`Frequência`).
4. Cole (`Cmd+V` / `Ctrl+V`). O Chirp preenche todas as linhas de uma vez a partir da área de
   transferência.
5. `Upload to radio`.

Esse também acabou sendo o jeito mais rápido de **restaurar nomes de canal corrompidos**: se
um UV-5R perde as tags alfanuméricas (frequência/tom intactos, nome em branco — aconteceu
depois de alguma edição pelo próprio menu do rádio), colar a tabela completa de novo resolve
tudo de uma vez, em vez de redigitar cada nome manualmente.

O cabeçalho CSV genérico do Chirp (pra um rádio da família Baofeng) é um pouco diferente do
da FT5D/ADMS-14 acima — veja [`CHIRP_UV5R_example.csv`](CHIRP_UV5R_example.csv) pra um
template mínimo cobrindo simplex, repetidoras +/- com tom, uma repetidora UHF com offset maior,
e um canal estilo satélite (sem offset). Colunas principais:

```
Location, Name, Frequency, Duplex (+/-/vazio), Offset, Tone (Tone/vazio),
rToneFreq, cToneFreq, DtcsCode, DtcsPolarity, RxDtcsCode, CrossMode (Tone->Tone),
Mode (FM), TStep, Skip, Power (ex: 4.0W), Comment, URCALL, RPT1CALL, RPT2CALL, DVCODE
```

Observações:
- `Name` é alfanumérico puro, mesma restrição da FT5D (evite espaços/underscore).
- Um Baofeng UV-5R comum sintoniza normalmente só **136–174 MHz e 400–480 MHz** — não sintoniza
  aeronáutica (108–137 MHz AM); essas memórias simplesmente são ignoradas/rejeitadas.
- Potência é um valor literal tipo `4.0W` / `1.0W` (não `High`/`Low` como no lado FT5D).

---

## Créditos / Licença

Documentado por um radioamador com ajuda de uma IA, junho/julho 2026. Livre pra usar e
compartilhar (CC0 / domínio público). 73!

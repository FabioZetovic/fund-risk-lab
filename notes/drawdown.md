# Max drawdown: od nule do intervjua

Bilješke za učenje uz `max_drawdown` i `drawdown_by_fund` u `src/fund_risk_lab/metrics.py`.

---

## 1. Ideja u jednoj rečenici

**Max drawdown je najveći pad od nekog dotadašnjeg vrha do kasnijeg dna, u postotku.**

To je odgovor na pitanje ulagača: *"Koliko sam najviše mogao izgubiti da sam kupio u najgorem trenutku?"*

---

## 2. Analogija: planinarenje

Hodaš po planini i bilježiš visinu.

- **Volatilnost** mjeri koliko je staza nazubljena, odnosno koliko često ide gore-dolje.
- **Drawdown** pita: *koliko si najdublje sišao ispod najvišeg vrha na kojem si dotad bio?*

```
visina
 130 |                         ●  ← novi vrh (oporavak)
 120 |      ●  ← vrh
 110 |                  ●
 100 | ●
  90 |           ●  ← dno
     +----------------------------
       1    2    3    4    5
```

```
max drawdown = dno / vrh − 1 = 90 / 120 − 1 = −25 %
```

Bitno: vrh mora biti **prije** dna. Pad s 130 na 90 ne vrijedi ako je 130 došlo nakon 90.

---

## 3. Izračun korak po korak, na brojevima

Cijene: `100, 120, 90, 110, 130`

### Korak 1: dosadašnji vrh (running peak)

Za svaki dan: koja je najviša cijena **do tog dana**?

| Dan | Cijena | Dosadašnji vrh |
|---|---|---|
| 1 | 100 | 100 |
| 2 | 120 | 120 |
| 3 | 90 | 120 |
| 4 | 110 | 120 |
| 5 | 130 | 130 |

U Excelu bi to bio stupac `=MAX($B$2:B2)` povučen prema dolje. U pandasu: `values.cummax()` ("kumulativni maksimum").

### Korak 2: koliko smo ispod tog vrha (drawdown svaki dan)

Formula je ista kao za prinos, samo što ne uspoređujemo s prošlim tjednom, nego s **dosadašnjim vrhom**:

```
drawdown = cijena / dosadašnji_vrh − 1
```

| Dan | Cijena | Vrh | Izračun | Drawdown |
|---|---|---|---|---|
| 1 | 100 | 100 | 100/100 − 1 | 0 % |
| 2 | 120 | 120 | 120/120 − 1 | 0 % |
| 3 | 90 | 120 | 90/120 − 1 | **−25 %** |
| 4 | 110 | 120 | 110/120 − 1 | −8,3 % |
| 5 | 130 | 130 | 130/130 − 1 | 0 % |

Drawdown je uvijek ≤ 0. Nula znači "upravo smo na vrhu".

### Korak 3: najgori dan

```
max drawdown = min(drawdown) = −25 %     → drawdown.min()
datum dna    = dan 3                     → drawdown.idxmin()
```

`min()` daje **koliko**, `idxmin()` daje **kada** (vraća indeks, a indeks su nam datumi).

### Korak 4: datum vrha

Vrh je najviša cijena **do dna** (uključivo):

```
cijene do dana 3: 100, 120, 90  → najviša je 120, dan 2
```
U kodu: `values.loc[:trough_date].idxmax()`

### Korak 5: datum oporavka

Prvi dan **nakon dna** kad je cijena opet ≥ vrh (120):

```
nakon dana 3: 110 (ne), 130 (da) → oporavak je dan 5
```

Ako se to nikad ne dogodi, oporavak je `NaT` ("Not a Time"). Fond je i danas ispod starog vrha. I to je informacija.

---

## 4. Zašto drawdown, kad već imamo volatilnost?

Zato što **dva fonda s istom volatilnošću mogu imati vrlo različit drawdown**.

Oba fonda ispod imaju **iste** tjedne prinose: tri puta +5 % i tri puta −5 %. Samo im je redoslijed drugačiji.

| | Fond A (izmjenično) | Fond B (prvo gore, pa dolje) |
|---|---|---|
| Prinosi | +5, −5, +5, −5, +5, −5 | +5, +5, +5, −5, −5, −5 |
| Cijene | 100 → 105 → 99,75 → 104,74 → 99,50 → 104,48 → 99,25 | 100 → 105 → 110,25 → 115,76 → 109,97 → 104,48 → 99,25 |
| Volatilnost | **39,5 %** | **39,5 %** |
| Max drawdown | **−5,5 %** | **−14,3 %** |

Volatilnost gleda samo **koliko** su prinosi raspršeni, a ne **kojim redom** dolaze. Drawdown ovisi o **putu**: niz loših tjedana zaredom stvara duboku rupu.

Ulagača zapravo boli fond B: vidio je 115,76 i spustio se na 99,25. Zato gledamo obje mjere.

---

## 5. Zašto dnevne cijene, a ne tjedne

Za volatilnost smo koristili tjedne cijene, a za drawdown **sve stvarne dnevne cijene**. To nije nedosljednost:

| | Volatilnost | Drawdown |
|---|---|---|
| Što gleda | **razmake** između cijena (prinose) | **razine** cijena (vrh i dno) |
| Ustajala cijena | lažni prinos 0 %, kvari rezultat | samo ponavlja istu razinu, ništa ne kvari |
| Rizik tjednih cijena | nema ga | može **promašiti pravo dno** |

Primjer: dno je bilo u srijedu na 90, a do petka se cijena vratila na 95. Tjedna cijena tog tjedna je 95, pa bi drawdown bio pliči nego stvarni.

Pravilo "ništa ne popunjavamo" vrijedi i ovdje: koristimo samo stvarne cijene, a ručni izuzeci iz `data/exclusions.csv` izbacuju se prije izračuna.

---

## 6. Kod u projektu

```python
def max_drawdown(values: pd.Series) -> dict:
    result = {"max_drawdown": nan, "peak_date": NaT, "trough_date": NaT, "recovery_date": NaT}
    if values.empty:
        return result                                     # nema podataka → NaN

    running_peak = values.cummax()                        # korak 1
    drawdown = values / running_peak - 1                  # korak 2
    worst = float(drawdown.min())                         # korak 3
    result["max_drawdown"] = worst

    if worst == 0:                                        # nikad nije pao
        return result

    trough_date = drawdown.idxmin()                       # korak 3
    peak_date = values.loc[:trough_date].idxmax()         # korak 4
    after_trough = values.loc[trough_date:]
    recovered = after_trough[after_trough >= values.loc[peak_date]]   # korak 5
    ...
```

### Zašto funkcija vraća `dict`, a ne pandas `Series`

Prva verzija je vraćala `Series` s jednim brojem i tri datuma. Pandas je htio **jedan zajednički tip** za cijeli Series, zaključio "ovo su datumi" i srušio se kad je trebao upisati broj.

Pouka: **Series je za mnogo vrijednosti istog tipa** (kao stupac u Excelu). Za "zapis s različitim poljima" koristi `dict`, kao TS objekt `{ maxDrawdown: number, peakDate: Date, ... }`.

### `drawdown_by_fund`

```python
rows = []
for fund_id, group in prices.sort_values(["fund_id", "date"]).groupby("fund_id"):
    row = max_drawdown(group.set_index("date")["value"])
    rows.append({"fund_id": fund_id, **row})
return pd.DataFrame(rows)
```

Za svaki fond izračuna drawdown i doda `fund_id`. `{**row}` je Pythonov spread, isti kao `{ fund_id, ...row }` u JS-u. Lista dictova postaje tablica, isti uzorak kao u `build_funds`.

---

## 7. Testovi (poznati odgovori)

| Test | Ulaz | Očekivano |
|---|---|---|
| pad i oporavak | 100, 120, 90, 110, 130 | −25 %, vrh dan 2, dno dan 3, oporavak dan 5 |
| više padova | 100, 95, 110, 77, 80 | −30 % (110 → 77), a ne prvi pad od −5 % |
| bez oporavka | 100, 80, 90 | −20 %, oporavak `NaT` |
| samo rast | 100, 101, 102, 103 | 0, bez dna |
| prazno | (ništa) | `NaN` |
| više fondova | a: 100, 50, 60; b: 10, 11 | a = −50 %, b = 0, ne miješaju se |

---

## 8. Što su pokazali naši podaci

Medijan max drawdowna po tipu (svih 116 fondova, snapshot 2026-11-25, nakon izuzetaka):

| Tip | Medijan max drawdowna |
|---|---|
| money | −0,0 % |
| other | −2,0 % |
| bond | −5,6 % |
| mixed | −14,4 % |
| equity | −20,1 % |

Najdublji padovi:

| Fond | Pad | Vrh | Dno | Oporavak |
|---|---|---|---|---|
| Eurizon Equity China A | −54,2 % | 02/2021 | 02/2024 | još nije |
| Erste GREEN EQUITY | −39,2 % | 11/2021 | 04/2025 | 04/2026 |
| Eurizon Small Mid Cap Europe | −34,0 % | 01/2022 | 09/2022 | 07/2025 |

Nagovještaj za fazu 3: **14 od 35 obvezničkih fondova** ima najgore dno u 2022.

---

## 9. Ograničenja

1. **Ovisi o razdoblju.** Naši podaci počinju u prosincu 2020. Fond koji je najgore pao 2008. to ovdje ne pokazuje. Fond s kraćom poviješću ima manje prilika za veliki pad, pa usporedbe treba raditi na **istom razdoblju**.
2. **Jedan broj, jedan događaj.** Max drawdown opisuje samo najgoru epizodu, a ne koliko je padova bilo ni koliko su često bili.
3. **Nije prognoza.** Prošli najgori pad nije granica budućeg.
4. **Isplate dividendi.** Ako fond isplaćuje dobit, cijena padne na dan isplate, iako ulagač nije izgubio novac. Kod takvih fondova drawdown može biti lažno dublji. Provjeriti `distribution_note`.

---

## 10. Pitanja s intervjua i kratki odgovori

**"Što je max drawdown?"**
Najveći postotni pad od nekog dotadašnjeg vrha do kasnijeg dna. Računa se kao minimum od `cijena / kumulativni_maksimum − 1`.

**"Zašto vam treba uz volatilnost?"**
Volatilnost ne ovisi o redoslijedu prinosa, a drawdown ovisi. Isti prinosi drugim redom daju istu volatilnost i vrlo različit drawdown. Drawdown je bliži onome što ulagač doživi.

**"Zašto dnevne cijene za drawdown, a tjedne za volatilnost?"**
Volatilnost se računa iz razmaka između cijena, pa je osjetljiva na ustajale cijene i neujednačen ritam. Drawdown gleda razine, a tjedno uzorkovanje bi moglo promašiti pravo dno.

**"Što znači recovery date NaT?"**
Fond se do kraja podataka nije vratio na razinu prijašnjeg vrha.

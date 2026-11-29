# Historijski VaR: od nule do intervjua

Bilješke za učenje uz `monthly_returns` u `src/fund_risk_lab/returns.py` te `historical_var` i `var_by_fund` u `src/fund_risk_lab/metrics.py`.

---

## 1. Ideja u jednoj rečenici

**Historijski VaR 95 % je mjesečni prinos od kojeg je fond bio bolji u 95 % prošlih mjeseci.**

VaR = *Value at Risk*, "vrijednost pod rizikom".

Ako je VaR **−4 %**, to znači: *"u 19 od 20 mjeseci fond nije izgubio više od 4 %"*.

⚠ To **ne** znači "najviše možeš izgubiti 4 %". O onom 1 najgorem mjesecu od 20 VaR ne kaže **ništa**. Vidi poglavlje 6.

---

## 2. Analogija: kašnjenje vlaka

Vodiš evidenciju koliko ti vlak kasni, 100 dana zaredom. Onda:

1. poredaš sve dane od najgoreg do najboljeg,
2. odbrojiš 5 najgorih dana (5 % od 100),
3. pogledaš granicu: 5. najgori dan je kasnio 25 minuta.

Sad šefu možeš reći: *"U 95 % dana kasnim manje od 25 minuta."*

To je historijski VaR. **Nema formule ni pretpostavke** o tome kako su kašnjenja raspoređena. Samo poredaš prošlost i pročitaš granicu.

---

## 3. Usporedba s volatilnošću i drawdownom

| Mjera | Pitanje na koje odgovara | Jedinica |
|---|---|---|
| Volatilnost | Koliko prinosi tipično skaču oko prosjeka? | % godišnje |
| Max drawdown | Koliki je bio najgori pad od vrha do dna? | % (jedan događaj) |
| **VaR 95 %** | **Koliko je loš "normalno loš" mjesec?** | % mjesečno |

- Volatilnost gleda **cijelu** raspodjelu, i dobre i loše dane jednako.
- VaR gleda samo **lijevi rep**, loše mjesece, i daje granicu.
- Drawdown gleda **put**, odnosno niz loših razdoblja zaredom.

---

## 4. Izračun korak po korak, na brojevima

24 mjesečna prinosa (izmišljena, ali realistična za mješoviti fond):

```
+1,2  −0,8  +2,1  +0,4  −3,5  +1,0  +0,7  −1,9  +2,6  +0,3  −0,2  +1,5
−6,1  +0,9  +1,8  −1,1  +0,6  +2,2  −0,5  +1,1  +0,2  −2,4  +1,3  +0,8   (%)
```

### Korak 1: poredaj od najgoreg

```
pozicija:   0      1      2      3      4      5    ...
prinos:   −6,1   −3,5   −2,4   −1,9   −1,1   −0,8   ...
```

Pozicije počinju od 0, kao indeksi u JS-u i Pythonu.

### Korak 2: izračunaj poziciju 5 %-tne granice

```
pozicija = (n − 1) × 0,05 = (24 − 1) × 0,05 = 1,15
```

Pozicija 1,15 je "malo iza drugog najgoreg mjeseca". Takvog mjeseca nema. Postoje samo pozicije 1 i 2.

### Korak 3: odluči što s "1,15"

Ovdje postoje tri opcije, i pandas ih sve zna:

| Metoda | Što radi | Rezultat |
|---|---|---|
| `lower` | uzmi poziciju **1** (zaokruži dolje) | **−3,5 %** |
| `linear` (default) | izmisli vrijednost 15 % puta od pozicije 1 prema 2 | −3,335 % |
| `higher` | uzmi poziciju **2** (zaokruži gore) | −2,4 % |

**Mi koristimo `lower`.** Razlozi su u poglavlju 5.

### Korak 4: rezultat

```
VaR 95 % = −3,5 %
```

*"U 95 % mjeseci ovaj fond je bio bolji od −3,5 %."*

### Isto u kodu

```python
returns.quantile(0.05, interpolation="lower")   # = -0.035
```

`quantile(0.05)` znači "vrijednost ispod koje je 5 % podataka", a to su koraci 1 do 3 u jednoj liniji.

---

## 5. Tri odluke i zašto

### Odluka 1: mjesečni, a ne tjedni prinosi

- Mjesec je horizont koji ulagač osjeti: *"koliko sam izgubio ovaj mjesec?"*
- Mjesečne prinose računa **ista logika** kao tjedne (vidi `volatilnost.md`, poglavlje 4):
  - zadnja stvarna cijena u mjesecu,
  - mjesec bez ijedne cijene se izbacuje, ništa se ne popunjava,
  - prinos preko mjeseca bez cijene se izbacuje, jer nije jednomjesečni.

### Odluka 2: `interpolation="lower"`

1. **Broj se stvarno dogodio.** −3,5 % je bio pravi mjesec. Možeš ga pokazati: *"to je bio taj i taj mjesec"*. Kod `linear` metode −3,335 % se nikad nije dogodilo.
2. **Opreznije je.** Od dva susjedna mjeseca uzimamo **lošiji**, pa rizik radije malo precijenimo nego podcijenimo. U upravljanju rizikom to je ispravan smjer pogreške.
3. **Dosljedno je s pravilom projekta**: ne izmišljamo vrijednosti između stvarnih opažanja.

### Odluka 3: najmanje 20 prinosa, inače `NaN`

| Broj mjeseci | Koliko mjeseci je u "5 % repu" | Što je VaR zapravo |
|---|---|---|
| 10 | 0,5 | najgori mjesec (i to je preslabo) |
| 20 | 1 | najgori mjesec |
| 36 (3 godine) | 1,8 | 2. najgori mjesec |
| 71 (najduži fondovi) | 3,5 | 4. najgori mjesec |

Ispod 20 mjeseci broj **izgleda** precizno, ali počiva na skoro ničemu. `NaN` znači "ne znam", a to je pošteniji odgovor. Granica 20 je parametar (`min_returns`), pa se može mijenjati.

Na stvarnim podacima **18 od 116 fondova** ima manje od 20 mjesečnih prinosa i dobiva `NaN`.

---

## 6. Što VaR ne vidi: rep iza granice

Dva fonda s **istim** mjesečnim prinosima, osim jednog, onog najgoreg:

| | Fond A | Fond B |
|---|---|---|
| Najgori mjesec | −6,1 % | **−25,0 %** |
| Svi ostali mjeseci | isti | isti |
| VaR 95 % | **−3,5 %** | **−3,5 %** |

VaR je **identičan**, iako je fond B jednom izgubio četvrtinu vrijednosti u mjesec dana. VaR gleda **gdje je granica**, a ne **koliko je duboko iza nje**.

Zato:
- nikad ne reci *"VaR je najveći mogući gubitak"*,
- za "koliko je loše kad je loše" postoji druga mjera, **Expected Shortfall** (CVaR): prosjek svih mjeseci iza VaR granice. Nije u ovom projektu, ali vrijedi znati da postoji. Regulativa za banke (Basel, FRTB) prešla je s VaR-a na ES upravo zbog ovog problema.

### VaR, ES, najgori mjesec i drawdown: četiri različita broja

Česta zabuna: *"VaR je najgori mjesec"* ili *"VaR je prosjek loših mjeseci"*. Nije ni jedno ni drugo. Na stvarnom fondu, **Eurizon Equity China A** (71 mjesečni prinos):

```
−11,9 %   ┐
−10,5 %   │  4 mjeseca na granici i ispod nje
 −9,8 %   │  → njihov prosjek = Expected Shortfall = −10,3 %
 −9,2 %   ┘  ← VaR 95 % = ova granica
 −8,5 %
  ...       ← svi ostali mjeseci bolji od −9,2 %
```

| Mjera | China A | Što je | Pitanje na koje odgovara |
|---|---|---|---|
| **VaR 95 %** | −9,2 % | **prag** | Gdje počinju loši mjeseci? |
| **Expected Shortfall** | −10,3 % | **prosjek ispod praga** | Kad je loše, koliko je loše u prosjeku? |
| **Najgori mjesec** | −11,9 % | **minimum** | Koji je bio najgori pojedinačni mjesec? |
| **Max drawdown** | −54,2 % | **ukupni pad od vrha do dna** | Koliko je fond pao kroz niz loših razdoblja (02/2021 → 02/2024)? |

**Pravilo pamćenja: VaR = prag, ES = prosjek ispod praga.**

**Analogija: upis na fakultet.** 200 kandidata, upisuje se 190 (95 %).
- **VaR** je bodovni prag: kandidat na 190. mjestu imao je 62 boda.
- **ES** je prosječan broj bodova onih koji nisu upali.
- **Najgori mjesec** je kandidat s najmanje bodova.

**Kako se VaR koristi:**
1. **Za klasifikaciju:** mjesec gori od VaR-a spada među 5 % najgorih. VaR je jedan broj po fondu, a pojedini mjesec se uspoređuje s njim.
2. **Kao pogled unaprijed:** *"Ako se budućnost ponaša kao prošlost, u 95 % mjeseci fond neće izgubiti više od 9,2 %."* To je češća upotreba u praksi, uz veliko "ako".

**Zašto je drawdown toliko veći od svega ostaloga:** nijedan mjesec nije bio gori od −11,9 %, ali kroz tri godine loših mjeseci je bilo više nego dobrih i oni su se **nadovezivali**. VaR, ES i najgori mjesec gledaju **pojedinačne** mjesece, a drawdown gleda **niz**.

> Za intervju: "VaR 95 % je granica gubitka koju fond u 95 % razdoblja nije premašio. Mjeseci gori od nje su onih 5 % najgorih, a koliko su gori, VaR ne kaže. Za to je Expected Shortfall."

---

## 7. Historijski u odnosu na parametarski VaR

| | Historijski (naš) | Parametarski |
|---|---|---|
| Kako | poredaj prošle prinose, pročitaj 5 %-tnu granicu | pretpostavi normalnu raspodjelu: VaR ≈ prosjek − 1,645 × std |
| Pretpostavke | nikakve o obliku raspodjele | prinosi su normalno raspodijeljeni |
| Debeli repovi | **vidi ih**, ako su se dogodili u podacima | **podcjenjuje ih** |
| Slabost | treba puno podataka, a vidi samo prošlost | pretpostavka normalnosti u financijama često ne vrijedi |

SRI klasa iz KID-a koristi treći pristup: **Cornish-Fisher** korekciju, koja normalnu raspodjelu "popravlja" za asimetriju i debele repove (Delegirana uredba (EU) 2017/653). To je opcionalni stretch cilj projekta.

---

## 8. Kod u projektu

### `returns.py`: mjesečni prinosi

Tjedni i mjesečni prinosi dijele istu funkciju. Razlikuje se samo period:

```python
WEEKLY = "W-SUN"    # tjedan Pon–Ned
MONTHLY = "M"       # kalendarski mjesec

def monthly_returns(prices):
    return period_returns(prices, MONTHLY, "month_end", "monthly_return")
```

Ključna linija u `period_returns`:

```python
consecutive = df["period"] == prev_period + 1
```

`period` je pandas **Period**, odnosno "siječanj 2024." ili "tjedan 1.–7.1.2024.", a ne datum. `Period + 1` je **sljedeći** period, pa je ovo `True` samo kad su dva mjeseca jedan do drugog. Ista linija radi i za tjedne i za mjesece.

### `metrics.py`: VaR

```python
def historical_var(returns, level=0.95, min_returns=20):
    if len(returns) < min_returns:
        return float("nan")
    return float(returns.quantile(1 - level, interpolation="lower"))
```

- `level=0.95`: zato `1 - level = 0.05`, odnosno 5 %-tni kvantil.
- Za VaR 99 % zoveš `historical_var(r, level=0.99)`.

```python
def var_by_fund(monthly, level=0.95, min_returns=20):
    grouped = monthly.groupby("fund_id")["monthly_return"]
    ... "n_returns": grouped.size(), "var": grouped.apply(historical_var, level=level, min_returns=min_returns)
```

Isti uzorak kao `volatility_by_fund`: izračun po fondu, s `n_returns` uz svaki broj.

---

## 9. Testovi (poznati odgovori)

| Test | Ulaz | Očekivano | Zašto |
|---|---|---|---|
| 20 prinosa | −10 %, −9 %, …, +9 % | −10 % | pozicija 0,95, zaokruženo dolje na 0, najgori mjesec |
| 100 prinosa | −50 %, …, +49 % | −46 % | pozicija 4,95, zaokruženo dolje na 4, 5. najgori |
| promiješano | isti prinosi, drugi redoslijed | isti VaR | VaR ne ovisi o redoslijedu (drawdown ovisi!) |
| stvarna vrijednost | 25 prinosa | VaR je jedan od njih | `lower` ne izmišlja |
| 99 % u odnosu na 95 % | 100 prinosa | VaR 99 ≤ VaR 95 | dublje u rep = gore |
| premalo podataka | 19 prinosa | `NaN` | ispod `min_returns` |
| više fondova | a, b, short | svaki svoj VaR, short = `NaN` | fondovi se ne miješaju |
| mjesečni prinosi | cijene unutar mjeseca | zadnja u mjesecu | isto pravilo kao tjedno |
| rupa u mjesecu | veljača bez cijene | prinos preko rupe izbačen | nije jednomjesečni |

---

## 10. Što su pokazali naši podaci

5.876 mjesečnih prinosa (snapshot 2026-11-25, nakon izuzetaka). Medijan mjesečnog VaR-a 95 % po tipu:

| Tip | Medijan VaR 95 % |
|---|---|
| money | **+0,1 %** |
| other | −1,2 % |
| bond | −2,0 % |
| mixed | −3,4 % |
| equity | −5,6 % |

**Pozitivan VaR** kod novčanih fondova nije greška. Znači da je fond čak i u 5 % najgorih mjeseci rastao.

Primjer: **Eurizon Equity China A**, 71 mjesečni prinos. Pozicija je (71 − 1) × 0,05 = 3,5, pa `lower` daje poziciju 3, odnosno **4. najgori mjesec**:

| Pozicija | Mjesec | Prinos |
|---|---|---|
| 0 | 07/2026 | −11,9 % |
| 1 | 10/2026 | −10,5 % |
| 2 | 03/2022 | −9,8 % |
| **3** | **04/2025** | **−9,2 %** ← VaR |
| 4 | 10/2022 | −8,5 % |

Primijeti: tri mjeseca su **gora** od VaR-a, a VaR o njima ne govori ništa (poglavlje 6).

---

## 11. Ograničenja

1. **Tanak rep.** Čak i uz 71 mjesec VaR počiva na 3 do 4 mjeseca. Jedan loš mjesec više ili manje primjetno pomakne broj.
2. **Samo prošlost.** Ako se kriza nije dogodila u našem razdoblju (12/2020 do 11/2026), VaR je ne vidi.
3. **Ne vidi iza granice.** Isti VaR, vrlo različiti najgori mjeseci (poglavlje 6).
4. **Različite duljine povijesti.** Fond s 30 mjeseci i fond sa 71 mjesecom nisu mjereni na istom razdoblju. Za poštenu usporedbu treba isto razdoblje.
5. **Isplate dividendi.** Pad cijene na dan isplate izgleda kao gubitak. Provjeriti `distribution_note`.

---

## 12. Pitanja s intervjua i kratki odgovori

**"Što je VaR 95 %?"**
Gubitak koji se u 95 % razdoblja nije premašio. Granica "normalno lošeg" ishoda, a ne najgori mogući gubitak.

**"Historijski ili parametarski?"**
Historijski: 5 %-tni kvantil stvarnih prošlih prinosa. Ne pretpostavlja normalnu raspodjelu, pa vidi debele repove ako su se dogodili, ali ovisi o tome što je u podacima.

**"Koja je najveća slabost VaR-a?"**
Ne govori koliko je loše iza granice. Dva fonda mogu imati isti VaR, a vrlo različite najgore ishode. Zato postoji Expected Shortfall.

**"Kako ste izračunali kvantil?"**
`interpolation="lower"`: uvijek stvarni opaženi prinos, i to lošiji od dva susjedna. Opreznija procjena, bez izmišljenih vrijednosti.

**"Koliko podataka treba?"**
Uz 95 % i mjesečne prinose, 20 mjeseci daje samo 1 mjesec u repu. Ispod toga vraćamo NaN. I uz 6 godina podataka rep je samo 3 do 4 mjeseca, što je ograničenje koje treba reći unaprijed.

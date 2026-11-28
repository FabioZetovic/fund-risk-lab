# Volatilnost: od nule do intervjua

Bilješke za učenje uz `src/fund_risk_lab/returns.py` i `src/fund_risk_lab/metrics.py`.

---

## 1. Ideja u jednoj rečenici

**Volatilnost mjeri koliko tipično tjedni prinosi fonda odstupaju od svog prosjeka, preračunato na godinu.**

Ne mjeri koliko fond zarađuje, nego koliko je put do te zarade "trusan".

---

## 2. Analogija: dva autobusa

Dva autobusa u prosjeku kasne 5 minuta.

| Dan | Autobus A | Autobus B |
|---|---|---|
| Pon | 4 | 0 |
| Uto | 5 | 15 |
| Sri | 6 | 1 |
| Čet | 5 | 9 |
| Pet | 5 | 0 |
| **Prosjek** | **5** | **5** |

Prosjek je isti, ali na autobus A se možeš osloniti, a na B ne. B je **rizičniji**, iako "u prosjeku" nije gori.

Standardna devijacija je broj koji tu razliku izražava: za A je mala (≈ 0,7 min), za B velika (≈ 6,7 min).

Volatilnost fonda je potpuno ista stvar. Umjesto minuta kašnjenja gledamo tjedne prinose.

---

## 3. Korak 0: prinos

Prije volatilnosti trebaju nam **prinosi**, a ne cijene.

```
prinos = cijena_sada / cijena_prije − 1
```

### Zašto `− 1`?

Dijeljenje daje **omjer**, a ne promjenu:

```
102 / 100     = 1,02   → "nova cijena je 1,02 puta stara"
102 / 100 − 1 = 0,02   → "promjena je +2 %"
```

`− 1` oduzima "100 % koje si već imao". Isto je kao `(102 − 100) / 100`.

Provjera: ako se cijena ne mijenja, `100 / 100 − 1 = 0`, što je nula prinosa. ✔

### Zašto prinosi, a ne cijene?

Fond A košta 10 €, fond B 500 €. Pomak od 1 € je za A ogroman (10 %), a za B sitan (0,2 %). Prinosi su u postocima, pa se fondovi mogu uspoređivati bez obzira na razinu cijene.

---

## 4. Zašto tjedni, a ne dnevni prinosi

Ovo je odluka specifična za naše podatke. Analogija je **vaganje**:

- neki dan se vagaš ujutro, neki navečer,
- vikendom ponekad samo prepišeš petkov broj,
- jednom dva tjedna nisi stao na vagu.

"Dnevna promjena težine" iz toga je smeće. Tjedno vaganje (zadnje stvarno mjerenje u tjednu) većinu tog šuma izbaci.

U našim podacima postoje točno ti problemi:

| Problem | Što smo izmjerili | Kako kvari dnevne prinose |
|---|---|---|
| **Ustajale cijene** | kod nekih fondova 31 do 37 % dana bez promjene | lažni prinosi 0 % umjetno **smanjuju** volatilnost |
| **Različit ritam objave** | 60 od 116 fondova ima cijene i vikendom, ostali ne | ne znaš dijeliti li s 252 ili 365 dana |
| **Rupe** | najveća rupa je 17 dana | "dnevni" prinos koji je zapravo 17-dnevni |

Kako tjedni prinosi to rješavaju:

```
jedan tjedan:   Pon  Uto  Sri  Čet  Pet  Sub  Ned
cijene:         100  101   —   102  102   —    —
                                     ↑
                    zadnja stvarna cijena u tjednu = 102
```

1. Svaki fond daje **točno jednu točku tjedno**, bez obzira objavljuje li 5 ili 7 dana.
2. Prepisani dani unutar tjedna nemaju utjecaja.
3. Tjedan bez ijedne cijene se **izbacuje**. Ništa ne izmišljamo i ne interpoliramo.

Cijena koju plaćamo: manje točaka (52 godišnje umjesto ~250). Uz 3 godine povijesti to je ~156 prinosa, što je dovoljno.

### Dodatno pravilo: prinos preko rupe se izbacuje

```
tjedan:    1     2     3     4
cijena:   100    ?    120   132
```

"Prinos" od tjedna 1 do 3 (+20 %) je **dvotjedni**. Kad bi ga ubacili među tjedne, izgledalo bi kao da je fond u jednom tjednu skočio 20 %. Dvotjedni pomaci su tipično ~1,4× (√2) veći od tjednih, pa bi to napuhalo volatilnost. Zato zadržavamo samo prinose gdje je prethodni tjedan **točno 7 dana** ranije. Na našim podacima to izbaci samo 6 od 25.776 prinosa.

---

## 5. Izračun korak po korak, na brojevima

Uzmimo 6 tjednih cijena:

```
tjedan:   1     2     3     4     5     6
cijena:  100   102   101   104   103   105
```

### Korak 1: prinosi (5 komada, jer prvi tjedan nema prethodnika)

| Tjedan | Izračun | Prinos |
|---|---|---|
| 2 | 102 / 100 − 1 | +2,000 % |
| 3 | 101 / 102 − 1 | −0,980 % |
| 4 | 104 / 101 − 1 | +2,970 % |
| 5 | 103 / 104 − 1 | −0,962 % |
| 6 | 105 / 103 − 1 | +1,942 % |

### Korak 2: prosjek prinosa

```
(2,000 − 0,980 + 2,970 − 0,962 + 1,942) / 5 = 0,994 %
```

### Korak 3: odstupanja od prosjeka, na kvadrat

| Prinos | Odstupanje (prinos − 0,994 %) | Odstupanje² |
|---|---|---|
| +2,000 % | +1,006 % | 0,0001012 |
| −0,980 % | −1,974 % | 0,0003898 |
| +2,970 % | +1,976 % | 0,0003906 |
| −0,962 % | −1,956 % | 0,0003824 |
| +1,942 % | +0,948 % | 0,0000898 |
| | **zbroj** | **0,0013538** |

**Zašto kvadrat?** Bez njega bi se +1 % i −1 % poništili u nulu, a fond koji skače gore-dolje izgledao bi miran. Kvadrat svako odstupanje čini pozitivnim. Usput, veća odstupanja kažnjava jače.

### Korak 4: varijanca (prosječno kvadratno odstupanje)

```
varijanca = 0,0013538 / (5 − 1) = 0,00033846
```

Dijelimo s **n − 1 = 4**, a ne s n = 5. Zašto, vidi poglavlje 6.

### Korak 5: standardna devijacija (korijen varijance)

```
tjedna volatilnost = √0,00033846 = 0,01840 = 1,84 %
```

Korijen vraća broj u **iste jedinice kao prinosi** (postotke), jer smo ih u koraku 3 kvadrirali.

### Korak 6: anualizacija

```
godišnja volatilnost = 1,84 % × √52 = 1,84 % × 7,211 = 13,27 %
```

Zašto √52, a ne 52, vidi poglavlje 7.

### Isto u kodu

```python
returns.std(ddof=1) * np.sqrt(52)   # = 0.1327
```

Cijelih šest koraka je jedna linija. Ali na intervjuu moraš znati što se u njoj događa.

---

## 6. Zašto n − 1 (Besselova korekcija)

Mi nemamo **sve** tjedne koje će fond ikad imati, nego samo **uzorak** od nekoliko godina.

Prosjek u koraku 2 izračunali smo **iz istih podataka**. On je zato "privučen" prema njima, pa su odstupanja od njega sustavno malo **manja** nego odstupanja od pravog, nepoznatog prosjeka. Dijeljenje s `n − 1` umjesto `n` to kompenzira.

Analogija: ako sam sebi zadaš ispit i sam ga ispraviš, ocjena će biti malo bolja nego da ga ispravlja netko drugi. `n − 1` je "porez" na to.

Na primjeru iz poglavlja 5:

| Dijeli s | Godišnja volatilnost |
|---|---|
| n − 1 = 4 (uzorak) | **13,27 %** |
| n = 5 (populacija) | 11,87 % |

Uz 5 prinosa razlika je velika. Uz ~156 prinosa (3 godine) je oko 0,3 %, pa je zanemariva. Ali konvencija je `n − 1`.

⚠ **Zamka:** pandas `.std()` po defaultu dijeli s `n − 1`, a numpy `np.std()` s `n`. U kodu zato eksplicitno piše `std(ddof=1)`.

---

## 7. Zašto √52 (korijen vremena)

### Novčić

Bacaš novčić: pismo je +1 korak, glava −1 korak.

| Broj bacanja | Ako svi idu u istom smjeru | Koliko **tipično** odlutaš |
|---|---|---|
| 4 | 4 | ≈ 2 (= √4) |
| 100 | 100 | ≈ 10 (= √100) |
| 52 | 52 | ≈ 7,2 (= √52) |

Ne odlutaš 4 koraka u 4 bacanja, jer se koraci **djelomično poništavaju** (gore, dolje, gore…). Udaljenost zato raste sporije od broja koraka, s **korijenom**.

### Isto s fondom

Ako je tipični tjedni pomak 2 %, tipični godišnji pomak **nije** 52 × 2 % = 104 %. To bi vrijedilo samo kad bi svih 52 tjedna išla u istom smjeru. Dobri i loši tjedni se poništavaju, pa je godišnji pomak oko:

```
2 % × √52 ≈ 14 %
```

### Formalno (za intervju)

- **Varijance** neovisnih prinosa se **zbrajaju**: 52 tjedna daju 52 × tjedna varijanca.
- Volatilnost je **korijen** varijance: √(52 × var) = √52 × vol.

> "Varijanca se skalira linearno s vremenom, volatilnost s korijenom vremena, uz pretpostavku da prinosi nisu autokorelirani."

**Autokorelacija** znači da ovaj tjedan ovisi o prošlom. Novčić ne pamti prethodno bacanje, pa za njega pravilo vrijedi savršeno. Fondovi s ustajalim cijenama (kod kojih se cijena "vuče") djelomično pamte, i tamo je √52 samo približno.

---

## 8. Kod u projektu

### `returns.py`: od cijena do tjednih prinosa

Tjedni i mjesečni prinosi dijele iste funkcije (`period_prices`, `period_returns`). `weekly_returns` ih samo poziva s periodom `"W-SUN"`.

```python
df["period"] = df["date"].dt.to_period(freq)
```
Svakom danu dodaje period u koji pada, npr. srijeda 2024-01-03 dobije tjedan 2024-01-01/2024-01-07 (tjedan ide Pon–Ned).

```python
last = df.groupby(["fund_id", "period"]).tail(1)
```
Uzima zadnju stvarnu cijenu za svaki (fond, tjedan). U Excelu: pivot "zadnji unos".

```python
prev_value = by_fund["value"].shift(1)
df[column] = df["value"] / prev_value - 1
```
`shift(1)` unutar fonda daje cijenu prethodnog tjedna **istog** fonda. Isto kao `=B3/B2-1` u Excelu, ali ne preko granice dva fonda.

```python
consecutive = df["period"] == prev_period + 1
```
`Period + 1` je sljedeći tjedan, pa se zadržavaju samo prinosi gdje su dva tjedna jedan do drugog (pravilo iz poglavlja 4).

### `metrics.py`: volatilnost

```python
def annualised_volatility(returns, periods_per_year=52):
    if len(returns) < 2:
        return float("nan")
    return float(returns.std(ddof=1) * np.sqrt(periods_per_year))
```

- Uz manje od 2 prinosa vraća `NaN`. Raspršenost se ne može izmjeriti iz jednog broja, a `n − 1` bi bio nula. `NaN` znači "ne znam", dok bi 0 lagala da je fond savršeno miran.
- `periods_per_year` je parametar, pa za mjesečne podatke zoveš s `12`.

```python
def volatility_by_fund(weekly):
    grouped = weekly.groupby("fund_id")["weekly_return"]
    ... "n_returns": grouped.size(), "volatility": grouped.apply(annualised_volatility)
```
Izračuna volatilnost za svaki fond posebno. `n_returns` stoji odmah uz broj da se vidi na koliko podataka on počiva.

---

## 9. Što su pokazali naši podaci

Medijan godišnje volatilnosti po tipu (svih 116 fondova, bez filtriranja, snapshot 2026-11-25):

| Tip | Medijan volatilnosti |
|---|---|
| money | 0,1 % |
| other | 1,9 % |
| bond | 2,7 % |
| mixed | 5,4 % |
| equity | 13,5 % |

Redoslijed odgovara očekivanju. To nije dokaz da je sve točno, ali kad bi nešto bilo jako krivo (zaboravljen √52, izmiješani fondovi), ovdje bi se vidjelo.

---

## 10. Što volatilnost NE kaže (ograničenja)

1. **Ne razlikuje gore i dolje.** Skok od +5 % "kažnjava" jednako kao pad od −5 %. Ulagača boli samo pad.
2. **Ne kaže koliko duboko možeš pasti.** Za to je drawdown (vidi `drawdown.md`).
3. **Ovisi o razdoblju.** Volatilnost 2021. do 2026. nije volatilnost 2008.
4. **Pretpostavlja neovisne tjedne.** Kod ustajalih cijena √52 je samo približan.
5. **Nije isto što i SRI.** Službena klasa rizika (Delegirana uredba (EU) 2017/653) koristi VaR-ekvivalentnu volatilnost (VEV) s Cornish-Fisher korekcijom, preko preporučenog razdoblja držanja, plus kreditni rizik. Naša volatilnost je jednostavnija mjera, i dio razlika prema SRI klasi bit će upravo zbog toga.

---

## 11. Pitanja s intervjua i kratki odgovori

**"Što je volatilnost?"**
Standardna devijacija prinosa, anualizirana. Mjeri koliko prinosi tipično odstupaju od prosjeka.

**"Zašto ste koristili tjedne prinose?"**
Fondovi objavljuju cijene neujednačeno: neki vikendom, neki ne, a neki s ustajalim cijenama i rupama. Dnevni prinosi bi zbog nula od ustajalih cijena podcijenili volatilnost i ne bi bilo jasnog faktora anualizacije. Tjedni prinosi (zadnja stvarna cijena u tjednu) svakom fondu daju istu mjernu mrežu.

**"Zašto √52?"**
Varijanca neovisnih prinosa raste linearno s vremenom, pa volatilnost raste s korijenom. Pretpostavka je da nema autokorelacije.

**"ddof=1 ili 0?"**
1, jer je to procjena iz uzorka. Prosjek je procijenjen iz istih podataka, pa `n − 1` ispravlja sustavno podcjenjivanje.

**"Što ste radili s nedostajućim cijenama?"**
Ništa nismo popunjavali ni interpolirali. Tjedni bez cijene se izbacuju, a prinosi preko rupe također, jer nisu jednotjedni.

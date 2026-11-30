# VEV i Cornish-Fisher: bankin recept za SRI

Bilješke uz `return_moments`, `cornish_fisher_var`, `vev_from_var` (u `src/fund_risk_lab/metrics.py`) i `vev_by_fund` (u `src/fund_risk_lab/analysis.py`).

Izvor: Delegirana uredba Komisije (EU) 2017/653, Prilog II, točke 11 do 13, pročišćeni tekst `02017R0653-20230101` (EUR-Lex).

---

## 1. Ideja u jednoj rečenici

**VEV je broj nalik volatilnosti koji banka po zakonu mora izračunati da bi fondu dala ocjenu 1 do 7.**

VEV = *VaR-equivalent volatility*, "volatilnost ekvivalentna VaR-u".

Mi smo do sada koristili **našu** mjeru (godišnju volatilnost iz tjednih cijena). VEV je **bankin recept**. Izračunali smo ga da provjerimo vlastita objašnjenja.

---

## 2. Analogija: vremenska prognoza za godišnji odmor

Planiraš 3 tjedna na moru i pitaš: *"Koliko loše vrijeme mogu očekivati u najgorem razumnom slučaju?"*

1. Pogledaš prošlih 5 godina vremena.
2. Izmjeriš **koliko vrijeme varira** (volatilnost).
3. Primijetiš dvije stvari:
   - loši dani su **gori** nego što su dobri dani bolji (ponekad oluja, nikad "super-sunce") → "kriva" raspodjela,
   - ima **više ekstremnih dana** nego što bi "normalno" bilo → "debeli repovi".
4. Napraviš procjenu "lošeg scenarija" i **popraviš** je za ta dva opažanja.
5. Rezultat prevedeš u jednu ocjenu, npr. "rizik kiše: 3 od 7".

Taj **popravak** u koraku 4 je **Cornish-Fisher**.

---

## 3. Recept u 4 koraka (riječima)

| Korak | Što | Analogija |
|---|---|---|
| 1 | dnevne log-promjene cijene za zadnjih 5 godina do datuma KID-a | dnevni zapisi vremena |
| 2 | izmjeri 3 stvari: volatilnost, "krivost" (skew), "ekstremnost" (kurtosis) | koliko varira, jesu li loši dani gori, ima li puno ekstrema |
| 3 | procijeni loš scenarij (97,5 %) kroz cijelo razdoblje držanja, **s Cornish-Fisher popravkom** | najgori razumni odmor |
| 4 | pretvori loš scenarij natrag u broj nalik volatilnosti (VEV), stavi ga u granice 1 do 7 | ocjena rizika kiše |

---

## 4. Tri nove riječi

### Log-povrat (log return)
Uredba (točka 11) traži `ln(cijena_danas / cijena_jučer)` umjesto `cijena_danas / cijena_jučer − 1`. Za male promjene to je skoro isti broj:

```
100 → 101:   obični povrat = +1,000 %,   log-povrat = +0,995 %
```

Razlika je bitna samo kod velikih skokova. Log-povrati se lijepo **zbrajaju** kroz vrijeme, zato ih matematičari vole.

### Skew (asimetrija, "krivost")
- **0**: padovi i rastovi su simetrični.
- **negativan** (npr. −0,8): povremeni **veliki padovi**, a rastovi su mali i česti. "Penje se stepenicama, a silazi liftom."
- **pozitivan**: povremeni veliki skokovi gore.

### Excess kurtosis (višak kurtoze, "debeli repovi")
- **0**: ekstremnih dana ima koliko bi bilo kod normalne raspodjele.
- **pozitivan** (npr. 5): **više ekstremnih dana** nego normalno, bilo gore ili dolje.

Dionički fondovi tipično imaju negativan skew i pozitivan višak kurtoze. Oba čine loš scenarij **gorim** nego što bi sama volatilnost rekla.

---

## 5. Formula (točke 12 i 13)

### Momenti (točka 12)
```
M0 = broj dnevnih povrata
M1 = prosjek povrata
M2 = Σ (r − M1)² / M0
M3 = Σ (r − M1)³ / M0
M4 = Σ (r − M1)⁴ / M0

σ  = √M2                 (dnevna volatilnost)
μ1 = M3 / σ³             (skew)
μ2 = M4 / σ⁴ − 3         (višak kurtoze)
```

⚠ Uredba dijeli s **M0**, ne s M0 − 1. To je drukčije od naše volatilnosti (`ddof=1`). Uz 1.000+ dana razlika je zanemariva.

### VaR s Cornish-Fisher popravkom (točka 12)
```
VaR = σ·√N · ( −1,96  +  0,474·μ1/√N  −  0,0687·μ2/N  +  0,146·μ1²/N )  −  0,5·σ²·N
                └─┬─┘    └──────────────── Cornish-Fisher popravak ───────────────┘
            "normalni" dio
```

- **N** = broj dnevnih perioda u preporučenom razdoblju držanja (npr. 250 dana × 3 godine = 750).
- **−1,96**: točka 97,5 % kod normalne raspodjele (1 od 40 slučajeva je gori).
- **Popravak** pomiče −1,96 dalje u minus ako je skew negativan ili ima debelih repova.

### VEV (točka 13)
```
VEV = ( √(3,842 − 2·VaR) − 1,96 ) / √T
```
**T** = razdoblje držanja u godinama.

Ovo "vraća" loš scenarij u broj nalik godišnjoj volatilnosti. **Kad nema skew-a ni debelih repova, VEV = obična godišnja volatilnost** (provjereno testom `test_vev_equals_volatility_for_normal_returns`).

---

## 6. Pravi primjer: Eurizon HR Equity World fond (fond 4)

Podaci iz našeg snapshota, prozor 5 godina do datuma KID-a (2026-06-09):

| Veličina | Vrijednost | Odakle |
|---|---|---|
| Dnevnih povrata (M0) | 1.213 | fond ima cijene od 08/2021, pa samo 4,84 godine |
| Povrata godišnje | 250,5 | 1.213 / 4,84 |
| Razdoblje držanja T | 6 godina | KID: "šest (6) godina" |
| N | 1.503 | 250,5 × 6 |
| σ (dnevna) | 0,666 % | |
| skew μ1 | **−0,80** | povremeni veliki padovi |
| višak kurtoze μ2 | **5,24** | puno ekstremnih dana |

### Korak po korak

**1. Popravak (zagrada):**
```
"normalni" dio:            −1,96
skew dio:      0,474 × (−0,80) / √1503  = −0,00974
kurtoza dio:  −0,0687 × 5,24 / 1503     = −0,00024
skew² dio:     0,146 × 0,80² / 1503     = +0,00006
                                          ─────────
zagrada:                                  −1,96992
```

Popravak je pomaknuo −1,96 na −1,970. **Smjer je dobar (gore), ali pomak je sitan: 0,5 %.**

**2. VaR:**
```
σ·√N = 0,00666 × √1503 = 0,2583
VaR  = 0,2583 × (−1,96992) − 0,5 × 0,00666² × 1503 = −0,5422
```

**3. VEV:**
```
VEV = (√(3,842 + 2 × 0,5422) − 1,96) / √6 = 10,60 %
```

**4. Usporedba:**

| | Vrijednost | Ocjena |
|---|---|---|
| Obična dnevna volatilnost | 10,55 % | 3 |
| VEV bez popravka | 10,55 % | 3 |
| **VEV s Cornish-Fisherom** | **10,60 %** | **3** |
| Službeni SRI | | 4 |

Cornish-Fisher je dodao **0,05 postotnih bodova**. Granica za ocjenu 4 je 12 %. Popravak ni izdaleka nije dovoljan.

---

## 7. "Ako VEV daje manju važnost ekstremima, kako ih onda podiže?"

Dvije različite stvari: **smjer** i **veličina**.

- **Smjer:** popravak uvijek gura loš scenarij **u gore** kad ima velikih padova ili debelih repova. Zato kažemo da "podiže".
- **Veličina:** popravak se **dijeli s √N i s N**. Kod razdoblja od nekoliko godina N je 750 do 1.800, pa je popravak **sitan**.

**Analogija: prstohvat soli.** Sol uvijek čini jelo slanijim, to je smjer. Ali prstohvat u loncu od 100 litara jedva osjetiš, to je veličina.

### Zašto se dijeli s brojem dana?

Kroz puno dana ekstremni dani se "utope". Jedan dan od −5 % je ogroman ako gledaš tjedan, a sitan ako gledaš 3 godine od 750 dana. Statistika to zna: **zbroj puno nasumičnih dana sve više sliči normalnoj raspodjeli**, čak i kad pojedini dani nisu normalni (to je *centralni granični teorem*).

### Dokaz na brojkama: ZB CEE Equity

Fond s najjačim repovima u uzorku (skew −1,92, višak kurtoze 32,5). Isti podaci, različita razdoblja držanja:

| Razdoblje držanja | VEV bez popravka | VEV s Cornish-Fisherom | Razlika |
|---|---|---|---|
| 1 mjesec | 11,34 % | **12,59 %** | +1,25 |
| 1 godina | 11,31 % | 11,60 % | +0,29 |
| 5 godina | 11,31 % | 11,42 % | +0,11 |

Kod **kratkog** razdoblja popravak je velik (i ovaj fond bi prešao u ocjenu 4). Kod **dugog** skoro nestaje. Naši fondovi imaju razdoblja od 2 do 7 godina, pa je popravak svugdje sitan.

---

## 8. Što smo našli

| | Poklapanja sa službenim SRI |
|---|---|
| Naša tjedna volatilnost | 66 od 73 |
| VEV (bankin recept) | 67 od 73 |

- Za fondove **3, 5 i 7** VEV daje **točno** službenu ocjenu → potvrđeno da je razlika bila **način mjerenja** (dnevne cijene).
- Za fondove **2 i 4** VEV daje 3, a službeno je 4 → hipoteza "nagli padovi ih podižu kroz Cornish-Fisher" je **pala**.
- U svih 6 slučajeva gdje se VEV ne poklapa, **službena ocjena je viša**. To se uklapa u pravila koja cijene ne vide: upravitelj smije sam povisiti ocjenu (točka 52a), a za fleksibilne fondove gleda se što fond smije raditi (točka 14).

---

## 9. Naše pretpostavke (moraš ih znati reći)

1. **Broj perioda godišnje** = koliko je cijena fond stvarno objavio godišnje (oko 250, ili oko 365 s vikendima). Uredba kaže samo "broj perioda u razdoblju držanja".
2. **Razdoblje držanja** čitamo iz teksta KID-a ("četiri (4) godine" → 4).
3. **Prozor** = 5 godina do datuma KID-a. Ako fond ima manje, uzimamo ono što ima, ali najmanje 2 godine (minimum iz točke 10).
4. **Ne znamo** podatke koje banka ima, a mi nemamo (referentnu alokaciju, limite rizika, odluke o povišenju).

---

## 10. Pitanja s intervjua

**"Kako se računa SRI?"**
Tržišni rizik (MRM) iz VEV-a: Cornish-Fisher VaR na 97,5 % kroz preporučeno razdoblje držanja, pretvoren u ekvivalentnu godišnju volatilnost i razvrstan u granice 0,5 / 5 / 12 / 20 / 30 / 80 %. Zatim se kombinira s kreditnim rizikom (CRM), a upravitelj ga smije povisiti.

**"Što radi Cornish-Fisher?"**
Popravlja normalnu procjenu VaR-a za asimetriju i debele repove. Kod negativnog skew-a i debelih repova loš scenarij postaje gori.

**"Je li Cornish-Fisher bitan za fondove?"**
Na razdobljima od nekoliko godina jedva, jer se popravak dijeli s brojem perioda. Kod nas je mijenjao VEV za stotinke postotnog boda. Testirao sam to i to mi je srušilo vlastitu hipotezu.

**"Zašto se vaš rezultat razlikuje od službenog?"**
Kod 3 fonda zbog načina mjerenja (dnevne cijene s prepisanim danima ili zakašnjelim cijenama), što bankin recept reproducira. Kod ostalih je službena ocjena viša iz razloga koje cijene ne pokazuju.

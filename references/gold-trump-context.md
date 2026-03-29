# Gold & Trump Cycles — Reference per Skill Claude

Contesto sintetico per le skill `/analisi`, `/check`, `/mercato`.
Usato come knowledge base per interpretare `gold_check` e `trump_cycles` dal full_scan.json.

---

## 1. Gold Fair Value — 7 Modelli

| # | Modello | Fair Value | Affidabilita' | Note |
|---|---------|-----------|---------------|------|
| 1 | Gromen Gold-to-Debt (20% coverage) | $7,091 | ★★★★★ | Foreign-held US Debt ~$8.5T / 261.5M oz riserve x 20% |
| 2 | TIPS/Real Yield | <$3,000 | ★★ | Correlazione rotta dal 2022 — non piu' affidabile |
| 3 | M2/Gold Ratio (target 5.0) | $4,488 | ★★★ | M2 USA / 5.0 = fair value storico |
| 4 | Stoeferle Shadow Price (25% M0) | ~$5,166 | ★★★★ | M0 x 25% / 261.5M oz riserve |
| 5 | DXY Correlation | Neutro (DXY ~100) | ★★★ | Correlazione inversa, non quantificabile |
| 6 | AISC Floor (costo produzione) | $2,210 (floor) | ★★★★ | AISC $1,700 x 1.3 = floor strutturale |
| 7 | Central Bank Reserves | Strutturale rialzista | ★★★★ | Gap EM 7% vs DM 60% in riserve auree |

**Composite usato dal sistema:** 50% Stoeferle + 50% M2/Gold = ~$4,827

---

## 2. Allocazione Oro — Bande Operative

| Deviazione da FV | Allocazione | Azione |
|-------------------|-----------|--------|
| < -20% | 15% max | Accumula aggressivamente |
| -20% a +40% | 5-15% scalato | DCA normale |
| +40% a +60% | 5% minimo | Riduci gradualmente |
| > +60% | 0% | Vendi (bolla) |

Parametri dal codice:
- GOLD_SELL_THRESHOLD: 60% sopra FV
- GOLD_REBUY_THRESHOLD: 40% sopra FV
- MIN_GOLD_ALLOC: 0%, MID: 5%, MAX: 15%
- AISC attuale: $1,605/oz (WGC Q3 2025, stale dopo 180gg)

---

## 3. Oro — Perche' funziona come hedge

- Unico asset non correlato che protegge in crisi reali (non solo backtest)
- SPY 85% + GLD 15% batte Bond allocation (TLT -31% nel 2022, SPY -19%)
- Payoff in crash >-25%: +7.18% medio
- Banche centrali: 1,000+ tonnellate/anno dal 2022 (record)
- USD nelle riserve globali: 72% (2001) -> 56.9% (2025) — de-dollarizzazione strutturale
- Offerta anelastica: zero discovery >50M oz dal 2010, mine-to-production lag 20.8 anni

---

## 4. Trump 10-Step Cycle

Pattern ricorrente osservato 2017-2026:

| Step | Nome | Durata | Trump fa | Mercato | Operativa |
|------|------|--------|----------|---------|-----------|
| 1 | Apertura aggressiva | 1-3gg | Shock declaration, domanda massimalista | -1% a -3%, VIX +2-5 | Non reagire |
| 2 | Escalation retorica | 3-7gg | Raddoppia, insulti, zero dettagli | Volatilita' sale | Monitorare |
| 3 | Azione concreta | Giorni-settimane | Firma EO, tariffe, truppe | -3% a -8%, VIX 20-25 | Hedging |
| 4 | Controparte reagisce | Giorni | Ritorsioni annunciate, media "guerra" | Flight-to-safety | Worst priced in |
| 5 | **PEAK FEAR** | 3-10gg | Raddoppia, sembra no exit | **BOTTOM** (1-5gg), VIX 25-45+ | **COMPRA QUI** |
| 6 | Segnale apertura | 1-2gg | "Grande telefonata con Xi" | Rally +2-4% | Continua accumulo |
| 7 | Negoziazione | 2-4 settimane | "Trattative in corso" | Recupero graduale | Posizionato long |
| 8 | Deal/Accordo | Giorni | Annuncia accordo, fanfare | Rally +3-8%, VIX <20 | Profit-taking |
| 9 | Victory lap | 2-8 settimane | Tour mediatico | Consolidamento | Profit parziale |
| 10 | Nuovo ciclo | 2-8 settimane | Nuovo target, nuovo conflitto | Reset | Ricomincia |

**Timing:** Ciclo completo 2-6 mesi. Steps 1-3: 1-3 settimane. Steps 4-5: 3-10gg. Bottom->Pivot: 1-5gg.

---

## 5. Principi Chiave del Pattern

1. **Trump non vuole MAI un crash permanente** — S&P 500 e' il suo KPI personale. Calo prolungato -> pivot accelerato.
2. **Apertura SEMPRE massimalista** — Domanda iniziale e' il ceiling, non il floor. Deal finale << minaccia.
3. **DITF (Door-in-the-Face)** — Chiede 100 per ottenere 20. Ogni volta.
4. **Pivot legato al dolore di mercato** — S&P -5% tipicamente trigghera accelerazione verso step 6.
5. **Desensibilizzazione** — Ogni ciclo successivo ha reazioni meno violente (Liberation Day -10%, Ott 2025 -5%, Feb 2026 -2%).
6. **Bessent in TV durante sell-off = segnale bottom** — Storico affidabile, 1-3 sessioni dal bottom.

---

## 6. Varianti Conflitto Militare

| Variante | Tipo | Durata | VIX Peak | Operativa |
|----------|------|--------|----------|-----------|
| A | Strike chirurgico (Siria 2017) | 1-7gg | Spike intraday | Non fare nulla |
| B | Escalation retorica (NK 2017) | 3-9 mesi | Moderato | Accumula durante step 2 ripetuti |
| C | Azione maggiore (Soleimani 2020) | 1-2 sett | Alto (30-40) | Aspetta step 4, se risposta simbolica compra |
| D | Proxy/Sanzioni (Iran 2026) | Mesi | Moderato | Defense (LMT, RTX), oro hedge |

---

## 7. Asset Impact durante conflitti

| Asset | Impatto | Timing Recovery |
|-------|---------|-----------------|
| Petrolio | +5-15% spike | Mean reversion 1-3 settimane |
| Oro | +2-8% flight-to-safety | Rally durante escalation |
| Defense (LMT, RTX, ITA) | +3-10% sticky | Mantiene settimane/mesi |
| VIX | Spike 25-45+ | Normalizza 1-3 settimane |
| S&P 500 | -1% a -5% | Recovery 1-4 settimane |
| Semiconduttori | Dip -3/-7% | Recovery T+10/T+15 |

**Oro inverte 62% delle volte entro 10gg dal bottom dei semiconduttori.**

---

## 8. Come usare nelle skill

**Per `/check`:**
- Se `gold_check.should_sell == true` o `gold_check.status != "NORMALE"`: segnala stato oro
- Se `trump_cycles[].step` tra 4 e 6: segnala zona Peak Fear, possibile bottom
- Se `trump_cycles[].step` tra 1 e 3: segnala escalation in corso, cautela sizing

**Per `/analisi`:**
- Se timing.verdict == "ROSSO" e trump_cycles attivo in step 5: paradossalmente momento migliore per comprare (bottom storico)
- Usa gold_check.allocation_pct per suggerire % oro nel portafoglio
- Se gold_check.deviation_pct > 40%: riduci suggerimenti oro

**Per `/mercato`:**
- Mostra sempre step attuale dei cicli con contesto "dove siamo nel pattern"
- Collega cascade_risk a trump_cycles: se step 3-5 + cascade_risk alto -> rischio amplificazione

---

## 9. Mining Stocks — Sintesi

I miners offrono leva operativa sull'oro: AISC fissi (~$1,600) vs prezzo variabile = margine esplode.
Oro +150% ($2,000→$5,000) → margine +467%.

**Tier 1:** NEM (riserve 118 Moz, AISC $1,358), B/Barrick (div 3.5-4%, AISC $1,637), AEM (AISC leader $1,339, giurisdizioni sicure).
**Royalty:** FNV, WPM, RGLD — margini 85-90%, nessun rischio operativo, modello superiore nei cicli completi.
**ETF:** GDX (large-cap, 0.51%), GDXJ (small/mid, 0.52%), RING (globale, 0.39% — migliore per buy-and-hold).

**Posizione scanner:** Miners esclusi dalla selezione automatica (stesso rendimento GLD a 10y, 2x volatilita'). Allocazione satellite max 5%, non sostituto GLD.

---

## 10. Pullback Playbook — Correzioni Oro

**Statistiche aggregate** (9 correzioni >10% dentro bull market, 2001-2026):
- Declino mediano: -14%, medio: -20%
- Durata mediana: 7-9 settimane
- Recovery mediana al vecchio ATH: 4-6 mesi
- Ogni singola correzione dentro un bull market e' stata opportunita' di acquisto

**Segnali di warning:** COT managed money >90° percentile, RSI mensile >80, move parabolico (+20% in <30gg), dollar bounce, Fed hawkish surprise.

**Segnali di acquisto dopo correzione:** Reclaim 50 DMA, RSI daily da <30, volume spike al bottom, fondamentali intatti (CB buying, deficit, de-dollarizzazione).

**Schema DCA per correzioni (budget extra diviso in 4):**

| Trigger | % budget extra |
|---------|---------------|
| Correzione -10% | 25% |
| Correzione -15% | 25% |
| Correzione -20% | 25% |
| RSI <30 o correzione >-25% | 25% (all-in residuo) |

**Livelli di azione attuali:**

| Livello | Azione |
|---------|--------|
| $5,500+ | NO nuovi acquisti, se RSI >75 valutare trim |
| $5,000-5,500 | HOLD, peso 15% standard |
| $4,500-5,000 | Primo ingresso tattico |
| $4,000-4,500 | Secondo + terzo ingresso, peso 18-20% |
| $3,500-4,000 | All-in, peso 22-25% |
| <$3,500 | Verificare se bull market finito |

**Overweight quando:** correzione >15% + RSI mensile <50 + COT capitolazione + fondamentali intatti (min 3/5).
**Trimmare quando:** RSI mensile >80 + COT >90° percentile + move parabolico (min 2/5).

---
*Fonte: knowledge base proprietarie stockpickers.app. Dati aggiornati a marzo 2026.*

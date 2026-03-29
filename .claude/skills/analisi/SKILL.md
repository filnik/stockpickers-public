# Skill: /analisi — Advisor Interattivo StockPickers

## Descrizione
Advisor di investimento personalizzato. Analizza il mercato, chiede il profilo dell'utente, e suggerisce titoli filtrati per rischio e strategia.

## Trigger
L'utente chiede consigli su cosa comprare, dove investire, o usa `/analisi`.

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Prova prima gli script Python per dati gia' strutturati:

1. **Raccomandazioni per profilo:** `python3 scripts/stock_advisor.py --profile [PROFILO]` via Bash
   - Se il profilo e' noto (da portfolio.json o step 4), usalo direttamente
   - Output JSON con candidati filtrati, PE switch, market conditions
2. **Stato mercato:** `python3 scripts/market_status.py` via Bash
   - Output JSON con semaforo, crash check, algo flows, gold, geopolitica, trump cycles, outlook

Se entrambi funzionano: hai gia' tutti i dati necessari. Salta al Step 3 (portfolio).
Se uno o entrambi falliscono: fallback WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt WebFetch: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

### Step 2: Controlla freschezza dati
Se hai usato Python, il campo `freshness_warning` nell'output indica se i dati sono vecchi.
Se hai usato WebFetch, leggi il campo `generated` nel JSON. Se la data e' piu' vecchia di 48 ore:
- Avvisa: "I dati risalgono a [data]. Potrebbero non riflettere la situazione attuale."
- Continua comunque con l'analisi.

### Step 3: Controlla portfolio
Prova in ordine:
1. `python3 scripts/portfolio_calc.py --status` via Bash — se funziona, hai holdings e P&L gia' calcolati
2. Se Python fallisce: prova a leggere `portfolio_state.json` con Read tool
3. Se nessuno dei due: prova `portfolio.json` (formato legacy semplice)
4. Se non esiste nulla: procedi senza, chiedera' le preferenze

### Step 4: Chiedi all'utente (se non ha portfolio.json con preferenze)
Usa AskUserQuestion con 3 domande in sequenza:

**Domanda 1 — Profilo rischio:**
- Conservativo: cerco stabilita' e protezione del capitale
- Bilanciato: mix crescita e sicurezza (Consigliato)
- Aggressivo: massima crescita, accetto volatilita' alta

**Domanda 2 — Budget mensile:**
- 500 EUR
- 1000 EUR
- 2000 EUR
- 5000+ EUR

**Domanda 3 — Strategia** (le opzioni cambiano in base al profilo scelto):

**Se Conservativo:**
- Obbligazioni + Oro: 50% obbligazioni (BTP/Bund 2-5y) + 20% oro + 30% cash. MaxDD atteso -5%, CAGR +3-5%
- Obbligazioni + ETF + Oro (Consigliato): 40% obbligazioni + 25% ETF (SWDA/CSSPX) + 15% oro + 20% cash. MaxDD -10%, CAGR +5-8%
- Difensivo con azioni quality: 30% obbligazioni + 25% azioni quality safe (mega cap difensive) + 15% oro + 30% cash. MaxDD -15%, CAGR +8-10%

**Se Bilanciato:**
- Core (Consigliato): 2 azioni quality + 1 slot dip + 15% oro + 15% cash. CAGR atteso +15-20%, MaxDD -15/-22%. Backtest 2020-2025: top 1-2 Clenow + dip R200% 3 slot
- Quality focus: 3 azioni quality + 15% oro + 15% cash. Piu' stabile, meno opportunistico. CAGR +12-15%, MaxDD -15%
- Dip opportunistico: 1 azione quality + 2 slot dip (mega cap safe tipo GOOGL, MSFT) + 15% oro. Piu' trading attivo. CAGR +10-18%, MaxDD -22%

**Se Aggressivo:**
- Solo Quality (max CAGR): top 1 titolo per Clenow, 90% equity + 10% cash. CAGR storico +35.9%, MaxDD -45%. Backtest: concentrato, alta volatilita'
- Quality + Dip aggressivo (Consigliato): 2 quality + 2 dip R200% (fallen angels -15%+) + 10% cash. Diversificato, MaxDD -30%, CAGR +25-30%
- Full Dip: 3 slot dip su fallen angels + retracement profondi, R200%, timeout 180gg. CAGR +18.9%, MaxDD -8.7%. Backtest: miglior Sharpe

### Step 5: Presenta il semaforo mercato
Prima di tutto, mostra lo stato del mercato dal campo `timing`:

```
## Stato Mercato: [VERDICT_EMOJI] [verdict] — [verdict_label]

[summary dal timing]

### Indicatori
[tabella crash_check.indicators con emoji colore]

### Algo Flows: [direction] ($[net_flow_billions]B netti)
[top 3-4 algo piu' significativi con flow e direzione]
```

Se il semaforo e' ROSSO:
- Avvisa chiaramente che NON e' il momento ideale per nuove posizioni
- Suggerisci sizing ridotto (25-50% del normale) o attesa
- Mostra comunque le opportunita' per chi vuole comprare il dip

### Step 5b: Allocazione asset class

Dopo il semaforo, mostra la tabella allocazione in base a profilo + strategia scelta + budget:

1. Calcola gli importi in EUR per ogni asset class dalla strategia scelta
2. Se semaforo ROSSO: shift +10% verso oro/cash, -10% dalla classe piu' rischiosa. Nota esplicita nella tabella.

**Strumenti per asset class:**

- **Obbligazioni** (solo profili conservativi): BTP Italia (inflazione-linked), BTP breve scadenza 2-3y, Bund tedeschi. NO ETF obbligazionari — fluttuano come azioni con rendimenti inferiori, perdono il vantaggio della certezza del capitale a scadenza.
- **ETF** (se nella strategia): SWDA (MSCI World), CSSPX (S&P 500), VWCE (All-World Acc). Un solo ETF basta, SWDA o CSSPX consigliato.
- **Oro**: SGLD (iShares Physical Gold) o 4GLD.DE (Xetra-Gold, 0% TER). Controllare `gold_check.deviation_pct` per aggiustare: se > +40% ridurre allocazione oro, se < -20% aumentare.
- **Azioni**: i titoli filtrati dallo Step 6 (solo la quota equity del budget)
- **Cash**: liquidita' pronta per opportunita' dip o rientro post-correzione

**Esempio output per Bilanciato Core con 2000 EUR:**

```
## Allocazione Proposta: Core (2000 EUR)

| Asset Class | % | Importo | Strumenti |
|-------------|---|---------|-----------|
| Azioni quality | 35% | 700 EUR | 2 titoli (vedi sotto) |
| Slot dip | 15% | 300 EUR | 1 titolo in dip (vedi sotto) |
| Oro | 15% | 300 EUR | SGLD / 4GLD.DE |
| Cash | 15% | 300 EUR | Liquidita' per opportunita' |

CAGR atteso: +15-20% | MaxDD atteso: -15/-22% | Backtest: 2020-2025
```

**Esempio con shift ROSSO:**

```
## Allocazione Proposta: Core (2000 EUR) — Semaforo ROSSO attivo

| Asset Class | % | Importo | Note |
|-------------|---|---------|------|
| Azioni quality | 25% | 500 EUR | -10% per semaforo ROSSO |
| Slot dip | 15% | 300 EUR | Solo mega cap difensive |
| Oro | 20% | 400 EUR | +5% shift protettivo |
| Cash | 20% | 400 EUR | +5% shift protettivo |

Nota: con semaforo ROSSO, l'allocazione azioni e' ridotta del 10% a favore di oro e cash.
Sizing ridotto consigliato. Considerare di attendere segnale GIALLO/VERDE prima di entrare.
```

**Allocazioni per ogni combinazione profilo/strategia:**

**Conservativo:**
| Strategia | Obbligazioni | ETF | Azioni | Oro | Cash |
|-----------|-------------|-----|--------|-----|------|
| Obbl + Oro | 50% | — | — | 20% | 30% |
| Obbl + ETF + Oro | 40% | 25% | — | 15% | 20% |
| Difensivo + Quality | 30% | — | 25% | 15% | 30% |

**Bilanciato:**
| Strategia | Quality | Dip slot | Oro | Cash |
|-----------|---------|----------|-----|------|
| Core | 35% (2 titoli) | 15% (1 slot) | 15% | 15% |
| Quality focus | 50% (3 titoli) | — | 15% | 15% |
| Dip opportunistico | 20% (1 titolo) | 30% (2 slot) | 15% | 15% |

Nota: il rimanente 20% del Core e' cash di riserva per opportunita' extra.

**Aggressivo:**
| Strategia | Quality | Dip slot | Cash |
|-----------|---------|----------|------|
| Solo Quality | 90% (top 1) | — | 10% |
| Quality + Dip | 40% (2 titoli) | 50% (2 slot R200%) | 10% |
| Full Dip | — | 90% (3 slot R200%) | 10% |

### Step 6: Filtra e presenta le opportunita'

**IMPORTANTE:** I titoli raccomandati in questo step riguardano **solo la quota azioni singole** del budget (calcolata nello Step 5b). Il resto del budget e' gia' allocato a obbligazioni, ETF, oro e cash.

**IMPORTANTE — Struttura JSON diversa per lista:**

`top_picks` ha campi al top level: `rating`, `description`, `fundamentals.pe/fwd_pe/rev_growth/margins/roe`, `pro[]`, `con[]`, `algo_direction`, `algo_details`, `next_earnings`.

Tutte le altre liste (`dips`, `quality`, `growth`, `fallen`, `retracement`) hanno:
- Rating/descrizione/pro/con dentro `analysis`: `analysis.rating`, `analysis.description`, `analysis.pro[]`, `analysis.con[]`
- Fondamentali con nomi diversi: `trailing_pe`, `forward_pe`, `revenue_growth`, `profit_margins`, `roe`
- Campi extra: `clenow`, `wyckoff_phase`, `defensive_ok`, `earnings_quality`, `fcf_yield`, `sector`, `industry`
- Campi specifici: `drop_pct`/`stabilized` (dips), `rsi` (fallen), `expected_growth` (growth), `target_price`/`upside_pct` (retracement)

**Filtri per profilo:**
- **Conservativo**: Privilegia `quality` e `fallen` con `defensive_ok == true`. Tra i dips, solo quelli con `stabilized == true`. Preferisci `wyckoff_phase` che contiene "Accumulation". Ordina per `clenow` decrescente. Evita growth ad alta volatilita'. Escludi titoli con `clenow < 50`.
- **Bilanciato**: `top_picks` sempre + `dips` con `analysis.rating` BUY o STRONG BUY e `stabilized == true` + `quality` con `defensive_ok == true` + `fallen` con `analysis.rating` BUY o STRONG BUY. Mix quality/growth. Preferisci titoli con `wyckoff_phase` in Accumulation o Markup. Escludi titoli con `clenow < 30`.
- **Aggressivo**: `growth` (ordina per `expected_growth` decrescente) + dips profondi (`drop_pct < -15%`). Include `retracement` (ordina per `upside_pct` decrescente). Non filtrare per `stabilized`. Nessun filtro Clenow minimo.

**Filtri aggiuntivi per tutti i profili:**
- Escludi titoli con `earnings_quality < 0.5` (qualita' utili bassa = rischio manipolazione)
- Preferisci titoli con `fcf_yield > 4%` (genera cassa reale)
- Per profilo conservativo: escludi anche `earnings_quality < 0.8`

**Ranking fine con Wyckoff:**
- Usa `wyckoff_phase_score` (numerico) per ordinare titoli a parita' di rating
- Score piu' alto = segnale di accumulazione istituzionale piu' forte
- Se due titoli hanno stesso rating e Clenow simile, preferisci quello con wyckoff_phase_score maggiore

**Filtro speciale per strategia "Dip opportunistico" (bilanciato) e "Dip mega cap safe":**
- Solo titoli con `market_cap > 50000000000` ($50B+) e `defensive_ok == true`
- Priorita' a settori difensivi (Healthcare, Consumer Staples, Utilities) o mega cap tech consolidate

**Per ogni titolo raccomandato mostra:**

Aggiungere SEMPRE per ogni titolo:
- **Sizing suggerito**: importo in EUR = budget azioni / numero slot della strategia
- **Target e timeout** dalla strategia scelta:
  - Quality: target Clenow-based, exit se Clenow < 15 (sistema di momentum)
  - Dip R200%: target = +200% del drop (es. drop -10% → target +20%), timeout 120gg (dips), 150gg (fallen), 180gg (retracement)
  - Dip R130%: target = +130% del drop, stessi timeout
- **Se dip/fallen/retracement**: mostrare `drop_pct` e categoria (dip alert / correction / fallen angel / retracement) con parametri specifici

Se da `top_picks`:
```
### [N]. [TICKER] — [name] | Rating: [rating]

[description - 2-3 frasi max]

| Metrica | Valore |
|---------|--------|
| P/E Forward | [fundamentals.fwd_pe] |
| Revenue Growth | [fundamentals.rev_growth]% |
| Margini | [fundamentals.margins]% |
| ROE | [fundamentals.roe]% |

**Pro:** [lista pro, max 3]
**Contro:** [lista con, max 2]

**Algo Flows:** [algo_direction] — [algo_details breve]

**Prossimi Earnings:** [next_earnings.date] ([next_earnings.days_away] giorni) — [next_earnings.note breve]
```

Se da altre liste (`dips`, `quality`, `growth`, `fallen`, `retracement`):
```
### [N]. [TICKER] — [name] | Rating: [analysis.rating]

[analysis.description - 2-3 frasi max]

| Metrica | Valore |
|---------|--------|
| P/E Forward | [forward_pe] |
| Revenue Growth | [revenue_growth]% |
| Margini | [profit_margins]% |
| ROE | [roe]% |
| Clenow | [clenow] |
| Wyckoff | [wyckoff_phase] |
[se in dips:] | Dip | [drop_pct]% | Stabilizzato: [stabilized] |
[se in fallen:] | RSI | [rsi] |
[se in growth:] | Expected Growth | [expected_growth]x |
[se in retracement:] | Upside | [upside_pct]% → $[target_price] |

**Pro:** [analysis.pro, max 3]
**Contro:** [analysis.con, max 2]

**Prossimi Earnings:** [next_earnings se presente]
```

### Step 7: Contestualizza con portfolio (se disponibile)
Se hai dati portfolio (da Step 3):
- Indica quali titoli raccomandati ha gia' in portafoglio con P&L attuale
- Suggerisci se mediare, mantenere, o diversificare

**Contesto P&L (con Python — piu' preciso):**
Prova `python3 scripts/tax_calc.py --portfolio --prices '{"TICKER":PREZZO,...}'` per calcolo P&L netto con tasse.
Se fallisce: calcola manualmente (shares x current_price) - cost_basis.
Prezzi attuali: usa quelli dal full_scan.json (campo `price` nelle liste scanner) o WebSearch.

**Allocazione vs target:**
Prova `python3 scripts/rebalance_calc.py --profile PROFILO --prices '{"TICKER":PREZZO,...}'`
Se fallisce: calcola manualmente la % di ogni posizione sul totale.
Confronta con i target della **strategia scelta dall'utente** (vedi tabelle allocazione nello Step 5b).
Non usare piu' le vecchie allocazioni fisse (70/20/10). La strategia scelta determina i target.

**Suggerimenti rebalance:**
- Se una posizione > 30% del portafoglio: segnala concentrazione (tranne per strategia "Solo Quality" dove e' atteso)
- Se oro sotto target della strategia: suggerisci aumento allocazione SGLD/4GLD.DE
- Se cash > target: suggerisci deployment graduale sui prossimi dip
- Se obbligazioni sotto target (profilo conservativo): suggerisci BTP/Bund a breve scadenza

### Step 8: Gold check
Mostra sempre lo stato dell'oro dal campo `gold_check`:
- Prezzo vs Fair Value e deviazione %
- Azione suggerita (MANTIENI/COMPRA/VENDI/RIDUCI)
- Allocazione % suggerita

### Step 9: Geopolitica e cicli (se rilevanti)
Se ci sono conflitti con colore "red" o trump_cycles attivi:
- Mostra un riepilogo dei rischi geopolitici (da `timing.geopolitica.conflicts[]`)
- Per ogni trump_cycle attivo mostra: `name`, step `step/total_steps`, `next_step`, `impact`
- Per le predictions rilevanti mostra: `actor`, `action`, `probability`, `market_impact`
- Collega l'impatto ai titoli raccomandati

**Contesto Gold/Trump (riferimento: references/gold-trump-context.md):**
- Se `gold_check.deviation_pct > 40%`: nota che l'oro e' sopravvalutato, suggerisci allocazione ridotta
- Se un `trump_cycles[].step` e' tra 4 e 6 (Peak Fear): segnala che storicamente e' il momento migliore per comprare, nonostante il panico
- Se `trump_cycles[].step` e' tra 1 e 3 e `timing.verdict` e' GIALLO/ROSSO: suggerisci sizing ridotto in attesa del bottom

### Step 10: Disclaimer
Concludi SEMPRE con:
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. Consulta un professionista prima di investire."

### Step 10b: Per approfondire
Suggerisci le altre skill disponibili in base al contesto:
- `/check TICKER` per analisi dettagliata di un singolo titolo
- `/opportunita` per esplorare tutte le opportunita' con filtri avanzati
- `/oro` per analisi dedicata sull'oro
- `/algo` per i flussi algoritmici nel dettaglio
- `/trump` per i cicli politici
- `/situazione` per analisi geopolitica 360
- `/bank` per analisi settore bancario
- `/portfolio` per gestire il portafoglio

## Output atteso
Report strutturato con:
1. Semaforo mercato con indicatori
2. Tabella allocazione asset class con importi EUR (obbligazioni, ETF, azioni, oro, cash)
3. Titoli raccomandati con sizing EUR, target e timeout per la quota azioni
4. Contesto portfolio (P&L, allocazione vs target strategia, rebalance)
5. Gold status
6. Rischi geopolitici attivi
7. Disclaimer

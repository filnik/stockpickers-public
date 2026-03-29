# StockPickers Advisor

AI-powered investment advisor basato sui dati di [stockpickers.app](https://stockpickers.app).

## Cosa fa

Questo progetto trasforma Claude in un **advisor di investimento personale** che:
- Analizza lo stato del mercato in tempo quasi-reale (crash check, algoritmi, geopolitica)
- Suggerisce titoli in base al tuo profilo di rischio e strategia preferita
- Monitora i titoli che ti interessano tra quelli nel radar (~80-100 ticker)

## Come funziona

I dati vengono da `stockpickers.app/full_scan.json`, generato da scanner proprietari che combinano:
- **8 indicatori di rischio** (VIX, Buffett Indicator, CAPE, credit spread, oil, gold, crash detection)
- **12 algoritmi di flusso** che modellano ~85% del volume di mercato (Vol Control, CTA, Stat Arb, Risk Parity, Momentum, Buybacks, Gamma, 0DTE, HFT, Carry Trade, Index Rebalancing, Margin Calls)
- **Clenow Momentum Score** (trend strength x trend clarity R2)
- **Filtri Quality** (salute finanziaria, PEG, ROIC, margini)
- **Wyckoff Analysis** (fasi di accumulazione/distribuzione)
- **Analisi geopolitica** e cicli politici (tariffe, FED, conflitti)

## Skills disponibili

| Comando | Descrizione |
|---------|-------------|
| `/analisi` | Advisor interattivo: profilo rischio, strategia, suggerimenti titoli con contesto portfolio |
| `/check TICKER` | Analisi singolo titolo con algo impact, trump cycles, portfolio context |
| `/mercato` | Stato mercato rapido: semaforo, rischi, algo flows, outlook |
| `/portfolio` | Gestione portfolio: status, buy/sell, rebalance, history, setup |
| `/opportunita` | Explorer scanner: filtra e ordina tutte le opportunita' con criteri avanzati |
| `/oro` | Advisor oro dedicato: fair value, allocazione, mining stocks, pullback playbook |
| `/algo` | Interprete flussi algoritmici: 12 algo, cascade risk, impatto settoriale |
| `/trump` | Tracker cicli politici: 10-step pattern, predictions, impatto settoriale |
| `/situazione` | Analisi geopolitica 360: 7 categorie, severita', action items, outlook 30gg |
| `/bank [TICKER]` | Analisi settore bancario: metriche specifiche, peer group, valuation, red flags |
| `/full-scan` | Report comprensivo: semaforo, crash check, algo, opportunita', portfolio, gold, outlook |
| `/watchlist` | Gestione watchlist personale: add, remove, list, check vs scanner data |

## Come interpretare i rating

| Rating | Significato |
|--------|-------------|
| **STRONG BUY** | Qualita' eccellente + momentum forte + fondamentali convincenti |
| **BUY** | Buona opportunita' con qualche riserva (timing, valutazione, rischio specifico) |
| **HOLD** | Titolo valido ma non il momento ideale per entrare |

## Profili di rischio

| Profilo | Varianti | MaxDD atteso | CAGR storico |
|---------|----------|-------------|-------------|
| **Conservativo** | Obbligazioni+Oro / Obbl+ETF+Oro / Difensivo+Quality | -5% a -15% | +3% a +10% |
| **Bilanciato** | Core / Quality focus / Dip opportunistico | -15% a -22% | +10% a +20% |
| **Aggressivo** | Solo Quality / Quality+Dip / Full Dip | -8% a -45% | +18% a +36% |

Dettaglio varianti:
- **Conservativo Obbl+Oro**: 50% obbligazioni (BTP/Bund 2-5y) + 20% oro + 30% cash
- **Conservativo Obbl+ETF+Oro**: 40% obbl + 25% ETF (SWDA/CSSPX) + 15% oro + 20% cash
- **Conservativo Difensivo+Quality**: 30% obbl + 25% azioni quality safe + 15% oro + 30% cash
- **Bilanciato Core** (consigliato): 35% quality (2 titoli) + 15% dip (1 slot) + 15% oro + 15% cash + 20% riserva
- **Bilanciato Quality focus**: 50% quality (3 titoli) + 15% oro + 15% cash
- **Bilanciato Dip opportunistico**: 20% quality (1 titolo) + 30% dip (2 slot mega cap safe) + 15% oro + 15% cash
- **Aggressivo Solo Quality**: 90% top 1 Clenow + 10% cash. CAGR +35.9%, MaxDD -45%
- **Aggressivo Quality+Dip** (consigliato): 40% quality (2) + 50% dip R200% (2 slot) + 10% cash
- **Aggressivo Full Dip**: 90% dip R200% (3 slot fallen angels) + 10% cash. CAGR +18.9%, MaxDD -8.7%

## Metodologia sintetica

### Momentum (Clenow Score)
Misura la forza e la qualita' del trend di prezzo. Score = pendenza trend x R2 (linearita').
Un Clenow alto = trend forte E pulito (non volatile). Usato per ranking, non come segnale isolato.

| Clenow | Interpretazione |
|--------|----------------|
| > 200  | Eccezionale     |
| 100-200| Forte           |
| 50-100 | Moderato        |
| < 50   | Debole          |

R2 (Trend Clarity): misura quanto il trend e' lineare vs rumoroso.
R2 = 1.0: trend perfettamente lineare. R2 = 0.5: trend con molto rumore. R2 < 0.3: nessun trend.
Il Clenow score incorpora R2 nel calcolo: score = annualized_return x R2 x 100.
Clenow minimo per mantenere una posizione nel sistema: 15.0.

### Filtri Quality
- **Defensive**: Net Margin > 0%, ROE > 15%, Current Ratio > 0.8, D/E < 300% (esclude aziende in difficolta')
- **PEG/ROIC**: PEG < 0.5 (crescita a prezzo ragionevole), ROIC > 10% (capitale impiegato bene)

### Wyckoff
Identifica fasi di accumulazione (istituzionali che comprano silenziosamente) e distribuzione (vendono).
Segnali chiave: Higher Low (HL), Spring, Selling Climax (SC). Validato su 13K+ segnali storici.

### Algo Flows
Modella i flussi meccanici dei 12 principali tipi di algoritmi istituzionali.
I flussi sono in $B/giorno e indicano pressione di acquisto/vendita strutturale.
Pro-ciclici (Vol Control, CTA, Risk Parity) possono amplificare movimenti.

### Semaforo Mercato
- **VERDE** (COMPRA): Rischi contenuti, flussi positivi, nessun tail risk
- **GIALLO** (CAUTELA): Rischi moderati, sizing ridotto consigliato
- **ROSSO** (STOP): Tail risk attivi, evitare nuove posizioni o sizing minimo

Calcolo: conta gli indicatori crash_check con colore WARNING o peggiore.
- VERDE: 0-2 indicatori attivi
- GIALLO: 3 indicatori attivi
- ROSSO: 4+ indicatori attivi

### Risk Monitor Layers
Quando il crash check raggiunge livelli elevati, il sistema riduce automaticamente l'esposizione growth:
- **WARNING** (3 indicatori): -25% allocazione growth, trasferita a oro
- **ALLARME** (4+ indicatori): -50% allocazione growth, trasferita a oro

### P/E Switch Strategy
Il sistema di selezione titoli quality usa un meccanismo adattivo basato sulle valutazioni:
- **Growth mode** (P/E medio pool < 70): concentra su TOP 1 titolo per Clenow score
- **Value mode** (P/E medio pool >= 70): diversifica su TOP 2 titoli per Clenow score

### Criteri di ingresso scanner

| Scanner | Criteri Entry | Ranking |
|---------|--------------|---------|
| **Dip Alerts** | Drop ≥-7% da rolling high 20gg, MA200 + Mom>0, cp≥0.4 | Per drop % |
| **Fallen Angels** | RSI(2) <25 o drop >-20% da 52w high, mega cap >$50B | Per RSI crescente |
| **Retracement** | Drop >-15% da 52w high, MA200, Mom>0, Clenow≥30 | Per drop % |
| **Quality** | Clenow≥30, prezzo vicino EMA50, defensive_ok=true | Per Clenow score |
| **Growth** | Trailing/Forward P/E indica >+30% crescita attesa | Per expected_growth |

### Timing Mercato US
Orari chiave per entry/exit (CET):
- **14:30**: Dati macro US (NFP, CPI, PPI) — evitare entry nei 5 min prima/dopo
- **15:30**: Apertura NYSE — spread massimi, entry ideale 15:45-16:00
- **21:50-22:00**: MOC closing — pump/dump da rebalancing

### Allocazione Oro
Allocazione dinamica basata sulla deviazione dal Fair Value:

| Deviazione da FV | Allocazione | Azione |
|-------------------|-----------|--------|
| < -20% | 15% max | Accumula aggressivamente |
| -20% a +40% | 5-15% scalato | DCA normale |
| +40% a +60% | 5% minimo | Riduci gradualmente |
| > +60% | 0% | Vendi |

Fair Value blended = 50% Stoeferle Shadow + 50% M2/Gold Ratio.
Floor strutturale = AISC x 1.3 (~$2,210 attuale).

## Struttura dati full_scan.json

Il JSON ha due tipi di struttura. Conoscerle e' essenziale per estrarre i dati correttamente.

### `top_picks[]` — Arricchiti manualmente, campi al top level
```
ticker, name, description, rating, source, reason
fundamentals: { pe, fwd_pe, rev_growth, margins, roe }
pro[], con[]
algo_direction, algo_details
next_earnings: { date, days_away, consensus, note }
```

### `dips[]`, `quality[]`, `growth[]`, `fallen[]`, `retracement[]` — Auto-generati
Struttura DIVERSA da top_picks:
```
ticker, name, price, market_cap, sector, industry
trailing_pe, forward_pe, revenue_growth, profit_margins, roe
current_ratio, debt_equity, earnings_quality, fcf_yield
clenow, defensive_ok, wyckoff_phase, wyckoff_phase_score
link (URL investing.com)
analysis: { rating, description, verdict, pro[], con[], auto_generated }
next_earnings: { date, days_away } (se disponibile)
```

Campi specifici per lista:
- **dips**: `drop_pct`, `high_val`, `recovery_pct`, `stabilized`, `close_position`, `mom_pct`, `is_strong`
- **quality**: `peg`, `roic`, `volume_strength`, `volume_signals`
- **growth**: `expected_growth` (trailing/fwd PE expansion ratio)
- **fallen**: `rsi`, `drop_pct`, `high_52w`, `defensive_reason`, `volume_warning`, `strategy`
- **retracement**: `drop_pct`, `high_52w`, `target_price`, `upside_pct`, `mom_pct`

### Root level
```
generated (ISO timestamp, es. "2025-06-15T14:30:00Z" — usato per freshness check)
```

### `timing` — Stato mercato
```
verdict (VERDE|GIALLO|ROSSO), verdict_label, summary
crash_check: { total, indicators[]: { name, value, color } }
algo_flows: { net_flow_billions, direction, cascade_risk, signals[]: { algo, direction, flow, confidence, detail } }
algo_explainer (HTML string)
gold_check: { gold_price, fair_value, deviation_pct, status, allocation_pct, should_sell, action }
geopolitica: { conflicts[]: { name, status, phase, market_impact, color }, summary }
trump_cycles[]: { name, type, step, total_steps, next_step, timing, impact, steps_detail[], predictions[]: { actor, action, probability, timing, market_impact } }
```

### `outlook` — Prospettive
```
direction, summary, scenarios[]: { name, probability, description }, action_items[]
```

### `levels_to_watch[]` — Livelli chiave
```
level, value, significance, scenario
```

## Portfolio — Gestione Avanzata

### portfolio_state.json (formato principale)

Il portfolio e' gestito da `core/portfolio_manager.py` e salvato in `portfolio_state.json`:

```json
{
  "equity_units": {"NVDA": 5.0},
  "equity_cost_basis": {"NVDA": 500.00},
  "gold_units": 0,
  "gold_cost_basis": 0,
  "total_invested": 500.00,
  "total_cash_out": 0,
  "total_realized_gains": 0,
  "total_taxes_paid": 0,
  "history": [{"date": "...", "action": "BUY", "ticker": "NVDA", "units": 5, "price_eur": 100, "amount": 500}],
  "tickers": {"NVDA": {"name": "NVIDIA Corporation", "isin": "...", "buy_type": "momentum"}},
  "last_update": "2026-01-15"
}
```

### Script Python opzionali

Ogni script e' invocabile via `python3 scripts/nome.py` e restituisce JSON su stdout:

| Script | Uso | Descrizione |
|--------|-----|-------------|
| `portfolio_calc.py` | `--status`, `--buy T U P`, `--sell T U P`, `--buy-gold U P`, `--sell-gold U P`, `--history`, `--validate`, `--recalc` | Wrapper CLI per portfolio_manager |
| `tax_calc.py` | `--gain 1000 --rate 0.26`, `--portfolio --prices '{...}'` | Calcoli fiscali (default 26% IT) |
| `rebalance_calc.py` | `--profile balanced --prices '{...}'` | Suggerimenti ribilanciamento vs target |
| `stock_advisor.py` | `--profile balanced [--top 5] [--scan-file F]` | Raccomandazioni titoli per profilo rischio |
| `market_scanner.py` | `--scanner quality [--sector Tech] [--min-clenow 100] [--defensive-only] [--sort clenow]` | Navigazione e filtro opportunita' scanner |
| `market_status.py` | `[--section semaforo\|crash\|algo\|gold\|geopolitica\|trump\|outlook\|levels] [--scan-file F]` | Stato mercato strutturato |

**Pattern Python opzionale:** Le skill provano prima Python (piu' preciso), poi fallback manuale (Read + calcoli a mano).

### portfolio.json (formato legacy semplice)

Ancora supportato per backward compatibility:

```json
{
  "holdings": [
    {"ticker": "NVDA", "shares": 10, "avg_price": 120.0},
    {"ticker": "GLD", "shares": 5, "avg_price": 180.0}
  ],
  "monthly_budget": 1000,
  "risk_profile": "balanced",
  "strategy": "quality"
}
```

## Disclaimer

Questo strumento e' a scopo **puramente informativo e didattico**.
NON costituisce consulenza finanziaria, raccomandazione di investimento, o sollecitazione all'acquisto/vendita di strumenti finanziari.
I risultati passati (backtest) non garantiscono rendimenti futuri.
Ogni decisione di investimento e' responsabilita' esclusiva dell'utente.
Consulta un consulente finanziario autorizzato prima di investire.

## Link utili

- [StockPickers - Home](https://stockpickers.app) — Report completo mercato + opportunita'
- [StockPickers - Strategia](https://stockpickers.app/strategia) — Approccio operativo e backtest
- [StockPickers - Metodologia](https://stockpickers.app/metodologia.html) — Come funzionano gli scanner
- [StockPickers - Algoritmi](https://stockpickers.app/algoritmi.html) — 12 algoritmi istituzionali
- [StockPickers - Oro](https://stockpickers.app/oro.html) — Modelli fair value, supercicli, mining stocks, allocazione
- [StockPickers - Banche](https://stockpickers.app/banche.html) — Framework analisi settore bancario
- [StockPickers - Cicli Trump](https://stockpickers.app/trump-cycles.html) — Pattern negoziali e timing

# Skill: /opportunita — Explorer Scanner

## Descrizione
Esplora tutte le opportunita' nel radar StockPickers con filtri interattivi: tipo lista, settore, momentum, qualita' difensiva, Wyckoff, ordinamento personalizzato.

## Trigger
L'utente chiede `/opportunita`, cosa c'e' nel radar, esplorare titoli, opportunita' di mercato, o vuole navigare gli scanner.

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Prova prima lo script Python per dati gia' filtrati e ordinati:

`python3 scripts/market_scanner.py --scanner [TIPO] [FILTRI]` via Bash

Argomenti disponibili:
- `--scanner top_picks|dips|quality|growth|fallen|retracement|all` (required)
- `--sector Technology` (filtro settore, partial match)
- `--min-clenow 100` (Clenow minimo)
- `--defensive-only` (solo defensive_ok=true)
- `--wyckoff-accumulation` (solo fase Accumulation)
- `--sort clenow|drop_pct|expected_growth|upside_pct|rating` (ordinamento)
- `--top 20` (max risultati)

Se funziona: hai gia' risultati filtrati, ordinati, con dedup e portfolio annotation. Vai al Step 3 (sommario).
Se fallisce: fallback WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

### Step 2: Controlla freschezza dati
Se hai usato Python, il campo `freshness_warning` nell'output indica se i dati sono vecchi.
Se hai usato WebFetch, leggi il campo `generated` nel JSON. Se la data e' piu' vecchia di 48 ore:
- Avvisa: "I dati risalgono a [data]. Potrebbero non riflettere la situazione attuale."
- Continua comunque con l'analisi.

### Step 3: Sommario radar
Conta i titoli in ogni lista e mostra un sommario:

```
# Opportunita' nel Radar StockPickers
_Aggiornato: [generated]_

| Scanner | Titoli | Descrizione |
|---------|--------|-------------|
| Top Picks | [N] | Selezioni manuali con analisi approfondita |
| Dip Alerts | [N] | Cali >=7% su titoli quality (stabilizzati e non) |
| Quality | [N] | Fondamentali eccellenti + momentum |
| Growth | [N] | Massima crescita attesa (P/E expansion) |
| Fallen Angels | [N] | Mega cap in ipervenduto (RSI<25 o -20% da 52w) |
| Retracement | [N] | Ritracciamenti da 52w high con upside |

**Totale:** [N] opportunita' nel radar
```

### Step 4: Chiedi filtri all'utente
Usa AskUserQuestion con opzioni multiple:

**Tipo lista:**
"Quale scanner vuoi esplorare?"
- Dips — Cali su titoli quality
- Quality — Fondamentali eccellenti
- Growth — Massima crescita
- Fallen Angels — Mega cap in ipervenduto
- Retracement — Ritracciamenti con upside
- Top Picks — Selezioni manuali
- Tutti — Mostra tutto il radar

**Settore** (opzionale):
"Filtrare per settore? (lascia vuoto per tutti)"
- Technology
- Healthcare
- Financial Services
- Communication Services
- Consumer Cyclical
- Industrials
- Energy
- (o altro settore presente nei dati)

**Range Clenow** (opzionale, non applicabile a top_picks):
"Filtrare per momentum (Clenow Score)?"
- > 200 — Eccezionale
- > 100 — Forte
- > 50 — Moderato
- Tutti — Nessun filtro

**Solo defensive_ok** (opzionale, non applicabile a top_picks):
"Mostrare solo titoli che passano il filtro difensivo? (si/no)"

**Solo Wyckoff Accumulation** (opzionale, non applicabile a top_picks):
"Mostrare solo titoli in fase di accumulazione Wyckoff? (si/no)"

**Ordinamento:**
"Come ordinare i risultati?"
- Clenow — Per momentum decrescente
- Drop% — Per calo maggiore (solo dips/fallen/retracement)
- Expected Growth — Per crescita attesa (solo growth)
- Upside% — Per upside potenziale (solo retracement)
- Rating — Per rating (STRONG BUY > BUY > HOLD)

### Step 5: Applica filtri e mostra risultati

**IMPORTANTE — Struttura JSON diversa per lista:**

`top_picks` ha campi al top level:
- `ticker`, `name`, `description`, `rating`, `source`, `reason`
- `fundamentals.pe`, `fundamentals.fwd_pe`, `fundamentals.rev_growth`, `fundamentals.margins`, `fundamentals.roe`
- `pro[]`, `con[]`
- `algo_direction`, `algo_details`
- `next_earnings.date`, `next_earnings.days_away`, `next_earnings.consensus`, `next_earnings.note`

Tutte le altre liste (`dips`, `quality`, `growth`, `fallen`, `retracement`) hanno:
- Rating/descrizione/pro/con dentro `analysis`: `analysis.rating`, `analysis.description`, `analysis.pro[]`, `analysis.con[]`
- Fondamentali con nomi diversi: `trailing_pe`, `forward_pe`, `revenue_growth`, `profit_margins`, `roe`
- Campi extra: `clenow`, `wyckoff_phase`, `wyckoff_phase_score`, `defensive_ok`, `earnings_quality`, `fcf_yield`, `sector`, `industry`, `market_cap`, `link`
- Campi specifici: `drop_pct`/`stabilized`/`recovery_pct` (dips), `rsi`/`volume_warning` (fallen), `expected_growth` (growth), `target_price`/`upside_pct` (retracement), `peg`/`roic`/`volume_strength` (quality)

**Applicazione filtri (per liste non-top_picks):**
- Settore: filtra per `sector` (case-insensitive, match parziale)
- Clenow: filtra per `clenow >= soglia`
- Defensive: filtra per `defensive_ok == true`
- Wyckoff: filtra per `wyckoff_phase` che contiene "Accumulation"
- Ordinamento: ordina per il campo selezionato, decrescente

**Per top_picks:** applica solo filtro settore (se richiesto). Non hanno clenow, defensive_ok, wyckoff_phase.

**Formato card per titoli da `top_picks`:**
```
### [N]. [TICKER] — [name] | [rating]
[description — max 2-3 frasi]

| P/E Fwd | Rev Growth | Margini | ROE |
|---------|------------|---------|-----|
| [fundamentals.fwd_pe] | [fundamentals.rev_growth]% | [fundamentals.margins]% | [fundamentals.roe]% |

**Pro:** [pro, max 3] | **Contro:** [con, max 2]
**Algo:** [algo_direction] — [algo_details breve]
**Earnings:** [next_earnings.date] ([next_earnings.days_away]gg)
```

**Formato card per titoli da altre liste:**
```
### [N]. [TICKER] — [name] | [analysis.rating]
[analysis.description — max 2-3 frasi]

| P/E Fwd | Clenow | Wyckoff | [Campo specifico] |
|---------|--------|---------|-------------------|
| [forward_pe] | [clenow] | [wyckoff_phase] | [valore campo specifico] |

**Pro:** [analysis.pro, max 3] | **Contro:** [analysis.con, max 2]
```

Il campo specifico varia per lista:
- Dips: `Drop [drop_pct]% | Recovery [recovery_pct]% | Stab: [stabilized]`
- Quality: `PEG [peg] | ROIC [roic]%`
- Growth: `Growth attesa [expected_growth]x`
- Fallen Angels: `RSI [rsi] | Drop [drop_pct]%`
- Retracement: `Upside [upside_pct]% → $[target_price]`

Se i risultati sono piu' di 10, mostra i primi 10 e indica quanti altri ci sono:
"... e altri [N] titoli. Vuoi vedere il resto?"

### Step 6: Cross-referenza portfolio

Prova a leggere `portfolio_state.json` con Read.
Se esiste, per ogni titolo nei risultati controlla se il ticker e' presente in `equity_units`:
- Se si': aggiungi sotto la card: "**GIA' IN PORTFOLIO:** [equity_units] unita' @ EUR [equity_cost_basis]"

### Step 7: News per top risultati

Usa WebSearch per cercare notizie recenti sui primi 3 titoli mostrati:
- Query: "[TICKER] stock news catalyst"
- Per ogni titolo, mostra 1-2 notizie rilevanti sotto la card:
```
**News recenti:**
- [titolo notizia] — [fonte]
```
Se non trovi nulla di significativo per un titolo, salta.

### Step 8: Contesto mercato rapido

Mostra un riepilogo rapido del contesto:
```
## Contesto Mercato
Semaforo: [timing.verdict] ([timing.verdict_label])
Algo Flows: [algo_flows.direction] ($[algo_flows.net_flow_billions]B)
Oro: $[gold_check.gold_price] ([gold_check.deviation_pct]% da FV) — [gold_check.action]
```

### Step 9: Disclaimer
Concludi SEMPRE con:
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. Consulta un professionista prima di investire."

### Step 10: Per approfondire
```
Per approfondire un titolo specifico usa `/check TICKER`.
Per un'analisi personalizzata usa `/analisi`.
Per il report completo: stockpickers.app
```

## Output atteso
Lista filtrata e ordinata di opportunita' con card dettagliate, cross-referenza portfolio e news.
Tono: professionale ma accessibile. Mostra sempre il contesto mercato per aiutare il timing.

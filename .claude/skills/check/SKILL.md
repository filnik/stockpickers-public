# Skill: /check — Analisi Singolo Titolo

## Descrizione
Analisi dettagliata di un singolo ticker dalla base dati StockPickers.

## Trigger
L'utente chiede `/check TICKER` o informazioni su un titolo specifico.

## Argomenti
- `$ARGUMENTS`: il ticker da analizzare (es. NVDA, MU, LRCX). Accetta anche nome azienda (es. "nvidia").

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Per dati timing/mercato: prova `python3 scripts/market_status.py` via Bash come fonte dati alternativa.
Per dati completi del titolo: usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

### Step 2: Controlla freschezza
Leggi `generated`. Se > 48h, avvisa l'utente.

### Step 3: Cerca il ticker
Cerca `$ARGUMENTS` (case-insensitive) in tutte le liste del JSON:
- `top_picks`
- `dips`
- `quality`
- `growth`
- `fallen`
- `retracement`

Ogni lista ha oggetti con campo `ticker`. Cerca match esatto sul ticker.
Se l'utente ha passato un nome azienda, cerca nel campo `name`.

**IMPORTANTE — Struttura JSON diversa per lista:**

`top_picks` ha campi al top level:
- `ticker`, `name`, `description`, `rating`, `source`, `reason`
- `fundamentals.pe`, `fundamentals.fwd_pe`, `fundamentals.rev_growth`, `fundamentals.margins`, `fundamentals.roe`
- `pro[]`, `con[]`
- `algo_direction`, `algo_details`
- `next_earnings.date`, `next_earnings.days_away`, `next_earnings.consensus`, `next_earnings.note`

Tutte le altre liste (`dips`, `quality`, `growth`, `fallen`, `retracement`) hanno struttura diversa:
- Rating, descrizione, pro/con sono dentro `analysis`: `analysis.rating`, `analysis.description`, `analysis.verdict`, `analysis.pro[]`, `analysis.con[]`
- Fondamentali con nomi diversi: `trailing_pe` (non `pe`), `forward_pe` (non `fwd_pe`), `revenue_growth` (non `rev_growth`), `profit_margins` (non `margins`), `roe`
- Campi extra: `clenow`, `wyckoff_phase`, `wyckoff_phase_score`, `defensive_ok`, `earnings_quality`, `fcf_yield`, `sector`, `industry`, `market_cap`, `link`
- Campi specifici per lista (vedi Step 4a)

### Step 4a: Ticker TROVATO

Adatta il formato in base alla lista di provenienza.

**Se da `top_picks`:**
```
# CHECK: [TICKER] — [name]
**Rating:** [rating] | **Fonte:** [source]

## Tesi
[description]

## Fondamentali
| Metrica | Valore |
|---------|--------|
| P/E | [fundamentals.pe] |
| P/E Forward | [fundamentals.fwd_pe] |
| Revenue Growth | [fundamentals.rev_growth]% |
| Margini | [fundamentals.margins]% |
| ROE | [fundamentals.roe]% |

## Pro
[lista pro]

## Contro
[lista con]

## Algo Flows
**Direzione:** [algo_direction]
[algo_details]

## Prossimi Earnings
[next_earnings.date] — [next_earnings.days_away] giorni
Consensus: [next_earnings.consensus]
[next_earnings.note]
```

**Se da `dips`, `quality`, `growth`, `fallen`, `retracement`:**
```
# CHECK: [TICKER] — [name]
**Rating:** [analysis.rating] | **Settore:** [sector] — [industry]

## Analisi
[analysis.description]
[analysis.verdict se presente]

## Fondamentali
| Metrica | Valore |
|---------|--------|
| P/E | [trailing_pe] |
| P/E Forward | [forward_pe] |
| Revenue Growth | [revenue_growth]% |
| Margini | [profit_margins]% |
| ROE | [roe]% |
| Earnings Quality | [earnings_quality] |
| FCF Yield | [fcf_yield]% |
| D/E Ratio | [debt_equity]% |
| Current Ratio | [current_ratio] |
[se in quality:] | Volume Strength | [volume_strength] |
[se in quality:] | Volume Signals | [volume_signals] |

## Momentum & Tecnici
| Metrica | Valore |
|---------|--------|
| Clenow Score | [clenow] |
| Wyckoff Phase | [wyckoff_phase] |
| Filtro Difensivo | [defensive_ok ? "PASS" : "FAIL"] |
[se in dips:] | Dip dal massimo | [drop_pct]% |
[se in dips:] | Recovery | [recovery_pct]% |
[se in dips:] | Stabilizzato | [stabilized] |
[se in fallen:] | RSI(2) | [rsi] |
[se in fallen:] | Drop dal 52w high | [drop_pct]% |
[se in fallen:] | Volume Warning | [volume_warning] |
[se in growth:] | Expected Growth | [expected_growth]x |
[se in retracement:] | Target Price | $[target_price] |
[se in retracement:] | Upside | [upside_pct]% |

## Pro
[analysis.pro]

## Contro
[analysis.con]

## Prossimi Earnings
[next_earnings se presente]

## Link
- [Investing.com]([link])
```

### Sezioni comuni (sempre):
```
## Contesto Mercato
Semaforo: [timing.verdict] ([timing.verdict_label])
[1-2 frasi dal timing.summary]

Se `gold_check.should_sell == true` o `gold_check.status` non è NORMALE:
- Segnala lo stato dell'oro come contesto macro

Se un `trump_cycles[].step` è tra 4 e 6 (zona Peak Fear):
- Segnala il ciclo, lo step attuale, e l'impatto atteso come considerazione di timing

Se presenti `levels_to_watch[]` nel JSON:
- Mostra i livelli rilevanti per il settore del titolo
- Indica se il prezzo del titolo e' vicino a un livello chiave

## Livelli Chiave
| Livello | Valore | Significato |
|---------|--------|-------------|
[livelli rilevanti da levels_to_watch]

## Presente in
[lista delle categorie dove appare: top_picks, dips, quality, etc.]
Se il ticker appare in più liste, usa top_picks come fonte primaria (dati arricchiti manualmente).
Per le altre liste mostra solo "Presente anche in: [lista1], [lista2]" con il campo specifico più rilevante.
```

### Step 4b: Ticker NON TROVATO
```
Il titolo [TICKER] non e' attualmente nel radar di StockPickers (~80-100 titoli monitorati).

Il monitoraggio copre principalmente:
- Semiconduttori e tech US (NVDA, AMD, AVGO, MU, LRCX, etc.)
- Big Tech (AAPL, MSFT, GOOGL, AMZN, META)
- Titoli europei selezionati (defense, energy)
- Gold miners (NEM, GOLD, AEM)

**Titoli attualmente nel radar:**
[lista ticker da top_picks + primi 5 da ogni altra lista, senza duplicati]

Visita stockpickers.app per il report completo.
```

### Step 5: News e catalysts recenti
Usa WebSearch per cercare notizie recenti sul ticker:
- Query: "[TICKER] stock news catalyst earnings"
- Mostra i 2-3 catalysts piu' rilevanti trovati
- Se non trovi nulla di significativo, salta questa sezione

```
## News & Catalysts Recenti
[2-3 notizie/catalysts rilevanti con fonte]
```

### Step 6: Portfolio context
Controlla in ordine:
1. Prova `python3 scripts/portfolio_calc.py --status` via Bash
2. Se fallisce: prova a leggere `portfolio_state.json` con Read
3. Se nessuno dei due: prova `portfolio.json` (formato legacy)

Se l'utente ha il titolo in portafoglio, mostra:
```
## Contesto Portfolio
- **Posizione:** [units] units @ EUR [avg_price] (cost basis EUR [total_cost])
- **P&L:** EUR [gain/loss] ([pct]%)
- **% portafoglio:** [pct del totale]
```

**P&L con tasse (piu' preciso):**
Prova `python3 scripts/tax_calc.py --portfolio --prices '{"TICKER":PREZZO}'`
Se funziona, mostra anche P&L netto dopo tasse 26%.

### Step 6b: Algo Impact
Dalla sezione `timing.algo_flows.signals[]` del full_scan.json:
- Identifica il settore del titolo
- Mostra i 2-3 algoritmi piu' rilevanti per quel settore
- Se il titolo e' high-beta (semiconduttori, growth): spiega che Vol Control colpisce per primo
- Se il titolo e' in settore difensivo: spiega minore esposizione ai flussi meccanici

```
## Impatto Algo Flows
| Algoritmo | Flow | Direzione | Rilevanza per [SETTORE] |
[top 2-3 algo rilevanti]

Net flow: $[X]B [direzione] — [implicazione per il titolo]
```

### Step 6c: Trump Cycles Impact
Se ci sono `trump_cycles[]` attivi nel full_scan.json:
- Valuta l'esposizione settoriale del titolo ai cicli attivi
- Semiconduttori/tech: alta esposizione a tariffe US-Cina
- Defense: beneficiario di escalation
- Finance: sensibile a politica monetaria
- Energy: esposto a sanzioni

```
## Cicli Politici
[Se applicabile: nome ciclo, step attuale, impatto sul settore del titolo]
```

### Step 7: Disclaimer
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria."

### Step 8: Per approfondire
```
Per approfondire:
- `/analisi` per consigli personalizzati con profilo rischio
- `/algo` per dettaglio flussi algoritmici
- `/trump` per cicli politici completi
- `/oro` se il titolo e' correlato a gold/commodity
- `/bank TICKER` se e' una banca
- `/portfolio` per gestire il portafoglio
```

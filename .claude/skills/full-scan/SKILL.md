# Skill: /full-scan — Report Comprensivo Mercato + Opportunita'

## Descrizione
Report completo "e' il momento di comprare? se si', cosa?" che orchestra tutti gli script esistenti per produrre un'analisi a 360 gradi.

## Trigger
L'utente chiede `/full-scan`, "fammi un report completo", "come sta il mercato?", "cosa compro?", "dammi tutto", o combinazioni simili che richiedono una visione d'insieme di mercato + opportunita' + portfolio.

## Argomenti
- `$ARGUMENTS`: profilo rischio opzionale (conservativo/bilanciato/aggressivo). Default: bilanciato.

## Istruzioni

### Step 1: Fetch dati mercato
Esegui via Bash: `python3 scripts/market_status.py`
Cattura il JSON completo con tutte le sezioni (semaforo, crash_check, algo, gold, geopolitica, trump, outlook, levels).

Se fallisce → fallback: usa WebFetch per scaricare `https://stockpickers.app/full_scan.json` e analizza manualmente.

### Step 2: Fetch raccomandazioni titoli
Determina il profilo da `$ARGUMENTS` (default: bilanciato).
Esegui via Bash: `python3 scripts/stock_advisor.py --profile PROFILO --top 5`
Cattura le raccomandazioni per profilo.

Se fallisce → fallback: leggi full_scan.json (da Step 1 o WebFetch) e seleziona manualmente i migliori titoli.

### Step 3: Fetch portfolio (opzionale)
Esegui via Bash: `python3 scripts/portfolio_calc.py --status`
Se il file portfolio_state.json non esiste → ignora silenziosamente, non mostrare errore.
Se esiste → cattura holdings, P&L, allocazione.

### Step 4: Compila report
Usa i dati raccolti per costruire il report nelle seguenti sezioni:

```
# Full Scan — [DATA]
_Dati aggiornati al [timestamp da generated]_

---

## 1. Semaforo Mercato
[VERDE/GIALLO/ROSSO] — [verdict_label]
[summary]
[Se GIALLO/ROSSO: mostra risk layer attivo e impatto su allocazione]

## 2. Crash Check (8 indicatori)

| Indicatore | Valore | Status |
|------------|--------|--------|
[Per ogni indicatore in crash_check.indicators]

**Indicatori attivi:** [total] su 8

## 3. Algo Flows

**Net flow:** $[net_flow_billions]B — [direction]
**Cascade risk:** [cascade_risk]

| Algoritmo | Direzione | Flow ($B) | Confidence |
|-----------|-----------|-----------|------------|
[Per ogni segnale in algo_flows.signals, max 5-6 piu' rilevanti]

## 4. Top Opportunita' — Profilo [PROFILO]

[Per ogni titolo raccomandato da stock_advisor:]
### [N]. [TICKER] — [NAME] ([RATING])
- **Clenow:** [score] | **Source:** [lista scanner]
- **P/E:** [trailing] → [forward] | **Rev Growth:** [%]
- **Pro:** [lista pro]
- **Con:** [lista con]
- [Se in portfolio: "Gia' in portfolio: [units] @ EUR [avg_price]"]

## 5. Portfolio Status
[Solo se Step 3 ha ritornato dati]

| Ticker | Unita' | Costo Medio | P&L |
|--------|--------|-------------|-----|
[Per ogni holding]

**Valore investito:** EUR [total_invested]
**Realized gains:** EUR [total_realized_gains]

## 6. Gold Check

| Metrica | Valore |
|---------|--------|
| Prezzo oro | $[gold_price] |
| Fair Value | $[fair_value] |
| Deviazione | [deviation_pct]% |
| Status | [status] |
| Allocazione suggerita | [allocation_pct]% |
| Azione | [action] |

## 7. Geopolitica + Trump Cycles

**Geopolitica:** [summary]
[Per ogni conflitto: nome, fase, impatto]

**Trump Cycles attivi:**
[Per ogni ciclo: nome, step X/Y, prossimo step, timing, impatto]

## 8. Outlook

**Direzione:** [direction]
[summary]

| Scenario | Probabilita' | Descrizione |
|----------|-------------|-------------|
[Per ogni scenario]

**Action items:**
[Lista action_items]

## 9. Livelli da Monitorare

| Livello | Valore | Significato |
|---------|--------|-------------|
[Per ogni level_to_watch]

## 10. Azioni Suggerite

[Sintesi operativa basata su TUTTO il report:]
- Semaforo [COLORE] → [implicazione per sizing]
- Algo flows [DIREZIONE] → [implicazione per timing]
- Top pick: [TICKER] come prima scelta per profilo [PROFILO]
- Gold: [azione suggerita]
- [Se portfolio esiste: suggerimenti rebalance]
```

### Step 5: Disclaimer
Concludi SEMPRE con:
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. Consulta un professionista prima di investire."

## Output atteso
Report lungo e strutturato con tutte le 10 sezioni. Dati tabellari dove possibile. Tono professionale ma accessibile. Il report deve dare una risposta chiara: si'/no comprare, e se si' cosa.

# Skill: /portfolio — Gestione Portfolio

## Descrizione
Gestione completa del portafoglio personale: stato holdings, registrazione acquisti/vendite, rebalancing, storico transazioni e setup iniziale.

## Trigger
L'utente chiede `/portfolio`, `/portfolio buy`, `/portfolio sell`, `/portfolio gold`, `/portfolio rebalance`, `/portfolio history`, `/portfolio setup`, `/portfolio validate`, oppure domande sulla gestione del proprio portafoglio.

## Argomenti
- `$ARGUMENTS`: sotto-comando opzionale. Se vuoto, mostra lo status. Sotto-comandi supportati:
  - `buy TICKER IMPORTO` — registra un acquisto
  - `sell TICKER SHARES` — registra una vendita
  - `gold buy UNITS PRICE` / `gold sell UNITS PRICE` — transazioni oro
  - `rebalance` — confronta allocazione vs target
  - `history` — storico transazioni
  - `setup` — setup interattivo profilo
  - `validate` — verifica coerenza JSON

## Istruzioni

### Step 1: Scarica i dati
Usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

Se il fetch fallisce, informa l'utente che i dati di mercato non sono disponibili. Continua comunque con le operazioni di portfolio che non richiedono prezzi live.

### Step 2: Controlla freschezza dati
Leggi il campo `generated` nel JSON. Se la data e' piu' vecchia di 48 ore:
- Avvisa: "I dati di mercato risalgono a [data]. I prezzi potrebbero non essere aggiornati."
- Continua comunque.

### Step 3: Identifica il sotto-comando
Analizza `$ARGUMENTS` per determinare quale operazione eseguire:
- Vuoto o `status` → vai a **Step 4: Status**
- `buy TICKER IMPORTO` → vai a **Step 5: Buy**
- `sell TICKER SHARES` → vai a **Step 6: Sell**
- `gold buy UNITS PRICE` / `gold sell UNITS PRICE` → vai a **Step 7: Gold**
- `rebalance` → vai a **Step 8: Rebalance**
- `history` → vai a **Step 9: History**
- `setup` → vai a **Step 10: Setup**
- `validate` → vai a **Step 11: Validate**

---

### Step 4: Status (default)

Mostra lo stato completo del portafoglio.

**Con Python (piu' preciso):**
Prova a eseguire via Bash: `python3 scripts/portfolio_calc.py --status`
Se il comando fallisce → fallback manuale:
1. Leggi `portfolio_state.json` con Read
2. Se non esiste → suggerisci di eseguire `/portfolio setup`
3. Estrai holdings (equity_units, equity_cost_basis, gold_units, gold_cost_basis, tickers)
4. Per i prezzi: cerca ogni ticker nel full_scan.json (campo `price` nelle liste dips/quality/growth/fallen/retracement) oppure usa WebSearch "[TICKER] stock price" per i ticker non trovati
5. Calcola P&L per posizione e totale

**Formato output:**
```
# Portfolio Status
_Aggiornato: [data]_

## Holdings

| Ticker | Unita' | Costo Medio | Prezzo Attuale | P&L | P&L % |
|--------|--------|-------------|----------------|-----|-------|
[per ogni posizione equity]
| GLD | [gold_units] | [gold_cost_basis] | [prezzo attuale] | [P&L] | [P&L %] |

**Valore totale:** EUR [totale]
**P&L totale:** EUR [p&l] ([p&l %])

## Allocazione

| Asset Class | Attuale | Target | Delta |
|-------------|---------|--------|-------|
| Equity | [%] | [target da profilo] | [+/- differenza] |
| Oro | [%] | [target da gold_check.allocation_pct] | [+/- differenza] |
| Cash | [%] | [resto] | [+/- differenza] |
```

**Se tasse abilitate nel portfolio_state.json:**

**Con Python (piu' preciso):**
Prova a eseguire via Bash: `python3 scripts/tax_calc.py --portfolio --prices JSON`
(dove JSON e' un dizionario ticker:prezzo)
Se il comando fallisce → fallback manuale: calcola P&L netto applicando 26% sulle plusvalenze.

Mostra sezione aggiuntiva:
```
## P&L Netto (tasse 26% IT)

| Ticker | P&L Lordo | Tasse | P&L Netto |
|--------|-----------|-------|-----------|
[per ogni posizione con P&L positivo]

**P&L netto totale:** EUR [netto]
```

---

### Step 5: Buy

Registra un acquisto nel portafoglio.

1. Estrai TICKER e IMPORTO da `$ARGUMENTS` (es. `/portfolio buy NVDA 500`)
2. Se mancano parametri, chiedi con AskUserQuestion:
   - Ticker: "Quale titolo vuoi acquistare? (es. NVDA)"
   - Importo: "Quanto vuoi investire in EUR? (es. 500)"
3. Determina il prezzo unitario:
   - Cerca il ticker nel full_scan.json (campo `price`)
   - Se non trovato, usa WebSearch "[TICKER] stock price"
   - Chiedi conferma: "Prezzo attuale [TICKER]: $[prezzo]. Confermi l'acquisto di ~[unita'] unita' a $[prezzo] per EUR [importo]? (si/no)"
4. **Con Python (piu' preciso):**
   Prova a eseguire via Bash: `python3 scripts/portfolio_calc.py --buy TICKER UNITS PRICE`
   Se il comando fallisce → fallback manuale:
   - Leggi `portfolio_state.json` con Read
   - Aggiungi/aggiorna la posizione (equity_units, equity_cost_basis)
   - Aggiungi entry nella history
   - Scrivi il file aggiornato
5. Conferma: "Acquisto registrato: [UNITS] [TICKER] a $[PRICE] (EUR [IMPORTO])"

---

### Step 6: Sell

Registra una vendita dal portafoglio.

1. Estrai TICKER e SHARES da `$ARGUMENTS` (es. `/portfolio sell NVDA 5`)
2. Se mancano parametri, chiedi con AskUserQuestion
3. Verifica che il ticker sia nel portfolio e che le unita' siano sufficienti
4. **Con Python (piu' preciso):**
   Prova a eseguire via Bash: `python3 scripts/portfolio_calc.py --sell TICKER UNITS PRICE`
   Se il comando fallisce → fallback manuale:
   - Leggi `portfolio_state.json` con Read
   - Riduci le unita', mantieni il cost basis
   - Se unita' = 0, rimuovi la posizione
   - Aggiungi entry nella history con P&L realizzato
   - Scrivi il file aggiornato
5. Mostra:
```
Vendita registrata: [UNITS] [TICKER] a $[PRICE]
P&L realizzato: EUR [P&L] ([P&L %])
[se tasse:] Tasse stimate: EUR [26% del P&L positivo]
```

---

### Step 7: Gold

Registra transazioni oro (GLD/ETC oro).

1. Estrai operazione (buy/sell), UNITS e PRICE da `$ARGUMENTS`
2. Se mancano parametri, chiedi con AskUserQuestion
3. **Con Python (piu' preciso):**
   Prova a eseguire via Bash: `python3 scripts/portfolio_calc.py --gold-buy UNITS PRICE` (o `--gold-sell`)
   Se il comando fallisce → fallback manuale:
   - Leggi `portfolio_state.json` con Read
   - Aggiorna gold_units e gold_cost_basis
   - Aggiungi entry nella history
   - Scrivi il file aggiornato
4. Contestualizza con `timing.gold_check`:
   - Mostra deviazione da Fair Value
   - Se buy: "Nota: oro attualmente a [deviation_pct]% dal Fair Value. Allocazione suggerita: [allocation_pct]%"
   - Se sell sopra +40% FV: "Buon timing: oro sopravvalutato rispetto al Fair Value"

---

### Step 8: Rebalance

Confronta allocazione attuale vs target per il profilo di rischio.

1. Leggi `portfolio_state.json` per il profilo rischio
2. Se non presente, chiedi con AskUserQuestion:
   - "Qual e' il tuo profilo rischio? (conservativo / bilanciato / aggressivo)"

**Target allocazione per profilo:**

| Profilo | Equity | Oro | Cash |
|---------|--------|-----|------|
| Conservativo | 70% | 20% | 10% |
| Bilanciato | 80% | 15% | 5% |
| Aggressivo | 90% | 10% | 0% |

Nota: la % oro viene sovrascritta da `timing.gold_check.allocation_pct` se disponibile (allocazione dinamica basata su deviazione da Fair Value).

3. **Con Python (piu' preciso):**
   Prova a eseguire via Bash: `python3 scripts/rebalance_calc.py --profile PROFILO --prices JSON`
   (dove JSON e' un dizionario ticker:prezzo)
   Se il comando fallisce → fallback manuale:
   - Calcola valore attuale di ogni asset class
   - Confronta con target
   - Genera azioni suggerite

4. Mostra:
```
## Rebalancing — Profilo [PROFILO]

| Asset Class | Attuale | Target | Delta | Azione |
|-------------|---------|--------|-------|--------|
| Equity | [%] | [target%] | [+/-] | [Aumenta/Riduci di EUR X] |
| Oro | [%] | [target%] | [+/-] | [Aumenta/Riduci di EUR X] |
| Cash | [%] | [target%] | [+/-] | — |

### Azioni Suggerite
[lista ordinata di operazioni per ribilanciare]
- Se equity sotto-pesata: suggerisci titoli dal full_scan.json coerenti con il profilo
- Se oro sotto-pesato: suggerisci acquisto GLD con sizing
- Se oro sopra-pesato: suggerisci riduzione graduale
```

---

### Step 9: History

Mostra lo storico delle transazioni.

1. Leggi `portfolio_state.json` con Read
2. Estrai il campo `history` (array di transazioni)
3. Mostra in ordine cronologico inverso (piu' recenti prima):

```
## Storico Transazioni

| Data | Tipo | Ticker | Unita' | Prezzo | Importo | P&L |
|------|------|--------|--------|--------|---------|-----|
[per ogni transazione nella history]
```

---

### Step 10: Setup

Setup interattivo del profilo e preferenze.

Chiedi in sequenza con AskUserQuestion:

1. **Profilo rischio:**
   "Qual e' il tuo profilo rischio?"
   - Conservativo: cerco stabilita' e protezione del capitale
   - Bilanciato: mix crescita e sicurezza
   - Aggressivo: massima crescita, accetto volatilita' alta

2. **Strategia:**
   "Quale strategia preferisci?"
   - Quality: titoli solidi con fondamentali eccellenti
   - Dips: comprare cali su titoli di qualita'
   - Growth: massima crescita, tech/AI/semiconduttori
   - Tutto: mostrami le migliori opportunita' senza filtro

3. **Budget mensile:**
   "Qual e' il tuo budget mensile in EUR? (es. 500, 1000)"

4. **Valuta:**
   "Quale valuta usi? (EUR/USD)" — default EUR

5. **Tasse:**
   "Vuoi abilitare il calcolo tasse Italia (26% su plusvalenze)? (si/no)"

6. Crea o aggiorna `portfolio_state.json`:
```json
{
  "risk_profile": "[risposta 1]",
  "strategy": "[risposta 2]",
  "monthly_budget": [risposta 3],
  "currency": "[risposta 4]",
  "taxes_enabled": [true/false],
  "tax_rate": 0.26,
  "equity_units": {},
  "equity_cost_basis": {},
  "gold_units": 0,
  "gold_cost_basis": 0,
  "tickers": [],
  "history": [],
  "created": "[ISO timestamp]",
  "updated": "[ISO timestamp]"
}
```

7. Conferma: "Portfolio configurato! Usa `/portfolio buy` per iniziare ad aggiungere posizioni."

---

### Step 11: Validate

Verifica la coerenza del file portfolio_state.json.

1. Leggi `portfolio_state.json` con Read
2. Se non esiste → "File portfolio_state.json non trovato. Usa `/portfolio setup` per crearlo."
3. Controlla:
   - JSON valido (parsing corretto)
   - Campi obbligatori presenti (risk_profile, strategy, monthly_budget, equity_units, gold_units, history)
   - equity_units e equity_cost_basis hanno le stesse chiavi
   - Nessuna unita' negativa
   - tickers[] corrisponde alle chiavi di equity_units
   - History entries hanno campi obbligatori (date, type, ticker, units, price)
   - Totale unita' nella history corrisponde a unita' attuali
4. Mostra report:
```
## Validazione Portfolio

[OK] JSON valido
[OK/ERRORE] Campi obbligatori: [dettaglio]
[OK/ERRORE] Coerenza equity: [dettaglio]
[OK/ERRORE] Coerenza history: [dettaglio]
[OK/ERRORE] Valori non negativi: [dettaglio]

[se errori:] Suggerimenti per correggere: [lista]
```

---

### Step 12: Disclaimer
Concludi SEMPRE con:
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. Consulta un professionista prima di investire."

## Output atteso
Report strutturato con dati tabellari, P&L calcolati e azioni suggerite.
Tono: professionale ma accessibile. Conferma sempre le operazioni prima di modificare il file.

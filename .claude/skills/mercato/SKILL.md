# Skill: /mercato — Stato Mercato Rapido

## Descrizione
Panoramica rapida dello stato del mercato: semaforo, rischi, algoritmi, oro, geopolitica, outlook.

## Trigger
L'utente chiede `/mercato`, lo stato del mercato, se e' il momento di comprare, o situazione macro.

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Prova prima lo script Python per dati gia' strutturati:

`python3 scripts/market_status.py` via Bash

Se funziona: hai gia' tutti i dati (semaforo, crash_check, algo_flows, gold, geopolitica, trump_cycles, outlook, levels_to_watch) in JSON strutturato. Vai direttamente al Step 3.

Per una singola sezione: `python3 scripts/market_status.py --section [semaforo|crash|algo|gold|geopolitica|trump|outlook|levels]`

Se fallisce: fallback WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

### Step 2: Controlla freschezza
Se hai usato Python, il campo `freshness_warning` nell'output indica se i dati sono vecchi.
Se hai usato WebFetch, leggi `generated`. Se > 48h, avvisa l'utente che i dati potrebbero essere datati.

### Step 3: Semaforo principale
```
# Mercato: [VERDICT_EMOJI] [verdict] — [verdict_label]
_Aggiornato: [generated]_

[summary]
```

Emoji: VERDE = verifica verde, GIALLO = attenzione gialla, ROSSO = stop rosso

### Step 4: Crash Check — Indicatori di rischio

```
## Indicatori di Rischio

| Indicatore | Stato | Valore |
|------------|-------|--------|
[per ogni indicators in crash_check.indicators:]
| [name] | [emoji colore] | [value] |
```

Colori emoji: VERDE = ok, GIALLO = attenzione, ROSSO = pericolo

### Step 5: Algo Flows

```
## Flussi Algoritmici: [direction] ($[net_flow_billions]B netti)

| Algoritmo | Direzione | Flow ($B) | Confidence | Dettaglio |
|-----------|-----------|-----------|------------|-----------|
[per ogni signal in algo_flows.signals, ordinati per abs(flow) decrescente:]
| [algo] | [direction] | [flow] | [confidence] | [detail breve] |

**Rischio cascata:** [cascade_risk]

Se `cascade_risk` è "alto" o "molto alto":
- Spiega: "ATTENZIONE: rischio cascata elevato. Un calo del 3-5% potrebbe innescare vendite automatiche a catena (Vol Control → CTA → Risk Parity → Margin Calls), amplificando il movimento ben oltre i fondamentali."
- Evidenzia quali algoritmi pro-ciclici sono in direzione SELL
```

Se presente `algo_explainer`, aggiungilo come sezione espandibile:
```
### Come interagiscono gli algoritmi
[algo_explainer - formattato come testo, non HTML]
```

### Step 6: Oro

```
## Oro (GLD)
- Prezzo: $[gold_price]
- Fair Value: $[fair_value]
- Deviazione: [deviation_pct]%
- Status: [status]
- Azione: [action]
- Allocazione suggerita: [allocation_pct]%
```

### Step 7: Geopolitica

```
## Rischi Geopolitici

[summary geopolitica]

[per ogni conflict:]
### [emoji colore] [name]
[status]
**Fase:** [phase]
**Impatto mercato:** [market_impact]
```

### Step 8: Cicli Attivi (Trump Cycles)

Per ogni ciclo in `trump_cycles`:
```
### [name] ([type]) — Step [step]/[total_steps]
**Prossimo step:** [next_step]
**Timing:** [timing]
**Impatto:** [impact]

**Previsioni:**
[per ogni prediction:]
- **[actor]**: [action] (prob. [probability], timing: [timing]) → [market_impact]

**Dove siamo nel pattern:**
- Se step 1-3: "Fase di escalation — cautela, possibile ulteriore ribasso"
- Se step 4-5: "Zona Peak Fear — storicamente il miglior momento per comprare"
- Se step 6-7: "Fase di recupero — il peggio dovrebbe essere passato"
- Se step 8-10: "Fase di normalizzazione — consolidamento in corso"

Per approfondire il pattern a 10 step: vedi `references/gold-trump-context.md`
```

### Step 9: Outlook

Se presente il campo `outlook`:
```
## Outlook

**Direzione:** [direction]
[summary]

| Scenario | Probabilita' | Descrizione |
|----------|-------------|-------------|
[per ogni scenario:]
| [name] | [probability] | [description] |

**Azioni consigliate:**
[lista action_items]
```

### Step 10: Livelli da monitorare

Se presente `levels_to_watch`:
```
## Livelli da Monitorare

| Livello | Valore | Significato |
|---------|--------|-------------|
[per ogni level:]
| [level] | [value] | [significance] |
```

### Step 11: Disclaimer
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria."

### Step 12: Per approfondire
```
Per approfondire:
- [Oro: metodologia e allocazione](https://stockpickers.app/oro.html)
- [Cicli Politici Trump](https://stockpickers.app/trump-cycles.html)
- [Come funzionano gli scanner](https://stockpickers.app/metodologia.html)
- [Approccio operativo e backtest](https://stockpickers.app/strategia)
```

## Output atteso
Report conciso (max 2-3 minuti di lettura) con tutte le sezioni sopra.
Tono: professionale ma accessibile. No gergo eccessivo.

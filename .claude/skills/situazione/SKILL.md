# Skill: /situazione -- Analisi Geopolitica 360

## Descrizione
Panoramica completa della situazione geopolitica globale e del suo impatto sui mercati finanziari. Integra dati dello scanner StockPickers con ricerche in tempo reale su 7 categorie di rischio.

## Trigger
L'utente usa `/situazione`, o chiede informazioni sulla situazione geopolitica, rischi globali, cosa succede nel mondo, contesto macro, o rischi per il mercato.

## Argomenti
- `$ARGUMENTS`: non utilizzato. L'analisi e' sempre a 360 gradi.

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Per dati geopolitica: prova `python3 scripts/market_status.py --section geopolitica` via Bash come fonte dati alternativa.
Per dati completi: usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

Se il fetch fallisce, informa l'utente che i dati non sono disponibili ma continua con le ricerche web.

### Step 2: Controlla freschezza
Leggi `generated`. Se > 48h, avvisa l'utente:
- "I dati dello scanner risalgono a [data]. Le ricerche web forniscono aggiornamenti piu' recenti."
- Continua con l'analisi.

### Step 3: Ricerche web parallele

Esegui ricerche WebSearch in parallelo per le 7 categorie di rischio geopolitico. Usa l'anno corrente nelle query.

1. **Conflitti militari**: "military conflicts war updates latest"
2. **Guerre commerciali**: "US China trade war tariffs sanctions latest"
3. **Energia e commodity**: "oil energy commodity prices supply disruption latest"
4. **Banche centrali**: "Federal Reserve ECB central bank interest rate policy latest"
5. **Supply chain e semiconduttori**: "semiconductor supply chain disruption chip shortage latest"
6. **Rischio politico**: "political risk elections government instability latest"
7. **Stress mercato**: "financial market stress VIX credit spread bond yield latest"

Per ogni ricerca, estrai i 2-3 sviluppi piu' rilevanti per i mercati finanziari.

### Step 4: Classificazione per categoria

Per ogni categoria, assegna:

- **Status**: QUIET / MONITORING / ACTIVE / CRITICAL
  - QUIET: nessun sviluppo significativo, rischio trascurabile
  - MONITORING: sviluppi in corso che meritano attenzione
  - ACTIVE: situazione che sta impattando i mercati
  - CRITICAL: crisi in corso con impatto severo sui mercati

- **Severita'**: da 1 a 5
  - 1 = trascurabile, nessun impatto sui mercati
  - 2 = minore, impatto limitato a settori specifici
  - 3 = moderato, impatto su piu' settori
  - 4 = significativo, impatto su indici principali
  - 5 = crisi, rischio sistemico

- **Trend**: IMPROVING / STABLE / DETERIORATING
  - Basato sugli sviluppi delle ultime 2-4 settimane

- **Impatto settoriale**: quali settori sono piu' colpiti

### Step 5: Integrazione dati scanner

Integra le informazioni dalle ricerche web con i dati dal full_scan.json:

a. **Conflitti tracciati** (`timing.geopolitica.conflicts[]`):
   - Per ogni conflict: `name`, `status`, `phase`, `market_impact`, `color`
   - Confronta con quanto trovato nelle ricerche web
   - Se ci sono discrepanze, segnala che i dati scanner potrebbero essere datati

b. **Cicli politici** (`timing.trump_cycles[]`):
   - Per ogni ciclo: `name`, `type`, `step`, `total_steps`, `next_step`, `timing`, `impact`
   - Integra con gli aggiornamenti trovati nelle ricerche

c. **Indicatori di stress mercato** (`timing.crash_check`):
   - `total` indicatori attivi
   - Per ogni indicator: `name`, `value`, `color`
   - Confronta con i dati di stress trovati nelle ricerche (VIX, credit spread, etc.)

d. **Sentiment risk-off** (`timing.gold_check`):
   - `gold_price`, `fair_value`, `deviation_pct`, `status`
   - Oro sopra fair value = mercato in modalita' risk-off
   - Integra con dati commodity dalle ricerche

### Step 6: Tabella riassuntiva

```
# Situazione Geopolitica -- Analisi 360
_Aggiornato: [data odierna] | Dati scanner: [generated]_

## Quadro d'Insieme

| Categoria | Status | Severita' | Trend | Dettaglio |
|-----------|--------|-----------|-------|-----------|
| Conflitti militari | [STATUS] | [1-5]/5 | [TREND] | [1 frase] |
| Guerre commerciali | [STATUS] | [1-5]/5 | [TREND] | [1 frase] |
| Energia/Commodity | [STATUS] | [1-5]/5 | [TREND] | [1 frase] |
| Banche centrali | [STATUS] | [1-5]/5 | [TREND] | [1 frase] |
| Supply chain/Chip | [STATUS] | [1-5]/5 | [TREND] | [1 frase] |
| Rischio politico | [STATUS] | [1-5]/5 | [TREND] | [1 frase] |
| Stress mercato | [STATUS] | [1-5]/5 | [TREND] | [1 frase] |

**Rischio complessivo:** [BASSO / MODERATO / ELEVATO / CRITICO]
```

Calcolo rischio complessivo:
- BASSO: nessuna categoria ACTIVE o CRITICAL, somma severita' < 14
- MODERATO: max 1 categoria ACTIVE, somma severita' 14-21
- ELEVATO: 2+ categorie ACTIVE o 1 CRITICAL, somma severita' 22-28
- CRITICO: 2+ categorie CRITICAL, somma severita' > 28

### Step 7: Dettaglio per categoria

Per ogni categoria con status MONITORING o superiore, fornisci un paragrafo di dettaglio:

```
## [Categoria]: [STATUS]

**Severita': [X]/5 | Trend: [TREND]**

[2-4 frasi che spiegano la situazione corrente, gli sviluppi recenti, e il potenziale impatto sui mercati]

**Settori impattati:** [lista settori con direzione impatto: positivo/negativo]

[Se ci sono dati dal full_scan.json che confermano/contraddicono:]
**Dati scanner:** [integrazione con crash_check, geopolitica, trump_cycles]
```

Per categorie QUIET, un singolo riga e' sufficiente:
- "[Categoria]: QUIET -- Nessun sviluppo significativo rilevato."

### Step 8: Cicli politici attivi

Se `timing.trump_cycles[]` non e' vuoto:

```
## Cicli Politici Attivi

[Per ogni ciclo:]
### [name] ([type])
- **Step:** [step]/[total_steps]
- **Prossimo step:** [next_step]
- **Timing:** [timing]
- **Impatto:** [impact]
- **Interpretazione:** [basata su step nel pattern -- vedi Step 1-3/4-5/6-7/8-10 da CLAUDE.md]
```

### Step 9: Impatto portfolio

Prova a leggere `portfolio.json` nella root del progetto (`/Users/filippo/Documents/projects/investing-public/portfolio.json`).

Se esiste:
```
## Impatto sul Portfolio

[Per ogni holding:]
- **[TICKER]**: [rischio complessivo: BASSO/MEDIO/ALTO] -- [spiegazione basata sulle categorie di rischio rilevanti]

**Posizioni piu' esposte:** [top 2-3 con motivazione]

**Hedge suggeriti:**
[Max 3 suggerimenti concreti basati sulla situazione:]
- Se rischio geopolitico alto: considerare GLD, TLT, o ridurre esposizione settori colpiti
- Se stress mercato alto: ridurre sizing complessivo, privilegiare quality con bassa volatilita'
- Se conflitti attivi: attenzione a titoli con esposizione geografica diretta
```

Se non esiste, salta questa sezione.

### Step 10: Action items

```
## Cosa Fare nelle Prossime 1-2 Settimane

[Max 5 punti concreti e azionabili:]

1. [Azione prioritaria basata sul rischio piu' elevato]
2. [Azione di hedging se necessaria]
3. [Monitorare: evento specifico con data se nota]
4. [Sizing: mantenere/ridurre/incrementare esposizione]
5. [Evento catalyst da tenere d'occhio]
```

Logica:
- Se rischio complessivo BASSO: "Operativita' normale. Nessun rischio sistemico rilevante."
- Se rischio MODERATO: "Mantenere sizing normale ma definire stop loss. Monitorare [evento specifico]."
- Se rischio ELEVATO: "Ridurre sizing al 50-75%. Evitare titoli ad alta esposizione geopolitica. Incrementare hedge."
- Se rischio CRITICO: "Sizing minimo. Privilegiare liquidita'. Non aprire nuove posizioni aggressive."

### Step 11: Outlook 30 giorni

```
## Outlook 30 Giorni

**Scenario base** (probabilita' [X]%):
[2-3 frasi sullo scenario piu' probabile, integrando outlook dal full_scan.json se presente]

**Scenario rischio** (probabilita' [Y]%):
[2-3 frasi sullo scenario peggiore realistico]

**Catalysts chiave:**
- [Data/evento 1]: [impatto atteso]
- [Data/evento 2]: [impatto atteso]
- [Data/evento 3]: [impatto atteso]
```

Se `outlook` e' presente nel full_scan.json, integra `outlook.direction`, `outlook.summary`, `outlook.scenarios[]`, e `outlook.action_items[]` nella formulazione.

### Step 12: Risorse

```
## Per approfondire
- [Report completo mercato](https://stockpickers.app)
- [Cicli Trump: pattern e timing](https://stockpickers.app/trump-cycles.html)
- [Oro: modelli e allocazione](https://stockpickers.app/oro.html)
- [Metodologia scanner](https://stockpickers.app/metodologia.html)
```

### Step 13: Disclaimer
"Questa analisi e' generata automaticamente combinando dati pubblici e ricerche web. Le valutazioni di rischio sono soggettive e basate su informazioni disponibili al momento della generazione. Non costituisce consulenza finanziaria. Consulta un professionista prima di prendere decisioni di investimento."

## Output atteso
Report completo con:
1. Tabella riassuntiva 7 categorie con status/severita'/trend
2. Dettaglio per ogni categoria attiva
3. Cicli politici attivi con interpretazione
4. Se portfolio presente: esposizione e hedge suggeriti
5. Action items concreti (max 5)
6. Outlook 30 giorni con scenario base e rischio
7. Disclaimer

Tono: professionale, equilibrato, non allarmista. Distinguere tra rischi reali e rumore mediatico. Non usare emoji. Citare le fonti quando possibile.

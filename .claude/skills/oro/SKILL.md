# Skill: /oro — Advisor Oro Dedicato

## Descrizione
Analisi completa dell'oro come asset di portafoglio: prezzo vs fair value, allocazione dinamica, mining stocks, superciclo secolare e pullback playbook.

## Trigger
L'utente chiede `/oro`, informazioni sull'oro, gold, GLD, allocazione oro, fair value oro, o domande su gold miners.

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Per dati gold/timing: prova `python3 scripts/market_status.py --section gold` via Bash come fonte dati alternativa per gold_check strutturato.
Per dati completi: usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

Se il fetch fallisce, informa l'utente che i dati non sono disponibili e suggerisci di visitare stockpickers.app.

### Step 2: Controlla freschezza dati
Leggi il campo `generated` nel JSON. Se la data e' piu' vecchia di 48 ore:
- Avvisa: "I dati risalgono a [data]. Potrebbero non riflettere la situazione attuale."
- Continua comunque.

### Step 3: Estrai gold_check
Dal JSON scaricato, estrai `timing.gold_check` che contiene:
- `gold_price`: prezzo oro attuale dal sistema
- `fair_value`: fair value blended (50% Stoeferle Shadow + 50% M2/Gold Ratio)
- `deviation_pct`: deviazione percentuale dal FV
- `status`: stato (NORMALE, SOPRAVVALUTATO, SOTTOVALUTATO, BOLLA)
- `allocation_pct`: allocazione % suggerita
- `should_sell`: booleano
- `action`: azione suggerita (MANTIENI, COMPRA, RIDUCI, VENDI)

### Step 4: Knowledge base oro
Usa WebFetch per scaricare `https://stockpickers.app/oro.html`.
Prompt: "Estrai il contenuto principale della pagina sull'oro: modelli fair value, bande di allocazione, supercicli, mining stocks, pullback playbook. Restituisci il testo completo senza riassumere."

Questo fornisce contesto approfondito su:
- 7 modelli di fair value e il composite blended
- Supercicli storici e posizione attuale
- Mining stocks: quando GDX vs GLD
- Correlazioni con dollaro, tassi, inflazione

### Step 5: Contesto rapido da reference
Leggi `references/gold-trump-context.md` con Read per i 7 modelli FV, le bande allocazione e i principi chiave.

### Step 6: Prezzo aggiornato
Usa WebSearch con query "gold price today USD" per ottenere il prezzo spot piu' recente.
Confronta con `gold_check.gold_price` dal JSON — usa il piu' recente dei due.

### Step 7: Report principale

```
# Oro — Analisi Completa
_Aggiornato: [generated]_

## Prezzo vs Fair Value

| Metrica | Valore |
|---------|--------|
| Prezzo spot | $[prezzo piu' recente] |
| Fair Value blended | $[fair_value] |
| Deviazione | [deviation_pct]% |
| Status | [status] |
| Floor strutturale (AISC x 1.3) | ~$2,210 |

[Interpretazione: se positiva = oro sopravvalutato rispetto al FV. Se negativa = sottovalutato.]

## Dettaglio Fair Value — 7 Modelli

| # | Modello | Fair Value | Affidabilita' |
|---|---------|-----------|---------------|
| 1 | Gromen Gold-to-Debt (20% coverage) | $7,091 | Alta |
| 2 | TIPS/Real Yield | <$3,000 | Bassa (rotta dal 2022) |
| 3 | M2/Gold Ratio (target 5.0) | $4,488 | Media |
| 4 | Stoeferle Shadow Price (25% M0) | ~$5,166 | Alta |
| 5 | DXY Correlation | Neutro | Media |
| 6 | AISC Floor | $2,210 (floor) | Alta |
| 7 | Central Bank Reserves | Rialzista strutturale | Alta |

**Composite usato dal sistema:** 50% Stoeferle (~$5,166) + 50% M2/Gold ($4,488) = ~$4,827
```

### Step 8: Allocazione dinamica

```
## Allocazione Suggerita

**Deviazione attuale dal FV:** [deviation_pct]%
**Banda attuale:** [identifica la banda corretta dalla tabella sotto]
**Allocazione suggerita:** [allocation_pct]%
**Azione:** [action]

| Deviazione da FV | Allocazione | Azione |
|-------------------|-----------|--------|
| < -20% | 15% max | Accumula aggressivamente |
| -20% a +40% | 5-15% scalato | DCA normale |
| +40% a +60% | 5% minimo | Riduci gradualmente |
| > +60% | 0% | Vendi |

[Spiega il razionale in base alla deviazione attuale. Es: "Con una deviazione del +25% dal FV, l'oro e' nella banda di DCA normale. L'allocazione suggerita e' del 10%, con acquisti graduali mensili."]
```

### Step 9: Contesto portfolio

Prova a leggere `portfolio_state.json` con Read.

Se esiste e ha `gold_units > 0`:
```
## Il Tuo Oro

| Metrica | Valore |
|---------|--------|
| Unita' GLD | [gold_units] |
| Costo medio | $[gold_cost_basis] |
| Valore attuale | $[gold_units * prezzo attuale] |
| P&L | $[p&l] ([p&l %]) |

**% oro nel portafoglio:** [gold_value / total_portfolio_value * 100]%
**Target allocazione:** [allocation_pct]%
**Delta:** [differenza tra attuale e target]

[Se sotto-pesato:] Suggerimento: considera di aumentare l'esposizione oro di EUR [importo] per raggiungere il target del [allocation_pct]%.
[Se sopra-pesato:] Suggerimento: considera di ridurre l'esposizione oro. Sei sopra il target di [delta] punti percentuali.
[Se in linea:] Allocazione in linea con il target. Nessuna azione richiesta.
```

Se non esiste o gold_units = 0:
- "Non hai posizioni in oro nel portfolio. Usa `/portfolio gold buy UNITS PRICE` per registrare un acquisto."

### Step 10: Mining Stocks — GDX vs GLD

```
## Mining Stocks: Quando GDX, Quando GLD

La scelta dipende dalla fase dell'oro e dalla valutazione:

| Scenario | Strumento | Logica |
|----------|-----------|--------|
| Oro sottovalutato (dev < -20%) | GLD | Meno rischio operativo, esposizione diretta |
| Oro in bull confermato, RSI<70 | GDX satellite (max 5%) | Leva operativa sui margini minerari |
| Oro sopravvalutato (dev > +40%) | Ne' GLD ne' GDX | Ridurre esposizione |
| Correzione >10% | GLD in DCA | Accumulo graduale, no mining in volatilita' |

[Basandosi sulla deviazione attuale, suggerisci quale strumento:]

**Situazione attuale** (dev [deviation_pct]%):
[Se dev < -20%:] "Oro sottovalutato. GLD come posizione core. Evita GDX fino a conferma del trend."
[Se -20% < dev < +40%:] "Oro in fascia DCA. GLD come core (85-100% dell'allocazione oro). GDX accettabile come satellite (max 5% del portafoglio totale) se il trend e' forte e RSI<70."
[Se dev > +40%:] "Oro sopravvalutato. Riduci gradualmente. Evita sia GLD che GDX per nuovi acquisti."
```

### Step 11: Superciclo secolare

```
## Superciclo Oro

L'oro e' in un superciclo secolare rialzista iniziato nel 2018. Le fasi tipiche di un superciclo durano 15-20 anni:

| Fase | Periodo | Caratteristiche |
|------|---------|-----------------|
| Accumulazione | 2018-2020 | Banche centrali iniziano acquisti massicci |
| Breakout | 2020-2023 | Superamento $2,000, consolidamento |
| Accelerazione | 2023-presente | Rally verso nuovi massimi, FOMO istituzionale |
| Mania (futura) | TBD | Blow-off top, deviazione >+80% da FV |

**Posizione attuale:** Fase di accelerazione. Le banche centrali emergenti stanno chiudendo il gap con le economie sviluppate (7% vs 60% di riserve in oro). Offerta anelastica (zero discovery >50M oz dal 2010, lag mine-to-production 20.8 anni).

**Fattori strutturali rialzisti:**
- De-dollarizzazione: USD nelle riserve globali da 72% (2001) a 56.9% (2025)
- Banche centrali: 1,000+ tonnellate/anno di acquisti dal 2022
- Debito US: Gold-to-Debt ratio implica FV >$7,000
- Supply crunch: nessuna mega-discovery da oltre un decennio
```

### Step 12: Pullback Playbook

```
## Pullback Playbook

Se l'oro corregge >10%, segui questo schema DCA a incrementi del 25% dell'allocazione target:

| Livello Prezzo | Azione | % Budget Allocato |
|----------------|--------|-------------------|
| > $5,500 | NO BUY — attendi correzione | 0% |
| $5,000 - $5,500 | HOLD — osserva, no acquisti | 0% |
| $4,500 - $5,000 | Primo ingresso 25% | 25% |
| $4,000 - $4,500 | Secondo ingresso 25% | 50% |
| $3,500 - $4,000 | Terzo ingresso 25% | 75% |
| < $3,500 | Quarto ingresso 25% | 100% |

**Principio:** Non cercare di indovinare il bottom. Distribuisci gli acquisti su piu' livelli. Il floor strutturale (AISC x 1.3 = ~$2,210) fornisce un supporto di lungo termine.

[Se il prezzo attuale e' in correzione (>10% dal massimo recente):] "ATTENZIONE: l'oro e' attualmente in correzione. Valuta un primo ingresso secondo lo schema sopra."
[Se il prezzo e' vicino ai massimi:] "L'oro e' vicino ai massimi. Non inseguire. Attendi una correzione >10% per iniziare il DCA."
```

### Step 13: Contesto geopolitico e cicli

Se ci sono `trump_cycles` attivi nel JSON con impatto sull'oro:
```
## Impatto Cicli Attivi sull'Oro

[Per ogni ciclo rilevante:]
**[name]** — Step [step]/[total_steps]
[Se step 3-5:] "Fase di massima paura. L'oro tipicamente sale +2-8% come flight-to-safety. Momento favorevole per l'oro ma NON per inseguire i massimi."
[Se step 6-8:] "Fase di recupero equity. L'oro potrebbe ritracciare come safe-haven unwinding. Normale, non vendere in panico."

L'oro inverte il 62% delle volte entro 10gg dal bottom dei semiconduttori — utile per timing incrociato.
```

Se ci sono conflitti geopolitici attivi con colore "red":
- Nota l'impatto tipico: "Conflitti attivi supportano l'oro nel breve termine. Petrolio +5-15%, Oro +2-8% storicamente."

### Step 14: Disclaimer
Concludi SEMPRE con:
```
---
**Disclaimer:** Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. L'oro e' un asset volatile nel breve termine. Consulta un professionista prima di investire.

**Per approfondire:**
- [Oro: modelli fair value, supercicli, allocazione](https://stockpickers.app/oro.html)
- [Strategia e backtest](https://stockpickers.app/strategia)
```

## Output atteso
Report completo sull'oro con: prezzo vs fair value, allocazione suggerita, contesto portfolio, mining stocks, superciclo e pullback playbook.
Tono: professionale ma accessibile. Basato interamente sui dati del JSON e sul knowledge base di stockpickers.app.

# StockPickers Advisor

Il tuo advisor di investimento personale, powered by [Claude Code](https://claude.com/claude-code) e [StockPickers](https://stockpickers.app).

## Cosa fa

Trasforma Claude in un advisor che analizza mercato e opportunita' usando i dati di stockpickers.app, con 12 comandi specializzati per ogni aspetto dell'investimento.

## Setup

### Prerequisiti
- [Claude Code](https://claude.com/claude-code) installato

### Installazione

```bash
# clona il repo e entra nella directory
cd stockpickers-advisor
```

Apri Claude Code nella directory:
```bash
claude
```

Prova subito:
```
/mercato
```

### Portfolio personale (opzionale)

Crea `portfolio.json` per ricevere consigli contestualizzati:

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

**Campi:**
- `holdings` — I tuoi titoli, quantita' e prezzo medio di acquisto
- `monthly_budget` — Quanto investi al mese (EUR o USD)
- `risk_profile` — `conservative`, `balanced`, o `aggressive`
- `strategy` — `quality`, `dip`, `growth`, o `all`

## Comandi

### Analisi e advisory

| Comando | Descrizione |
|---------|-------------|
| `/analisi` | Advisor interattivo completo |
| `/check TICKER` | Analisi singolo titolo |
| `/full-scan` | Report comprensivo 360 gradi |
| `/opportunita` | Explorer scanner con filtri avanzati |

### Mercato e rischi

| Comando | Descrizione |
|---------|-------------|
| `/mercato` | Stato mercato rapido |
| `/algo` | Interprete flussi algoritmici |
| `/situazione` | Analisi geopolitica 360 |
| `/trump` | Tracker cicli politici |

### Settoriali

| Comando | Descrizione |
|---------|-------------|
| `/oro` | Advisor oro dedicato |
| `/bank [TICKER]` | Analisi settore bancario |

### Portfolio

| Comando | Descrizione |
|---------|-------------|
| `/portfolio` | Gestione portfolio personale |
| `/watchlist` | Gestione watchlist personale |

---

### `/analisi` — Advisor interattivo

Ti chiede profilo di rischio (conservativo/bilanciato/aggressivo) e strategia preferita (quality/dips/growth/tutto), poi genera raccomandazioni personalizzate filtrando ~80-100 titoli del radar. Include semaforo mercato, contesto portfolio se disponibile, gold check e rischi geopolitici.

```
/analisi
```

### `/check TICKER` — Analisi singolo titolo

Analisi completa di un titolo presente nel database StockPickers: fondamentali, metriche tecniche (Clenow, Wyckoff), impatto algoritmico, prossimi earnings, e contesto portfolio. Accetta ticker o nome azienda.

```
/check NVDA
/check "Eli Lilly"
```

### `/full-scan` — Report comprensivo

Il report piu' completo: orchestra tutti gli strumenti per una visione 360 gradi in 10 sezioni. Semaforo, crash check, algo flows, opportunita' filtrate, portfolio, gold, geopolitica, outlook e action items. Accetta profilo rischio opzionale (default: bilanciato).

```
/full-scan
/full-scan aggressivo
```

### `/opportunita` — Explorer scanner

Esplorazione interattiva di tutte le opportunita' nel radar (~80-100 ticker). Filtra per tipo scanner (dips/quality/growth/fallen/retracement/top_picks), settore, soglia Clenow, filtro defensive, fase Wyckoff, e ordinamento personalizzato.

```
/opportunita
```

### `/mercato` — Stato mercato rapido

Panoramica veloce dello stato del mercato: semaforo (verde/giallo/rosso), 8 indicatori di rischio, flussi algoritmici netti, gold check, geopolitica, cicli Trump e outlook 30 giorni. Opzionalmente mostra una sola sezione.

```
/mercato
/mercato --section algo
```

### `/algo` — Flussi algoritmici

Analisi dettagliata dei 12 algoritmi istituzionali che modellano ~85% del volume di mercato. Mostra direzione, flusso in $B/giorno, rischio cascade, e impatto settoriale. Opzionalmente filtra per impatto su un ticker specifico.

```
/algo
/algo NVDA
```

### `/situazione` — Analisi geopolitica 360

Mappa completa dei rischi geopolitici su 7 categorie: conflitti militari, guerre commerciali, energia, banche centrali, supply chain, rischio politico e stress di mercato. Per ogni rischio mostra severita', trend, e action items. Include outlook 30 giorni.

```
/situazione
```

### `/trump` — Cicli politici

Traccia i cicli negoziali di Trump su un pattern a 10 step (minaccia retorica -> escalation -> peak fear -> de-escalation -> deal -> rally). Mostra lo step corrente, predictions con probabilita', impatto settoriale e posizionamento oro come hedge.

```
/trump
```

### `/oro` — Advisor oro dedicato

Analisi completa sull'oro: fair value blended (Stoeferle Shadow + M2/Gold Ratio), bande di allocazione dinamiche, confronto GDX vs GLD, posizionamento nel superciclo secolare, e playbook DCA per i pullback.

```
/oro
```

### `/bank [TICKER]` — Analisi settore bancario

Framework specializzato per banche con metriche specifiche: ROTCE, CET1, P/TBV, Efficiency Ratio, NIM, NPL. Include valutazione Gordon Growth Model, red flags check e confronto peer group. Senza ticker mostra overview del settore.

```
/bank JPM
/bank JPM GS MS
/bank settore
```

### `/portfolio` — Gestione portfolio

Gestione completa del portfolio: stato attuale con P&L, registrazione acquisti/vendite, posizioni oro, ribilanciamento vs allocazione target per profilo, storico transazioni e setup iniziale.

```
/portfolio
/portfolio buy NVDA 5 120.50
/portfolio sell NVDA 2 150.00
/portfolio rebalance
/portfolio history
/portfolio setup
```

### `/watchlist` — Watchlist personale

Gestione della watchlist con aggiunta/rimozione ticker, note personali, e cross-reference automatico con i dati dello scanner per verificare se i titoli monitorati sono entrati in uno degli scanner attivi.

```
/watchlist
/watchlist add TSLA "aspetto pullback a 200"
/watchlist remove TSLA
/watchlist check
```

## Da dove vengono i dati

I dati sono generati da scanner proprietari che analizzano ~80-100 titoli e vengono pubblicati su [stockpickers.app](https://stockpickers.app). Include:

- **8 indicatori di rischio** (VIX, CAPE, Buffett, credit spread, oil, gold, crash detection)
- **12 modelli di flusso algoritmico** (~85% del volume di mercato)
- **Scoring momentum** (Clenow: trend strength x linearita')
- **Filtri quality** (salute finanziaria, PEG, ROIC)
- **Analisi Wyckoff** (accumulazione/distribuzione istituzionale)
- **Cicli geopolitici e politici** con step tracking

Approfondisci la metodologia su [stockpickers.app/metodologia](https://stockpickers.app/metodologia.html).

## Disclaimer

Questo strumento e' a scopo **puramente informativo e didattico**. NON costituisce consulenza finanziaria, raccomandazione di investimento, o sollecitazione all'acquisto/vendita di strumenti finanziari. I risultati passati non garantiscono rendimenti futuri. Ogni decisione di investimento e' responsabilita' esclusiva dell'utente. Consulta un consulente finanziario autorizzato prima di investire.

## Link

- [StockPickers](https://stockpickers.app) — Report completo
- [Strategia](https://stockpickers.app/strategia) — Approccio operativo
- [Metodologia](https://stockpickers.app/metodologia.html) — Come funzionano gli scanner
- [Oro](https://stockpickers.app/oro.html) — Modelli fair value, supercicli, allocazione
- [Cicli Trump](https://stockpickers.app/trump-cycles.html) — Pattern negoziali e timing

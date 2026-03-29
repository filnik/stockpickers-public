# Skill: /algo -- Interprete Flussi Algoritmici

## Descrizione
Analisi dettagliata dei flussi algoritmici istituzionali. Mostra direzione, entita' e rischio cascata dei 12 principali tipi di algoritmi che modellano ~85% del volume di mercato.

## Trigger
L'utente usa `/algo`, o chiede informazioni su flussi algoritmici, algo flows, Vol Control, CTA, Risk Parity, gamma exposure, o pressione meccanica di mercato.

## Argomenti
- `$ARGUMENTS`: opzionale. Un ticker (es. NVDA) per analisi dell'impatto settoriale specifico, oppure vuoto per panoramica generale.

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Per dati algo flows: prova `python3 scripts/market_status.py --section algo` via Bash come fonte dati alternativa.
Per dati completi e knowledge base HTML: usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

Se il fetch fallisce, informa l'utente che i dati non sono disponibili e suggerisci di visitare stockpickers.app.

### Step 2: Controlla freschezza
Leggi `generated`. Se > 48h, avvisa l'utente:
- "I dati risalgono a [data]. I flussi algoritmici cambiano rapidamente; questi valori potrebbero non riflettere la situazione attuale."
- Continua comunque con l'analisi.

### Step 3: Scarica knowledge base algoritmi
Usa WebFetch per scaricare `https://stockpickers.app/algoritmi.html`.
Prompt: "Estrai tutto il contenuto testuale della pagina, incluse le descrizioni dei 12 tipi di algoritmi, le soglie, le interazioni e i meccanismi di cascata. Restituisci il contenuto completo senza riassumere."

Usa questa knowledge base per arricchire le spiegazioni nei passi successivi.

### Step 4: Tabella principale dei flussi

Estrai `timing.algo_flows` dal JSON. Presenta i flussi in formato tabellare.

```
# Flussi Algoritmici: [direction] ($[net_flow_billions]B netti)
_Aggiornato: [generated]_

| Algoritmo | Direzione | Flow ($B) | Confidenza | Dettaglio |
|-----------|-----------|-----------|------------|-----------|
[per ogni signal in algo_flows.signals, ordinati per abs(flow) decrescente:]
| [algo] | [direction con colore] | [flow] | [confidence] | [detail breve] |
```

Colori per direzione:
- BUY: indica con testo "(rialzista)"
- SELL: indica con testo "(ribassista)"
- NEUTRAL: indica con testo "(neutrale)"

### Step 5: Net flow e cascade risk

```
## Riepilogo

**Net flow totale:** $[net_flow_billions]B — [direction]
**Rischio cascata:** [cascade_risk]
```

Se `cascade_risk` e' alto o molto alto:
- Spiega la catena di cascata: "ATTENZIONE: rischio cascata elevato. Un calo del 3-5% potrebbe innescare vendite automatiche a catena."
- Dettaglia la sequenza: Vol Control (ribilancia per primo, riduce esposizione equity) -> CTA (i trend-follower invertono le posizioni) -> Risk Parity (riduce equity se volatilita' sale) -> Margin Calls (vendite forzate su posizioni a leva)
- Indica quali algoritmi pro-ciclici sono attualmente in direzione SELL
- Stima l'entita': "La pressione meccanica combinata potrebbe amplificare un calo di X% in un calo di 2-3X%"

Se `cascade_risk` e' basso:
- "Rischio cascata contenuto. I principali algoritmi pro-ciclici non sono in configurazione pericolosa."

### Step 6: Spiegazione interazioni (algo_explainer)

Se `timing.algo_explainer` e' presente nel JSON:
```
## Come interagiscono gli algoritmi
[contenuto di algo_explainer — rimuovi tutti i tag HTML (<p>, <br>, <strong>, etc.) e formatta come testo pulito con markdown]
```

Se `algo_explainer` non e' presente, usa la knowledge base scaricata da algoritmi.html per fornire un breve paragrafo sulle interazioni principali attive in base ai segnali correnti.

### Step 7: Analisi ticker specifico (se $ARGUMENTS presente)

Se l'utente ha specificato un ticker:

a. Cerca il ticker nel full_scan.json in tutte le liste: `top_picks`, `dips`, `quality`, `growth`, `fallen`, `retracement`

b. Se trovato, estrai il settore (`sector`) e l'industria (`industry`) del titolo

c. Analisi impatto settoriale:
```
## Impatto su [TICKER] ([sector] — [industry])

[Spiega come i flussi correnti impattano questo settore specifico:]
```

Logica di impatto settoriale:
- **CTA/Momentum**: favoriscono settori con trend forte (Clenow alto). Se il ticker ha Clenow > 100 e CTA e' BUY, il flusso e' favorevole. Se CTA e' SELL, i titoli con trend forte subiscono vendite meccaniche.
- **Vol Control**: colpisce per primi i titoli high-beta. Se il settore e' Technology/Semiconductors, l'esposizione e' maggiore. Settori difensivi (Utilities, Healthcare, Consumer Staples) sono meno colpiti.
- **Gamma/0DTE**: impattano maggiormente titoli ad alta capitalizzazione con forte mercato opzioni (NVDA, AAPL, TSLA, META, AMZN, GOOGL, SPY, QQQ).
- **Risk Parity**: riduce equity in blocco quando la volatilita' sale, ma pesa di piu' su settori con correlazione alta al mercato.
- **Buybacks**: favoriscono titoli con programmi attivi di riacquisto, tipicamente big tech e financials.
- **HFT**: neutrale settorialmente, ma amplifica movimenti intraday su titoli liquidi.

d. Se il titolo ha dati Wyckoff (`wyckoff_phase`), collega:
- Accumulation + flussi BUY = segnale forte positivo
- Distribution + flussi SELL = segnale forte negativo

e. Se il ticker NON e' trovato nel JSON:
- "Il titolo [TICKER] non e' nel radar di StockPickers. L'analisi settoriale e' generica."
- Fornisci comunque l'impatto settoriale se il settore e' identificabile dal ticker.

### Step 8: Contesto portfolio

Prova a leggere `portfolio.json` nella root del progetto (`/Users/filippo/Documents/projects/investing-public/portfolio.json`).

Se esiste:
```
## Impatto sul Portfolio

[Per ogni holding nel portfolio:]
- **[TICKER]** ([settore se noto]): [livello esposizione ai flussi: ALTA/MEDIA/BASSA] — [spiegazione breve]
```

Logica:
- Esposizione ALTA: titoli tech/growth in portafoglio quando Vol Control + CTA sono SELL
- Esposizione MEDIA: titoli ciclici con flussi misti
- Esposizione BASSA: titoli difensivi o oro (GLD) che beneficiano dei flussi risk-off

Se non esiste, salta questa sezione.

### Step 9: Implicazioni operative

```
## Implicazioni Operative

[Scegli il messaggio appropriato:]
```

Logica:
- **Net flow positivo E cascade_risk basso**: "Vento in poppa per nuove posizioni. I flussi algoritmici supportano il mercato. Entry ideale su titoli con momentum forte (Clenow > 100)."
- **Net flow positivo MA cascade_risk elevato**: "Flussi positivi ma fragili. La configurazione potrebbe invertirsi rapidamente. Sizing normale ma con stop definiti."
- **Net flow negativo E cascade_risk basso**: "Pressione moderata al ribasso. Non e' panico meccanico, ma i flussi non aiutano. Sizing ridotto consigliato."
- **Net flow negativo E cascade_risk alto**: "CAUTELA: pressione meccanica al ribasso attiva. Evitare nuove posizioni aggressive. Se si entra, sizing ridotto al 50% e solo su titoli quality con Wyckoff in Accumulation."

Timing sempre presente:
- "Evitare entry nei 5 minuti prima e dopo le 14:30 CET (dati macro US)"
- "Evitare entry tra 21:50 e 22:00 CET (MOC closing — pump/dump da rebalancing)"
- "Finestra entry ideale: 15:45-16:00 CET (post-apertura NYSE, spread normalizzati)"

### Step 10: Risorse

```
## Per approfondire
- [Algoritmi: guida completa](https://stockpickers.app/algoritmi.html)
- [Metodologia scanner](https://stockpickers.app/metodologia.html)
- [Report completo mercato](https://stockpickers.app)
```

### Step 11: Disclaimer
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. I flussi algoritmici cambiano in tempo reale; i valori mostrati sono un'istantanea. Consulta un professionista prima di investire."

## Output atteso
Report strutturato con:
1. Tabella flussi ordinata per entita' (abs flow decrescente)
2. Net flow totale e analisi rischio cascata
3. Spiegazione interazioni algoritmi
4. Se ticker specificato: impatto settoriale specifico
5. Se portfolio presente: esposizione posizioni
6. Implicazioni operative con timing
7. Disclaimer

Tono: professionale ma accessibile. Non usare emoji. Spiegare i termini tecnici quando necessario.

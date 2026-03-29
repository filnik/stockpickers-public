# Skill: /bank -- Analisi Settore Bancario

## Descrizione
Analisi approfondita di singole banche, confronto tra peer, o panoramica del settore bancario con metriche specifiche (CET1, ROTCE, P/TBV, Efficiency Ratio) e valutazione tramite Gordon Growth Model.

## Trigger
L'utente usa `/bank`, `/bank JPM`, o chiede informazioni su una banca specifica, il settore bancario, o un confronto tra banche.

## Argomenti
- `$ARGUMENTS`: una o piu' delle seguenti opzioni:
  - Ticker singolo (es. `JPM`): analisi approfondita della singola banca
  - Ticker multipli (es. `JPM GS MS`): confronto tra banche
  - `settore`: panoramica completa del settore con confronto IB vs Commercial
  - Se vuoto: mostra panoramica settore come default

## Istruzioni

### Step 1: Determina modalita' di analisi

Interpreta `$ARGUMENTS`:
- Se contiene un ticker singolo -> modalita' **analisi singola**
- Se contiene piu' ticker separati da spazio -> modalita' **confronto**
- Se contiene "settore", "panoramica", "overview", o e' vuoto -> modalita' **panoramica settore**

Peer group di riferimento:
- **US**: GS, MS, JPM, BAC, C, WFC
- **EUR**: UCG.MI, ISP.MI, BNP.PA, SAN.MC, BBVA.MC, DBK.DE, GLE.PA

### Step 2: Scarica i dati scanner

Usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

Cerca i ticker bancari in tutte le liste: `top_picks`, `dips`, `quality`, `growth`, `fallen`, `retracement`.

Per ogni ticker bancario trovato, estrai i dati disponibili:
- Se in `top_picks`: `rating`, `description`, `fundamentals`, `pro[]`, `con[]`, `algo_direction`
- Se in altre liste: `trailing_pe`, `forward_pe`, `revenue_growth`, `profit_margins`, `roe`, `clenow`, `wyckoff_phase`, `defensive_ok`, `analysis.rating`, `analysis.description`, `analysis.pro[]`, `analysis.con[]`

### Step 3: Scarica framework analisi bancario

Usa WebFetch per scaricare `https://stockpickers.app/banche.html`.
Prompt: "Estrai tutto il contenuto testuale della pagina, incluse le metriche chiave per analisi bancaria, le soglie di valutazione, il peer group, le red flags, e i criteri di valutazione. Restituisci il contenuto completo senza riassumere."

Usa questo framework per guidare l'analisi nei passi successivi.

### Step 4: Ricerca dati aggiornati

Per ogni banca da analizzare, esegui WebSearch:
- Query: "[TICKER] bank CET1 ratio ROTCE NII efficiency ratio latest quarterly results"
- Estrai le metriche chiave piu' recenti disponibili
- Nota la data dei dati trovati (es. Q4 2025, Q1 2026)

Se in modalita' panoramica settore, cerca anche:
- "banking sector outlook interest rates NII 2026"
- "bank stress test CCAR results latest"

### Step 5: Metriche chiave per ogni banca

Per ogni banca analizzata, presenta le metriche in formato tabellare:

```
# [TICKER] -- [Nome completo]
_[Tipo: Investment Bank / Commercial Bank / Universal Bank]_

## Metriche Chiave

| Metrica | Valore | Giudizio |
|---------|--------|----------|
| ROTCE | [XX]% | [VERDE/GIALLO/ROSSO] |
| CET1 Ratio | [XX]% | [VERDE/GIALLO/ROSSO] |
| P/TBV | [X.Xx] | [VERDE/GIALLO/ROSSO] |
| Efficiency Ratio | [XX]% | [VERDE/GIALLO/ROSSO] |
| NIM | [X.X]% | [VERDE/GIALLO/ROSSO] |
| NPL Ratio | [X.X]% | [VERDE/GIALLO/ROSSO] |
| P/E Forward | [XX.X] | [contesto] |
| Dividend Yield | [X.X]% | [contesto] |
```

Soglie per giudizio:

**ROTCE (Return on Tangible Common Equity):**
- VERDE: > 15% (generazione di valore eccellente)
- GIALLO: 10-15% (adeguato)
- ROSSO: < 10% (insufficiente, non copre il costo del capitale)

**CET1 Ratio (Common Equity Tier 1):**
- VERDE: > 13% (patrimonializzazione solida, buffer ampio)
- GIALLO: 10-13% (adeguato, margine limitato)
- ROSSO: < 10% (rischio regolamentare, possibile taglio dividendo)

**Efficiency Ratio (costi/ricavi):**
- VERDE: < 60% (operativita' efficiente)
- GIALLO: 60-70% (margine di miglioramento)
- ROSSO: > 70% (struttura costi pesante)

**P/TBV (Price to Tangible Book Value):**
- VERDE: < 1.2x (potenzialmente sottovalutata)
- GIALLO: 1.2-2.0x (valutazione equa)
- ROSSO: > 2.0x (premio elevato, giustificato solo con ROTCE eccezionale)

**NIM (Net Interest Margin) -- solo per banche commerciali:**
- VERDE: > 3.0% (forte potere di pricing)
- GIALLO: 2.0-3.0% (nella media)
- ROSSO: < 2.0% (compressione margini)

**NPL Ratio (Non-Performing Loans):**
- VERDE: < 1.0% (qualita' credito eccellente)
- GIALLO: 1.0-3.0% (nella media, monitorare trend)
- ROSSO: > 3.0% (deterioramento qualita' credito)

Se alcuni dati non sono disponibili, indicalo con "n.d." e nota che il giudizio e' parziale.

### Step 6: Verdetto per banca

Assegna un verdetto basato sulle metriche:

- **FORTE**: 4+ metriche VERDI, nessuna ROSSA. Banca eccellente sotto tutti i punti di vista.
- **SOLIDA**: 3+ metriche VERDI, max 1 ROSSA. Buona banca con qualche area di attenzione.
- **OPPORTUNITA'**: P/TBV basso (< 1.0x) + ROTCE in miglioramento. Sottovalutata dal mercato, potenziale upside se il trend continua.
- **WATCH**: 2+ metriche GIALLE. Banca nella media, non ci sono catalysts evidenti.
- **EVITARE**: 2+ metriche ROSSE. Problemi strutturali, rischio di deterioramento.

```
**Verdetto: [FORTE / SOLIDA / OPPORTUNITA' / WATCH / EVITARE]**
[1-2 frasi di motivazione]
```

### Step 7: Valutazione Gordon Growth Model

Per ogni banca, calcola il fair P/TBV con il Gordon Growth Model adattato alle banche:

```
## Valutazione (Gordon Growth Model)

Fair P/TBV = (ROTCE - g) / (CoE - g)

Parametri:
- ROTCE: [valore usato]%
- g (crescita sostenibile): 3%
- CoE (costo del capitale): 11%

Fair P/TBV = ([ROTCE]% - 3%) / (11% - 3%) = [risultato]x

P/TBV attuale: [valore]x
[Se attuale < fair: "Sottovalutata del [X]% rispetto al fair value"]
[Se attuale > fair: "Sopravvalutata del [X]% rispetto al fair value"]
[Se attuale ~ fair (entro 10%): "In linea con il fair value"]
```

Nota: se ROTCE < CoE (11%), il fair P/TBV e' < 1.0x, il che significa che la banca distrugge valore.

### Step 8: Red flags check

Verifica la presenza di red flags tipiche del settore bancario:

```
## Red Flags Check

[Per ogni red flag, indica se presente o assente:]
- CET1 in calo per 2+ trimestri consecutivi: [SI/NO/n.d.]
- NPL ratio in aumento: [SI/NO/n.d.]
- Costo del rischio in forte aumento: [SI/NO/n.d.]
- Dividend payout > 60% con CET1 < 12%: [SI/NO/n.d.]
- Revenue dipendente da trading > 40% (IB): [SI/NO/n.d.]
- Esposizione concentrata a singolo settore/paese: [SI/NO/n.d.]
- Management instabile (CEO change recente): [SI/NO/n.d.]
- Azioni legali/regolamentari pendenti significative: [SI/NO/n.d.]

[Se 3+ red flags presenti: "ATTENZIONE: molteplici segnali di rischio rilevati."]
[Se 0-1 red flags: "Nessuna red flag critica rilevata."]
```

### Step 9: Checklist buy/avoid

```
## Checklist

**Motivi per COMPRARE:**
[Lista basata su metriche positive, valutazione, catalysts]

**Motivi per EVITARE:**
[Lista basata su metriche negative, red flags, rischi]
```

### Step 10: Confronto IB vs Commercial (solo in modalita' panoramica settore)

Se in modalita' panoramica:

```
## Investment Banks vs Commercial Banks

### Investment Banks (GS, MS)
- Ricavi piu' volatili (dipendenza da trading e M&A)
- ROTCE tendenzialmente piu' alto in anni buoni
- Efficiency ratio storicamente piu' alto
- Meno sensibili ai tassi di interesse
- Risk: ciclicita' dei mercati dei capitali

### Commercial Banks (JPM, BAC, C, WFC)
- Ricavi piu' stabili (NII come base)
- Beneficiano di tassi alti (NIM in espansione)
- Efficiency ratio migliore (economia di scala)
- Risk: qualita' del credito in ciclo recessivo

### Banche Europee (UCG.MI, ISP.MI, BNP.PA, etc.)
- P/TBV storicamente piu' bassi (sconto strutturale)
- CET1 generalmente elevati (regolamentazione stringente)
- Dividendi piu' generosi (payout elevati)
- Risk: crescita economica EU, esposizione immobiliare

[Tabella confronto sintetica top metriche per peer group]
```

### Step 11: Dati dallo scanner (se disponibili)

Se i ticker bancari sono presenti nel full_scan.json:

```
## Dati Scanner StockPickers

[Per ogni banca trovata nello scanner:]
### [TICKER] -- presente in: [lista categorie]
- **Rating scanner:** [rating]
- **Clenow Score:** [clenow]
- **Wyckoff Phase:** [wyckoff_phase]
- **Note:** [analysis.description breve]
```

Integra questi dati con l'analisi fondamentale delle metriche bancarie.

### Step 12: Contesto portfolio

Prova a leggere `portfolio.json` nella root del progetto (`/Users/filippo/Documents/projects/investing-public/portfolio.json`).

Se esiste e contiene titoli bancari:
```
## Contesto Portfolio

[Per ogni banca in portafoglio:]
- **[TICKER]**: [shares] azioni a media $[avg_price]
  - P&L stimato: [calcolo basato su prezzo corrente se disponibile]
  - [Suggerimento: mantenere/accumulare/ridurre basato su verdetto]
```

Se non esiste, salta questa sezione.

### Step 13: Prossimi catalysts

```
## Prossimi Catalysts

- **Earnings bancari:** [date trimestrali prossime -- le grandi banche US riportano tipicamente nella seconda/terza settimana di gennaio, aprile, luglio, ottobre]
- **CCAR/Stress Test:** [risultati attesi fine giugno -- impatto su buyback e dividendi]
- **Decisioni Fed/BCE:** [date prossime riunioni -- impatto su NIM e NII]
- **Regolamentazione:** [Basel III endgame, eventuali sviluppi]
```

Usa WebSearch se necessario per trovare date specifiche.

### Step 14: Risorse

```
## Per approfondire
- [Analisi bancaria: framework](https://stockpickers.app/banche.html)
- [Report completo mercato](https://stockpickers.app)
- [Metodologia scanner](https://stockpickers.app/metodologia.html)
```

### Step 15: Disclaimer
"Questa analisi e' generata automaticamente combinando dati pubblici, risultati trimestrali e ricerche web. Le metriche bancarie possono variare tra le fonti. Le valutazioni Gordon Growth Model sono semplificazioni e non sostituiscono un'analisi completa. Non costituisce consulenza finanziaria. Consulta un professionista prima di investire."

## Output atteso

**Modalita' analisi singola:**
Report dettagliato con metriche, verdetto, valutazione Gordon Growth, red flags, checklist, catalysts.

**Modalita' confronto:**
Tabella comparativa delle metriche per tutti i ticker richiesti, verdetto per ciascuno, valutazione relativa.

**Modalita' panoramica settore:**
Confronto IB vs Commercial vs europee, tabella riassuntiva peer group, top pick del settore.

In tutti i casi: dati scanner se disponibili, contesto portfolio se presente, disclaimer.

Tono: professionale, data-driven. Non usare emoji. Indicare sempre la data dei dati utilizzati.

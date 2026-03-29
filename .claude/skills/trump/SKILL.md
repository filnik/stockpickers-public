# Skill: /trump -- Tracker Cicli Politici

## Descrizione
Analisi dettagliata dei cicli politici di Trump (tariffe, dazi, negoziazioni) con interpretazione del pattern a 10 step, previsioni e impatto sui mercati.

## Trigger
L'utente usa `/trump`, o chiede informazioni su cicli Trump, tariffe, dazi, trade war, negoziazioni commerciali, o politica commerciale USA.

## Argomenti
- `$ARGUMENTS`: opzionale. Non utilizzato direttamente, ma se l'utente specifica un settore o ticker, fornisci impatto specifico.

## Istruzioni

### Step 1: Scarica i dati (Python-first)
Per dati trump cycles: prova `python3 scripts/market_status.py --section trump` via Bash come fonte dati alternativa.
Per dati completi e knowledge base HTML: usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`.
Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."

Se il fetch fallisce, informa l'utente che i dati non sono disponibili e suggerisci di visitare stockpickers.app.

### Step 2: Controlla freschezza
Leggi `generated`. Se > 48h, avvisa l'utente:
- "I dati risalgono a [data]. I cicli politici evolvono rapidamente; verifica le ultime notizie."
- Continua comunque con l'analisi.

### Step 3: Scarica knowledge base cicli
Usa WebFetch per scaricare `https://stockpickers.app/trump-cycles.html`.
Prompt: "Estrai tutto il contenuto testuale della pagina, incluso il pattern a 10 step, gli esempi storici, le regole di timing, e i segnali di bottom. Restituisci il contenuto completo senza riassumere."

Usa questa knowledge base per interpretare lo step attuale di ogni ciclo e arricchire l'analisi.

### Step 4: Aggiornamenti recenti
Usa WebSearch per cercare aggiornamenti sui cicli attivi:
- Query: "Trump tariffs trade war [nome ciclo attivo] latest update" (ultimi 7 giorni)
- Cerca per ogni ciclo attivo trovato in trump_cycles[]
- Integra le notizie trovate nell'analisi di ogni ciclo

### Step 5: Analisi di ogni ciclo attivo

Estrai `timing.trump_cycles[]` dal JSON. Per ogni ciclo:

```
## [name] ([type])

**Step attuale:** [step]/[total_steps] -- [nome dello step dal pattern a 10 step]
**Timing:** [timing]
**Impatto mercato:** [impact]

### Dove siamo nel pattern
[Interpretazione dettagliata basata sullo step corrente]

### Prossimo step atteso
**[next_step]**
[Spiegazione di cosa aspettarsi e in quanto tempo]
```

Se disponibile `steps_detail[]`, usa i dettagli per arricchire la spiegazione dello step corrente.

Interpretazione step nel pattern:
- **Step 1-3 (Escalation):** "Fase di escalation -- cautela, possibile ulteriore ribasso. Non reagire emotivamente alle headline. Trump apre sempre con richieste massimaliste: chiede 100 per ottenere 20. Il mercato sovrastima l'impatto iniziale."
- **Step 4-5 (Peak Fear):** "ZONA PEAK FEAR -- storicamente il MIGLIOR momento per comprare. Il bottom si forma tipicamente entro 1-5 sessioni da questo punto. Cerca il segnale Bessent: se Bessent appare in TV durante il sell-off, il bottom e' vicino (1-3 sessioni)."
- **Step 6-7 (Recupero):** "Fase di recupero -- il peggio dovrebbe essere passato. Le posizioni aperte durante Peak Fear iniziano a dare frutti. Accumula su eventuali pullback."
- **Step 8-10 (Normalizzazione):** "Fase di normalizzazione -- consolidamento in corso. Il mercato si e' adattato. Profit-taking parziale ragionevole. Attenzione: un nuovo ciclo potrebbe partire."

### Step 6: Previsioni

Per ogni ciclo che ha `predictions[]`:

```
### Previsioni

| Attore | Azione | Probabilita' | Timing | Impatto Mercato |
|--------|--------|-------------|--------|-----------------|
[per ogni prediction:]
| [actor] | [action] | [probability] | [timing] | [market_impact] |
```

Aggiungi un commento interpretativo: quale prediction e' piu' probabile e quale avrebbe l'impatto maggiore.

### Step 7: Pattern storici e principi chiave

```
## Principi Chiave del Pattern Trump

Ricorda questi principi fondamentali, validati su tutti i cicli precedenti:

1. **Trump non vuole MAI un crash permanente.** L'S&P 500 e' il suo KPI personale. Ogni sell-off significativo viene seguito da un intervento (tweet, accordo parziale, rinvio).

2. **Apertura SEMPRE massimalista.** Chiede 100 per ottenere 20. Le tariffe annunciate inizialmente vengono quasi sempre ridotte o rinviate. Non prendere le cifre iniziali al valore nominale.

3. **Desensibilizzazione progressiva.** Ogni ciclo successivo produce reazioni di mercato meno violente. Il mercato impara il pattern. Primo ciclo: -10%. Secondo: -5%. Terzo: -2%.

4. **Segnale Bessent.** Quando il Segretario al Tesoro Bessent appare in TV durante un sell-off per rassicurare, il bottom e' tipicamente a 1-3 sessioni di distanza. E' uno dei segnali piu' affidabili.

5. **Weekend risk.** Le escalation spesso avvengono nel weekend (tweet, dichiarazioni). Il lunedi' successivo puo' aprire in gap down, ma storicamente e' un'opportunita' di acquisto.
```

### Step 8: Impatto settoriale

```
## Impatto Settoriale

[Analizza l'impatto dei cicli attivi per settore:]
```

Logica settoriale:
- **Tariffe Cina**: impatto diretto su semiconduttori (NVDA, AMD, AVGO), tech hardware (AAPL), consumer discretionary con supply chain cinese. Beneficiano: produttori domestici, defense.
- **Tariffe UE/auto**: impatto su automotive europeo, luxury goods. Beneficiano: produttori auto US.
- **Tariffe generali**: impatto su import-dependent companies. Beneficiano: domestici puri, small cap US.
- **Energia/Oil**: collegamento con politica OPEC e produzione US.

### Step 9: Collegamento oro

Estrai `timing.gold_check` dal JSON:

```
## Oro come Hedge

- Prezzo: $[gold_price]
- Fair Value: $[fair_value]
- Deviazione: [deviation_pct]%
- Allocazione suggerita: [allocation_pct]%

[Interpretazione:]
```

Logica:
- Se deviation_pct < 20% e ciclo in step 1-3: "L'oro e' a prezzo ragionevole ed e' un hedge efficace durante la fase di escalation. Mantieni o incrementa."
- Se deviation_pct > 40%: "L'oro e' sopravvalutato rispetto al fair value. Come hedge, i Treasury (TLT) potrebbero essere un'alternativa migliore."
- Se ciclo in step 4-5 (Peak Fear): "Nella fase di Peak Fear l'oro tende a salire ulteriormente. Non vendere ora, ma pianifica di ridurre se la deviazione supera +60%."

Per contesto dettagliato su oro e cicli: vedi `references/gold-trump-context.md` (leggilo se necessario per arricchire l'analisi).

### Step 10: Contesto portfolio

Prova a leggere `portfolio.json` nella root del progetto (`/Users/filippo/Documents/projects/investing-public/portfolio.json`).

Se esiste:
```
## Impatto sul Portfolio

[Per ogni holding nel portfolio:]
- **[TICKER]**: [livello esposizione: ALTA/MEDIA/BASSA] -- [spiegazione]

**Azioni suggerite:**
[Max 3 azioni concrete basate sullo step corrente dei cicli]
```

Logica esposizione:
- ALTA: titoli con supply chain cinese (semiconduttori, tech hardware) durante cicli tariffe Cina
- ALTA: titoli europei durante cicli tariffe UE
- MEDIA: titoli ciclici generici
- BASSA: titoli domestici US, difensivi, oro
- Se step 4-5: "Nonostante l'esposizione alta, NON vendere in panico. Storicamente questo e' il punto di minimo."

Se non esiste, salta questa sezione.

### Step 11: Geopolitica generale

Estrai `timing.geopolitica` dal JSON:

```
## Contesto Geopolitico Generale

[geopolitica.summary]

[Per ogni conflict in geopolitica.conflicts[]:]
### [name]
- **Status:** [status]
- **Fase:** [phase]
- **Impatto mercato:** [market_impact]
```

Collega i conflitti ai cicli Trump dove rilevante (es. negoziati Ucraina, tensioni Cina/Taiwan).

### Step 12: Risorse

```
## Per approfondire
- [Cicli Trump: pattern e timing](https://stockpickers.app/trump-cycles.html)
- [Oro: modelli e allocazione](https://stockpickers.app/oro.html)
- [Report completo mercato](https://stockpickers.app)
```

### Step 13: Disclaimer
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. Le previsioni sui cicli politici sono basate su pattern storici che potrebbero non ripetersi. Consulta un professionista prima di investire."

## Output atteso
Report strutturato con:
1. Analisi dettagliata di ogni ciclo attivo con interpretazione step
2. Tabella previsioni con probabilita'
3. Principi chiave del pattern Trump
4. Impatto settoriale
5. Collegamento oro come hedge
6. Se portfolio presente: esposizione posizioni e azioni suggerite
7. Contesto geopolitico generale
8. Disclaimer

Tono: professionale ma accessibile. Non usare emoji. Enfatizzare il fatto che i pattern sono storici, non garanzie. Aiutare l'utente a non reagire emotivamente.

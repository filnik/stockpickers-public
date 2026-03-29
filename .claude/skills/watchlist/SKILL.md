# Skill: /watchlist — Gestione Watchlist Personale

## Descrizione
Gestione della watchlist personale: aggiungi, rimuovi e monitora ticker con alert di prezzo e cross-reference automatico con i dati scanner.

## Trigger
L'utente chiede `/watchlist`, `/watchlist add`, `/watchlist remove`, `/watchlist check`, oppure domande sulla propria watchlist o sui ticker da monitorare.

## Argomenti
- `$ARGUMENTS`: sotto-comando opzionale. Se vuoto, mostra la lista. Sotto-comandi supportati:
  - `add TICKER [nota]` — aggiunge ticker con nota opzionale
  - `remove TICKER` — rimuove ticker
  - `check` — cross-reference con scanner data
  - `list` — mostra watchlist (default)

## Istruzioni

### Step 1: Identifica il sotto-comando
Analizza `$ARGUMENTS`:
- Vuoto o `list` → vai a **Step 2: List**
- `add TICKER [nota]` → vai a **Step 3: Add**
- `remove TICKER` → vai a **Step 4: Remove**
- `check` → vai a **Step 5: Check**

---

### Step 2: List

Esegui via Bash: `python3 scripts/watchlist_manager.py --list`

Se la watchlist e' vuota → "Watchlist vuota. Usa `/watchlist add TICKER` per aggiungere titoli da monitorare."

Se ha items, mostra:
```
## Watchlist ([N] titoli)

| Ticker | Aggiunto | Nota | Alert < | Alert > |
|--------|----------|------|---------|---------|
[per ogni item]
```

---

### Step 3: Add

1. Estrai TICKER e nota opzionale da `$ARGUMENTS`
2. Se manca il ticker, chiedi con AskUserQuestion: "Quale ticker vuoi aggiungere?"
3. Chiedi se vuole impostare alert di prezzo con AskUserQuestion:
   - "Vuoi impostare un alert di prezzo?"
   - Opzioni: "No", "Alert sotto un prezzo", "Alert sopra un prezzo", "Entrambi"
4. Costruisci il comando: `python3 scripts/watchlist_manager.py --add TICKER [--note "..."] [--alert-below N] [--alert-above N]`
5. Esegui via Bash
6. Conferma: "Aggiunto [TICKER] alla watchlist."

---

### Step 4: Remove

1. Estrai TICKER da `$ARGUMENTS`
2. Se manca, chiedi con AskUserQuestion
3. Esegui via Bash: `python3 scripts/watchlist_manager.py --remove TICKER`
4. Se errore (ticker non trovato) → mostra errore
5. Conferma: "Rimosso [TICKER] dalla watchlist."

---

### Step 5: Check

1. Usa WebFetch per scaricare `https://stockpickers.app/full_scan.json`
   Prompt: "Estrai TUTTO il JSON senza riassumere. Restituisci il contenuto completo."
2. Salva il JSON in un file temporaneo
3. Esegui via Bash: `python3 scripts/watchlist_manager.py --check --scan-file PATH_TEMP`
4. Mostra risultati:

```
## Watchlist Check — [DATA]

[Per ogni ticker con alert triggerati, in evidenza:]
### ALERT: [TICKER]
[Dettaglio alert]

---

| Ticker | Prezzo | Rating | Clenow | Scanner | Alert |
|--------|--------|--------|--------|---------|-------|
[per ogni ticker nella watchlist]

**Legenda Scanner:** top_picks, dips, quality, growth, fallen, retracement
[Ticker non trovati nello scanner = "Non nel radar"]
```

---

### Step 6: Disclaimer
Concludi SEMPRE con:
"Questa analisi e' generata automaticamente da dati pubblici e non costituisce consulenza finanziaria. Consulta un professionista prima di investire."

## Output atteso
Tabelle chiare con stato watchlist e cross-reference scanner. Alert evidenziati. Tono professionale.

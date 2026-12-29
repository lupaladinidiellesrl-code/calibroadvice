# Calibroadvicebet - Prossima giornata

Prende le partite della prossima giornata di Serie A, Premier League, La Liga, Bundesliga e Ligue 1 e calcola la percentuale di 1, X, 2, 1X, X2, 12, GG, NG, Over/Under 0.5-4.5 e dei risultati esatti.

## Avvio (Windows)

1. Estrai lo zip in una cartella nuova. Non serve metterlo dentro la 9.3.
2. Doppio clic su `avvia.bat`. La prima volta installa i componenti e scarica i dati.
3. Il browser si apre da solo. Premi **Aggiorna dati** prima di ogni turno.

A mano: `pip install -r requirements.txt` e poi `streamlit run app_giornata.py`.

La chiave API non serve. Con `FOOTBALL_API_KEY` nel file `.env` (parti da `.env.example`) gli orari diventano quelli ufficiali di football-data.org.

## Da dove arrivano i dati

| Dato | Fonte | Chiave |
|---|---|---|
| Risultati e quote Bet365 | football-data.co.uk | no |
| Quote Bet365 del prossimo turno | football-data.co.uk, `fixtures.csv` | no |
| Calendario | openfootball (date provvisorie, segnate con *) | no |
| Orari ufficiali | football-data.org | facoltativa |

Le quote del turno vengono pubblicate di solito il venerdì per il fine settimana e il martedì per gli infrasettimanali. Prima di allora l'app scrive "non ancora pubblicate".

## Come leggere un pronostico

- **Pronostico principale**: fra gli esiti sopra il 60%, quello più insolito rispetto alla media del campionato. Scegliere solo il più probabile darebbe quasi sempre Over 1.5.
- **Solidità stima** (`confidence`): 100 x accordo x (0,7 x stabilità + 0,3 x dati). Dice quanto regge la stima, non quanto è probabile vincere.
  - accordo = 1 meno la differenza massima fra Poisson e Monte Carlo su 1/X/2
  - stabilità = quota di 10.000 scenari in cui il segno favorito resta lo stesso
  - dati = partite recenti della squadra con meno storico, su 30
- **Edge** = probabilità del modello meno probabilità Bet365 senza margine.
- **EV** = probabilità del modello x quota - 1.
- **Value_Score** = punti di Edge x solidità, solo con Edge ed EV positivi. Senza quote vere questi campi restano vuoti.

## Quanto è preciso

Coefficienti scelti sulle stagioni dal 2021/22 al 2023/24, poi verificati su 3.853 partite dal 2024/25 a dicembre 2026:

| Misura | Risultato |
|---|---|
| Pronostico principale centrato | 73,2% (previsto 72,1%) |
| Segno secco 1X2 | 52,3% |
| Over/Under 2.5 | 57,3% |
| GG/NG | 55,5% |

Su 160 partite di Serie A 2026/27 le quote Bet365 sono state più precise del modello (errore 0,930 contro 0,947). Puntare 1 euro su ogni EV positivo avrebbe reso -14%. Un EV alto indica più spesso un errore del modello che un'occasione.

L'effetto stagione (`ridge_season`) è stato aggiunto dopo aver visto che nella Serie A 2026/27 si segna molto di più: sulle stagioni di taratura è neutro.

La forma delle ultime 10 partite viene calcolata e mostrata, ma pesa 0 sui numeri: nelle prove a 0,10, 0,15 e 0,30 non migliorava il risultato. Si riattiva con `form_weight` in `calibro/engine.py`.

Per rifare la verifica sui tuoi dati: `python strumenti/backtest.py`.

## Sicurezza dei dati

- Archivio proprio in `data/giornata.db`. `football.db` non viene mai aperto.
- Copia automatica prima di ogni aggiornamento in `data/backup` (ultime 10).
- Si aggiunge o si aggiorna, non si cancella. Una risposta vuota o un errore lasciano tutto com'era.
- Nella scheda **Stato dati** trovi conteggi per stagione e registro degli aggiornamenti.

## Test

`python -m unittest discover test`: 29 prove, senza Internet.

## File

- `app_giornata.py` interfaccia
- `calibro/engine.py` motore
- `calibro/sources.py` lettura dei provider
- `calibro/updater.py` aggiornamento sicuro
- `calibro/database.py` archivio
- `calibro/service.py` scelta della giornata e pronostici
- `calibro/names.py` nomi delle squadre
- `calibro/report.py` pagina dei pronostici
- `strumenti/backtest.py` verifica sullo storico

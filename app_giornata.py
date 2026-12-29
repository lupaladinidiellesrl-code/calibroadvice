"""Pronostici della prossima giornata. Avvio: streamlit run app_giornata.py"""
import streamlit as st

from calibro import database as db
from calibro import report, service, updater
from calibro.names import LEAGUES

st.set_page_config(page_title="Prossima giornata", page_icon="⚽", layout="wide")
updater.load_env()


def aggiorna() -> None:
    bar = st.progress(0.0, "Avvio...")
    try:
        st.session_state.rapporto = updater.update_all(progress=lambda t, f: bar.progress(f, t))
    except Exception as e:      # l'archivio resta com'era: ogni scrittura e' una transazione
        st.error(f"Aggiornamento interrotto: {e}. I dati precedenti sono intatti.")
    bar.empty()


vuoto = db.integrity_report().empty
c1, c2, c3 = st.columns([3, 2, 2], vertical_alignment="bottom")
lega = c1.selectbox("Campionato", list(LEAGUES), format_func=lambda k: LEAGUES[k]["name"])
if c3.button("Aggiorna dati", type="primary", width="stretch") or (vuoto and "rapporto" not in st.session_state):
    aggiorna()

prossime, _ = service.upcoming(lega)
giornate = service.matchdays(prossime)
scelta = c2.selectbox("Giornata", [None, *giornate], key=f"giornata_{lega}",
                      format_func=lambda g: "Prossima" if g is None else f"{g}ª giornata")

errori = [r for r in st.session_state.get("rapporto", []) if not r["ok"] and r["league"] == lega]
if errori:
    st.warning("Alcune fonti non hanno risposto (dettagli in Stato dati): "
               + "; ".join(f"{r['source']}: {r['message']}" for r in errori[:3]))

pred = service.predict_league(lega, matchday=scelta)
t1, t2, t3 = st.tabs(["Pronostici", "Tabella", "Stato dati"])

with t1:
    if pred["matches"]:
        st.html(f"<style>{report.CSS}</style>{report.body(pred)}")
    else:
        for n in pred["notes"] or ["Nessuna partita da mostrare."]:
            st.info(n)

with t2:
    if pred["matches"]:
        tab = service.summary_table(pred)
        st.dataframe(tab, hide_index=True, width="stretch")
        nome = f"pronostici_{lega}_{pred['matchday'] or 'prossima'}"
        a, b = st.columns(2)
        a.download_button("Scarica tabella (Excel/CSV)", tab.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                          f"{nome}.csv", "text/csv", width="stretch")
        b.download_button("Scarica pagina per il telefono", report.page(pred).encode(), f"{nome}.html",
                          "text/html", width="stretch")
        st.caption("EV = probabilità del modello × quota − 1. Nella verifica sulla Serie A 2026/27 puntare su ogni EV "
                   f"positivo avrebbe perso circa il {-report.ACCURACY['ev_roi']}%: un EV alto segnala di solito un errore "
                   "del modello, non un affare.")
    else:
        st.info("Nessuna partita da mostrare.")

with t3:
    st.subheader("Archivio")
    st.dataframe(db.integrity_report(), hide_index=True, width="stretch")
    st.subheader("Ultimi aggiornamenti")
    st.dataframe(db.last_log(), hide_index=True, width="stretch")

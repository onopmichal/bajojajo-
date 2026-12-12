import streamlit as st
from magazyn import DOMYSLNE_TOWARY, generuj_towary, przyjecie, wydanie

st.set_page_config(
    page_title="Magazyn spożywczy – Etap 1",
    page_icon="📦",
    layout="centered",
)

st.title("Magazyn towarów spożywczych")
st.caption("Etap 1: dane przechowywane wyłącznie w pamięci sesji (bez bazy i plików).")

# Generowanie danych tylko raz na aktywną sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Lista podpowiedzi: znane towary z tabeli + domyślny asortyment
dostepne_nazwy = sorted(
    set(st.session_state["towary"]["nazwa"].tolist()) | set(DOMYSLNE_TOWARY)
)

with st.form(key="formularz_magazynowy", clear_on_submit=False):
    st.subheader("Rejestracja operacji magazynowej")

    wybor_znanego = st.selectbox(
        "Wybierz towar z listy (opcjonalnie)",
        options=[""] + dostepne_nazwy,
        index=0,
    )
    nazwa_towaru = st.text_input(
        "Towar",
        value=wybor_znanego,
        placeholder="np. Mąka pszenna typ 500 (1 kg) lub nowy towar",
    )
    ilosc = st.number_input(
        "Ilość",
        min_value=1,
        step=1,
        value=1,
    )
    operacja = st.radio(
        "Rodzaj operacji",
        options=["Przyjęcie", "Wydanie"],
        horizontal=True,
    )

    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        aktualny_df = st.session_state["towary"]
        if operacja == "Przyjęcie":
            nowy_df = przyjecie(aktualny_df, nazwa_towaru, int(ilosc))
            st.session_state["towary"] = nowy_df
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {nazwa_towaru.strip()}.")
        else:
            nowy_df = wydanie(aktualny_df, nazwa_towaru, int(ilosc))
            st.session_state["towary"] = nowy_df
            st.success(f"Wydano {int(ilosc)} szt. towaru: {nazwa_towaru.strip()}.")
    except ValueError as blad:
        st.error(str(blad))

st.subheader("Aktualny stan magazynu")
st.dataframe(
    st.session_state["towary"],
    use_container_width=True,
    hide_index=True,
)

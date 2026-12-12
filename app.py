import streamlit as st
from magazyn import (
    DOMYSLNE_TOWARY,
    KATEGORIE_TOWAROW,
    filtruj_po_kategorii,
    generuj_towary,
    historia_produktu,
    przyjecie,
    pusta_historia,
    wydanie,
)

st.set_page_config(
    page_title="Magazyn spożywczy – Etap 1",
    page_icon="📦",
    layout="wide",
)

st.title("Magazyn towarów spożywczych")
st.caption("Etap 1: dane wyłącznie w pamięci sesji (bez bazy i plików).")

# Generowanie danych początkowych i historii tylko raz na aktywną sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = pusta_historia()

domyslne_kategorie = {nazwa: kat for nazwa, kat, _, _ in DOMYSLNE_TOWARY}
aktualne_towary = st.session_state["towary"]
znane_nazwy = sorted(set(aktualne_towary["nazwa"].tolist()) | set(domyslne_kategorie.keys()))

with st.form(key="formularz_magazynowy", clear_on_submit=False):
    st.subheader("Rejestracja operacji magazynowej")

    wybor_znanego = st.selectbox(
        "Wybierz istniejący towar (opcjonalnie)",
        options=[""] + znane_nazwy,
        index=0,
    )
    nazwa_towaru = st.text_input(
        "Towar",
        value=wybor_znanego,
        placeholder="np. Jogurt naturalny (400 g) lub nowy produkt",
    )

    # Domyślne podpowiedzi kategorii i ceny jednostkowej dla wybranego produktu
    nazwa_do_podpowiedzi = nazwa_towaru.strip() or wybor_znanego
    dopasowany_wiersz = aktualne_towary.loc[aktualne_towary["nazwa"] == nazwa_do_podpowiedzi]

    if not dopasowany_wiersz.empty:
        domyslna_kat = str(dopasowany_wiersz["kategoria"].iloc[0])
        domyslna_cena = float(dopasowany_wiersz["wartosc_jedn"].iloc[0])
    elif nazwa_do_podpowiedzi in domyslne_kategorie:
        domyslna_kat = domyslne_kategorie[nazwa_do_podpowiedzi]
        domyslna_cena = 5.00
    else:
        domyslna_kat = KATEGORIE_TOWAROW[0]
        domyslna_cena = 5.00

    kol1, kol2, kol3 = st.columns(3)
    with kol1:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    with kol2:
        kategoria = st.selectbox(
            "Kategoria (dla nowego towaru / aktualizacji przyjęcia)",
            options=KATEGORIE_TOWAROW,
            index=KATEGORIE_TOWAROW.index(domyslna_kat),
        )
    with kol3:
        wartosc_jedn = st.number_input(
            "Wartość jednostkowa [PLN]",
            min_value=0.0,
            step=0.10,
            format="%.2f",
            value=round(domyslna_cena, 2),
        )

    operacja = st.radio(
        "Rodzaj operacji",
        options=["Przyjęcie", "Wydanie"],
        horizontal=True,
    )

    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        nazwa_czyszczona = nazwa_towaru.strip()
        if operacja == "Przyjęcie":
            nowy_df, nowa_historia = przyjecie(
                df=st.session_state["towary"],
                nazwa=nazwa_czyszczona,
                n=int(ilosc),
                kategoria=kategoria,
                wartosc_jedn=float(wartosc_jedn),
                historia=st.session_state["historia"],
            )
            st.session_state["towary"] = nowy_df
            st.session_state["historia"] = nowa_historia
            st.success(
                f"Przyjęto {int(ilosc)} szt. towaru '{nazwa_czyszczona}' "
                f"(wartość jedn.: {float(wartosc_jedn):.2f} PLN)."
            )
        else:
            nowy_df, nowa_historia = wydanie(
                df=st.session_state["towary"],
                nazwa=nazwa_czyszczona,
                n=int(ilosc),
                historia=st.session_state["historia"],
            )
            st.session_state["towary"] = nowy_df
            st.session_state["historia"] = nowa_historia
            st.success(f"Wydano {int(ilosc)} szt. towaru '{nazwa_czyszczona}'.")
    except ValueError as blad:
        st.error(str(blad))

st.subheader("Aktualny stan magazynu i segregacja")
wybrany_filtr = st.selectbox(
    "Segreguj / filtruj według kategorii",
    options=["Wszystkie"] + KATEGORIE_TOWAROW,
    index=0,
)

widok_towarow = filtruj_po_kategorii(st.session_state["towary"], wybrany_filtr).copy()
if not widok_towarow.empty:
    widok_towarow["wartosc_calkowita"] = (
        widok_towarow["liczba"] * widok_towarow["wartosc_jedn"]
    ).round(2)

st.dataframe(
    widok_towarow,
    use_container_width=True,
    hide_index=True,
)

st.subheader("Szczegóły i historia operacji produktu")
produkty_w_bazie = st.session_state["towary"]["nazwa"].tolist()
if produkty_w_bazie:
    wybrany_produkt = st.selectbox(
        "Wybierz produkt, aby rozwinąć szczegóły i historię",
        options=produkty_w_bazie,
        key="wybrany_produkt_szczegoly",
    )
    wiersz_prod = st.session_state["towary"].loc[
        st.session_state["towary"]["nazwa"] == wybrany_produkt
    ].iloc[0]

    with st.expander(f"Szczegóły i historia: {wybrany_produkt}", expanded=True):
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Kategoria", str(wiersz_prod["kategoria"]))
        m2.metric("Stan magazynowy", f"{int(wiersz_prod['liczba'])} szt.")
        m3.metric("Wartość jedn.", f"{float(wiersz_prod['wartosc_jedn']):.2f} PLN")
        m4.metric(
            "Wartość pozycji",
            f"{int(wiersz_prod['liczba']) * float(wiersz_prod['wartosc_jedn']):.2f} PLN",
        )

        hist_prod = historia_produktu(st.session_state["historia"], wybrany_produkt)
        if hist_prod.empty:
            st.info(
                "Brak zarejestrowanych przyjęć ani wydań dla tego produktu w bieżącej sesji "
                "(dane początkowe z generatora nie mają wpisów w dzienniku operacji)."
            )
        else:
            st.dataframe(hist_prod, use_container_width=True, hide_index=True)

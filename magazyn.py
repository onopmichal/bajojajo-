from datetime import datetime
import random
import pandas as pd

KATEGORIE_TOWAROW: list[str] = [
    "przedmioty wymagające chłodzenia",
    "produkty typu owoce i warzywa",
    "produkty mleczne",
    "produkty przetworzone",
]

# Przykładowy asortyment magazynu spożywczego (7 pozycji) z przypisaną kategorią i orientacyjnym zakresem cen rynkowych (PLN)
DOMYSLNE_TOWARY: list[tuple[str, str, float, float]] = [
    ("Mąka pszenna typ 500 (1 kg)", "produkty przetworzone", 2.80, 4.50),
    ("Cukier biały kryształ (1 kg)", "produkty przetworzone", 3.20, 5.90),
    ("Olej rzepakowy (1 l)", "produkty przetworzone", 6.50, 9.90),
    ("Ryż biały długoziarnisty (1 kg)", "produkty przetworzone", 4.20, 7.20),
    ("Makaron świderki (500 g)", "produkty przetworzone", 3.00, 5.40),
    ("Mleko UHT 3,2% (1 l)", "produkty mleczne", 3.10, 4.80),
    ("Konserwa pomidorowa (400 g)", "produkty przetworzone", 4.50, 7.80),
]


def _waliduj_ilosc(n: int) -> int:
    """Sprawdza, czy podana ilość jest dodatnią liczbą całkowitą."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("Ilość musi być liczbą całkowitą większą lub równą 1.")
    return n


def _waliduj_wartosc(wartosc: float) -> float:
    """Sprawdza, czy wartość jednostkowa produktu jest liczbą nieujemną."""
    if isinstance(wartosc, bool) or not isinstance(wartosc, (int, float)):
        raise ValueError("Wartość produktu musi być liczbą.")
    kwota = round(float(wartosc), 2)
    if kwota < 0:
        raise ValueError("Wartość produktu nie może być ujemna.")
    return kwota


def _waliduj_kategorie(kategoria: str) -> str:
    """Sprawdza, czy kategoria należy do zdefiniowanego podziału magazynu."""
    if kategoria not in KATEGORIE_TOWAROW:
        raise ValueError(
            f"Nieprawidłowa kategoria '{kategoria}'. Wybierz jedną z: {', '.join(KATEGORIE_TOWAROW)}."
        )
    return kategoria


def _znacznik_czasu() -> str:
    """Zwraca bieżący znacznik daty i godziny dla wpisu w historii."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def pusta_historia() -> pd.DataFrame:
    """Tworzy pusty DataFrame z historią przyjęć i wydań towarów."""
    df = pd.DataFrame(
        columns=["data_czas", "nazwa", "typ_operacji", "ilosc", "wartosc_jedn", "wartosc_operacji"]
    )
    df["data_czas"] = df["data_czas"].astype(str)
    df["nazwa"] = df["nazwa"].astype(str)
    df["typ_operacji"] = df["typ_operacji"].astype(str)
    df["ilosc"] = df["ilosc"].astype(int)
    df["wartosc_jedn"] = df["wartosc_jedn"].astype(float)
    df["wartosc_operacji"] = df["wartosc_operacji"].astype(float)
    return df


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny DataFrame ze stanami, kategorią i losową wartością rynkową towarów."""
    rng = random.Random(seed)
    wiersze = []
    for nazwa, kategoria, cena_min, cena_max in DOMYSLNE_TOWARY:
        liczba = rng.randint(2, 40)
        wartosc_jedn = round(rng.uniform(cena_min, cena_max), 2)
        wiersze.append(
            {
                "nazwa": nazwa,
                "kategoria": kategoria,
                "liczba": liczba,
                "wartosc_jedn": wartosc_jedn,
            }
        )
    df = pd.DataFrame(wiersze, columns=["nazwa", "kategoria", "liczba", "wartosc_jedn"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["kategoria"] = df["kategoria"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    df["wartosc_jedn"] = df["wartosc_jedn"].astype(float)
    return df


def przyjecie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    kategoria: str | None = None,
    wartosc_jedn: float | None = None,
    historia: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Przyjmuje towar na magazyn i zwraca zaktualizowane kopie (df_towarow, df_historii)."""
    ilosc = _waliduj_ilosc(n)
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    wynik = df.copy()
    hist = historia.copy() if historia is not None else pusta_historia()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if maska.any():
        obecny_stan = int(wynik.loc[maska, "liczba"].iloc[0])
        wynik.loc[maska, "liczba"] = obecny_stan + ilosc

        if wartosc_jedn is not None:
            nowa_wartosc = _waliduj_wartosc(wartosc_jedn)
            wynik.loc[maska, "wartosc_jedn"] = nowa_wartosc
        else:
            nowa_wartosc = _waliduj_wartosc(float(wynik.loc[maska, "wartosc_jedn"].iloc[0]))

        if kategoria is not None:
            wynik.loc[maska, "kategoria"] = _waliduj_kategorie(kategoria)
    else:
        if kategoria is None:
            raise ValueError("Dla nowego towaru należy wskazać kategorię.")
        if wartosc_jedn is None:
            raise ValueError("Dla nowego towaru należy podać wartość jednostkową.")

        kategoria_ok = _waliduj_kategorie(kategoria)
        nowa_wartosc = _waliduj_wartosc(wartosc_jedn)

        nowy_wiersz = pd.DataFrame(
            [
                {
                    "nazwa": nazwa_czyszczona,
                    "kategoria": kategoria_ok,
                    "liczba": int(ilosc),
                    "wartosc_jedn": float(nowa_wartosc),
                }
            ],
            columns=["nazwa", "kategoria", "liczba", "wartosc_jedn"],
        )
        wynik = pd.concat([wynik, nowy_wiersz], ignore_index=True)

    wynik["nazwa"] = wynik["nazwa"].astype(str)
    wynik["kategoria"] = wynik["kategoria"].astype(str)
    wynik["liczba"] = wynik["liczba"].astype(int)
    wynik["wartosc_jedn"] = wynik["wartosc_jedn"].astype(float)

    wpis_historii = pd.DataFrame(
        [
            {
                "data_czas": _znacznik_czasu(),
                "nazwa": nazwa_czyszczona,
                "typ_operacji": "Przyjęcie",
                "ilosc": int(ilosc),
                "wartosc_jedn": float(nowa_wartosc),
                "wartosc_operacji": round(float(nowa_wartosc) * ilosc, 2),
            }
        ],
        columns=["data_czas", "nazwa", "typ_operacji", "ilosc", "wartosc_jedn", "wartosc_operacji"],
    )
    hist = pd.concat([hist, wpis_historii], ignore_index=True)
    return wynik, hist


def wydanie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    historia: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Wydaje towar z magazynu i zwraca zaktualizowane kopie (df_towarow, df_historii)."""
    ilosc = _waliduj_ilosc(n)
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    wynik = df.copy()
    hist = historia.copy() if historia is not None else pusta_historia()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    obecny_stan = int(wynik.loc[maska, "liczba"].iloc[0])
    if ilosc > obecny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}'. Dostępne: {obecny_stan}, żądane: {ilosc}."
        )

    wartosc_jedn = _waliduj_wartosc(float(wynik.loc[maska, "wartosc_jedn"].iloc[0]))
    wynik.loc[maska, "liczba"] = obecny_stan - ilosc
    wynik["liczba"] = wynik["liczba"].astype(int)
    wynik["wartosc_jedn"] = wynik["wartosc_jedn"].astype(float)

    wpis_historii = pd.DataFrame(
        [
            {
                "data_czas": _znacznik_czasu(),
                "nazwa": nazwa_czyszczona,
                "typ_operacji": "Wydanie",
                "ilosc": int(ilosc),
                "wartosc_jedn": float(wartosc_jedn),
                "wartosc_operacji": round(float(wartosc_jedn) * ilosc, 2),
            }
        ],
        columns=["data_czas", "nazwa", "typ_operacji", "ilosc", "wartosc_jedn", "wartosc_operacji"],
    )
    hist = pd.concat([hist, wpis_historii], ignore_index=True)
    return wynik, hist


def filtruj_po_kategorii(df: pd.DataFrame, kategoria: str = "Wszystkie") -> pd.DataFrame:
    """Segreguje / filtruje towary po wybranej kategorii lub zwraca pełną tabelę."""
    if kategoria == "Wszystkie":
        return df.copy()
    kategoria_ok = _waliduj_kategorie(kategoria)
    filtrowane = df.loc[df["kategoria"] == kategoria_ok].copy()
    return filtrowane.reset_index(drop=True)


def historia_produktu(historia: pd.DataFrame, nazwa: str) -> pd.DataFrame:
    """Zwraca historię przyjęć i wydań dla wskazanego produktu."""
    nazwa_czyszczona = nazwa.strip()
    if historia.empty or not nazwa_czyszczona:
        return pusta_historia()
    filtrowana = historia.loc[historia["nazwa"] == nazwa_czyszczona].copy()
    return filtrowana.reset_index(drop=True)


def niski_stan(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Dodatkowa funkcja: zwraca towary, których stan jest mniejszy lub równy progowi."""
    if isinstance(prog, bool) or not isinstance(prog, int) or prog < 0:
        raise ValueError("Próg niskiego stanu musi być liczbą całkowitą większą lub równą 0.")
    filtrowane = df.loc[df["liczba"] <= prog, ["nazwa", "kategoria", "liczba", "wartosc_jedn"]].copy()
    return filtrowane.reset_index(drop=True)

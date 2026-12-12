import random
import pandas as pd

# Przykładowy asortyment magazynu spożywczego (7 pozycji)
DOMYSLNE_TOWARY: list[str] = [
    "Mąka pszenna typ 500 (1 kg)",
    "Cukier biały kryształ (1 kg)",
    "Olej rzepakowy (1 l)",
    "Ryż biały długoziarnisty (1 kg)",
    "Makaron świderki (500 g)",
    "Mleko UHT 3,2% (1 l)",
    "Konserwa pomidorowa (400 g)",
]


def _waliduj_ilosc(n: int) -> int:
    """Sprawdza, czy podana ilość jest dodatnią liczbą całkowitą."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("Ilość musi być liczbą całkowitą większą lub równą 1.")
    return n


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny DataFrame ze stanami magazynowymi towarów spożywczych."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": rng.randint(2, 40)}
        for nazwa in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Przyjmuje towar na magazyn i zwraca zaktualizowaną kopię DataFrame."""
    ilosc = _waliduj_ilosc(n)
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if maska.any():
        # Bezpieczna modyfikacja w pandas 3.x przez .loc (bez przypisań łańcuchowych)
        obecny_stan = int(wynik.loc[maska, "liczba"].iloc[0])
        wynik.loc[maska, "liczba"] = obecny_stan + ilosc
    else:
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czyszczona, "liczba": int(ilosc)}],
            columns=["nazwa", "liczba"],
        )
        wynik = pd.concat([wynik, nowy_wiersz], ignore_index=True)

    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Wydaje towar z magazynu i zwraca zaktualizowaną kopię DataFrame."""
    ilosc = _waliduj_ilosc(n)
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    obecny_stan = int(wynik.loc[maska, "liczba"].iloc[0])
    if ilosc > obecny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}'. Dostępne: {obecny_stan}, żądane: {ilosc}."
        )

    # Przy stanie 0 wiersz pozostaje w tabeli
    wynik.loc[maska, "liczba"] = obecny_stan - ilosc
    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def niski_stan(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Dodatkowa funkcja: zwraca towary, których stan jest mniejszy lub równy podanemu progowi."""
    if isinstance(prog, bool) or not isinstance(prog, int) or prog < 0:
        raise ValueError("Próg niskiego stanu musi być liczbą całkowitą większą lub równą 0.")
    filtrowane = df.loc[df["liczba"] <= prog, ["nazwa", "liczba"]].copy()
    return filtrowane.reset_index(drop=True)

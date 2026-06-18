# Gaz-Symulator: Symulacja dynamiki gazu i ruchów Browna

## Opis projektu
Projekt przedstawia symulację fizyczną zachowania cząstek gazu w ograniczonej przestrzeni 2D. Wykorzystuje zasady mechaniki klasycznej do modelowania zderzeń sprężystych cząstek oraz zjawiska ruchów Browna, generowanego przez oddziaływanie cząsteczek gazu na dużą cząstkę testową.

## Kluczowe funkcje
- **Dynamika gazu**: Interaktywne zderzenia cząstek z zachowaniem zasady pędu i energii.
- **Ruch Browna**: Wizualizacja chaotycznego ruchu dużej cząstki wywołanego zderzeniami z cząsteczkami gazu.
- **Analiza statystyczna**: Histogram energii w czasie rzeczywistym, odzwierciedlający statystyczny rozkład prędkości.
- **Interaktywny interfejs**: Suwaki pozwalające na dynamiczną zmianę temperatury (prędkości) oraz liczby cząstek w układzie.
- **Wizualizacja danych**: Płynne skalowanie wykresów oraz kolorowanie cząstek (mapowanie prędkości na przestrzeń barwną).

## Wymagania
Aby uruchomić symulację, potrzebujesz zainstalowanego języka Python oraz bibliotek:
- `pygame`
- `pygame-widgets`

Instalacja wymaganych bibliotek:
```bash
pip install pygame pygame-widgets

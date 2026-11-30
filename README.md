# Predyktor czasu półmaratonu Wrocław

Aplikacja przewiduje czas ukończenia półmaratonu na podstawie danych
biegacza (płeć, wiek, tempo na 5 km).

## Cel projektu
Zbudować model regresji i udostępnić go w aplikacji webowej.
Użytkownik podaje dane w formularzu albo opisuje siebie własnymi słowami.

## Plan
1. Eksploracja i czyszczenie danych z Digital Ocean Spaces
2. EDA i inżynieria cech
3. Trening i ocena modeli (scikit-learn, metryka: MAE)
4. Aplikacja Streamlit + ekstrakcja danych przez OpenAI
5. Monitoring w Langfuse
6. Wdrożenie na DO App Platform

## Technologie
Python, pandas, NumPy, Matplotlib, Seaborn, scikit-learn, Streamlit,
OpenAI API, Langfuse, Digital Ocean (Spaces, App Platform)

## Uruchomienie
Instrukcja pojawi się po zakończeniu wdrożenia.
Klucze API trzymamy w pliku `.env` (nie jest wersjonowany).

## Zarządzanie projektem
Zadania prowadzimy na tablicy Trello.
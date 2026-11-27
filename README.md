# Szkolny Zautomatyzowany Radiowęzeł Spotify

Automatyczny system zarządzania muzyką na przerwach szkolnych, oparty o **Flask** i **Spotify Web API**.  
Aplikacja synchronizuje się z harmonogramem dzwonków — włącza muzykę na przerwie i wstrzymuje na lekcji, bez ingerencji użytkownika.

Interfejs webowy w czasie rzeczywistym wyświetla aktualnie grany utwór, kolejkę piosenek i harmonogram przerw.

Autor: **Mateusz Skrzypczak**

---

## Prerequisites

| Narzędzie | Do czego | Instalacja |
|-----------|----------|------------|
| **Python 3.10+** | Runtime | <https://www.python.org/downloads/> |
| **Spotify Premium** | Sterowanie odtwarzaczem (wymagane przez Web API) | <https://www.spotify.com/premium/> |
| **Spotify Desktop / Mobile** | Aktywne urządzenie odtwarzające | <https://www.spotify.com/download/> |

Potrzebne będą również **Client ID** i **Client Secret** z [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) — instrukcja poniżej.

---

## Szybki start — jeden klik (Windows)

Po skonfigurowaniu Spotify Developer (krok 4 poniżej) wystarczy dwuklik na:

```
run.bat
```

Skrypt automatycznie:
1. Tworzy środowisko wirtualne `venv/` (jeśli nie istnieje)
2. Instaluje zależności z `requirements.txt`
3. Uruchamia serwer Flask pod `http://127.0.0.1:5000`

---

## Szybki start — ręcznie (krok po kroku)

### 1. Przejdź do folderu main

```bash
cd Python-main/main
```

### 2. Utwórz i aktywuj środowisko wirtualne

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Zainstaluj zależności

```bash
pip install -r requirements.txt
```

### 4. Skonfiguruj konto Spotify Developer

1. Wejdź na [Spotify Developer Dashboard](https://developer.spotify.com/dashboard).
2. Utwórz nową aplikację (Create App).
3. W ustawieniach dodaj **Redirect URI**: `http://127.0.0.1:5000/authorize`.
4. Skopiuj **Client ID** oraz **Client Secret**.
5. Wklej je do pliku `app.py` w funkcji `create_spotify_oauth()`:

```python
def create_spotify_oauth():
    return SpotifyOAuth(
        client_id="TWOJ_CLIENT_ID",
        client_secret="TWOJ_CLIENT_SECRET",
        redirect_uri=url_for('authorize', _external=True),
        scope="user-read-playback-state user-modify-playback-state user-read-currently-playing"
    )
```

### 5. Dostosuj harmonogram przerw

W pliku `app.py` na górze edytuj listy godzin:

```python
Przerwy = ["08:45:00", "09:40:00", "10:35:00", "11:30:00"]
Lekcje  = ["08:55:00", "09:50:00", "10:45:00", "11:40:00"]
```

> **Tip do testowania:** ustaw pierwszą przerwę np. 2 minuty do przodu od aktualnej godziny — zobaczysz jak muzyka włączy się automatycznie.

### 6. Uruchom aplikację

Upewnij się, że masz uruchomionego **Spotify na telefonie lub komputerze** (potrzebne aktywne urządzenie).

```bash
python -m flask run
```

Serwer wystartuje pod adresem **http://127.0.0.1:5000**.  
Otwórz ten URL w przeglądarce — nastąpi automatyczne przekierowanie na stronę logowania Spotify (OAuth 2.0).

### 7. Przetestuj

1. Otwórz <http://127.0.0.1:5000> w przeglądarce.
2. Zaloguj się kontem Spotify (przekierowanie OAuth).
3. Dashboard wyświetli się z harmonogramem, aktualnie granym utworem i kolejką.
4. Gdy nadejdzie godzina przerwy — muzyka włączy się automatycznie.
5. Gdy nadejdzie godzina lekcji — muzyka się zatrzyma.

---

## Struktura projektu

```
main/
├── app.py                  # Serwer Flask + logika czasu + sterowanie Spotify
├── templates/
│   └── dashboard.html      # Frontend
├── requirements.txt         # Zależności Pythona (flask, spotipy)
├── run.bat                  # Skrypt uruchomieniowy (Windows — jeden klik)
├── .gitignore               # Wyklucza venv/ z repozytorium
├── README.md                # Ten plik
└── venv/                    # Środowisko wirtualne
    ├── Lib/
    ├── Scripts/
    └── pyvenv.cfg
```

---

## Architektura aplikacji

```
┌──────────────────────────────────────────────────────────┐
│                      PRZEGLĄDARKA                        │
│  ┌────────────────────────────────────────────────────┐  │
│  │  dashboard.html                                    │  │
│  │  • Okładka albumu + tytuł utworu                    │  │
│  │  • Kolejka nadchodzących piosenek                  │  │
│  │  • Harmonogram przerw (aktywna podświetlona)       │  │
│  │  • Status: Przerwa / Lekcja (pulsujący wskaźnik)   │  │
│  │                                                    │  │
│  │  JavaScript fetch() → /api/status (co 1s)          │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────┬───────────────────────────────┘
                           │  HTTP (JSON)
┌──────────────────────────▼───────────────────────────────┐
│                    FLASK (app.py)                         │
│                                                          │
│  GET  /             → OAuth redirect (logowanie)         │
│  GET  /authorize    → Zapis tokena w sesji               │
│  GET  /graj         → Renderuje dashboard.html           │
│  GET  /api/status   → JSON ze stanem odtwarzacza         │
│       │                                                  │
│       ├── Porównuje datetime.now() z listami Przerwy[]   │
│       ├── sp.start_playback() jeśli przerwa              │
│       ├── sp.pause_playback() jeśli lekcja               │
│       └── Zwraca JSON: utwór, okładka, kolejka, zegar    │
└──────────────────────────┬───────────────────────────────┘
                           │  HTTPS (Spotipy)
┌──────────────────────────▼───────────────────────────────┐
│                  SPOTIFY WEB API                         │
│  • current_user_playing_track()                          │
│  • queue()                                               │
│  • start_playback() / pause_playback()                   │
└──────────────────────────────────────────────────────────┘
```

---

## Kluczowe mechanizmy

### Logika czasu (State Machine)

Aplikacja działa jako prosta maszyna stanów:

| Stan | Warunek | Akcja |
|------|---------|-------|
| `i=1` (Czekanie) | `czas >= Przerwy[index]` **AND** `czas < Lekcje[index]` | → `sp.start_playback()`, przejście do `i=3` |
| `i=3` (Gra) | `czas >= Lekcje[index]` | → `sp.pause_playback()`, index++, powrót do `i=1` |

### OAuth 2.0

Autoryzacja przebiega bez wprowadzania hasła w kodzie:
1. Flask generuje link logowania Spotify.
2. Użytkownik akceptuje uprawnienia w przeglądarce.
3. Token zapisywany w ciasteczku sesji, automatycznie odświeżany gdy wygasa.

### Live Dashboard (AJAX)

Frontend odpytuje endpoint `/api/status` co **1 sekundę** za pomocą `fetch()`, dynamicznie aktualizując DOM bez przeładowania strony.

### Obsługa błędów

Każde wywołanie Spotify API otulone jest blokiem `try/except`, co zapobiega crashom serwera przy braku aktywnego urządzenia.

---

## API Endpoints

| Metoda | Ścieżka | Opis |
|--------|---------|------|
| `GET` | `/` | Redirect na logowanie OAuth Spotify |
| `GET` | `/authorize` | Callback OAuth — zapis tokena w sesji |
| `GET` | `/graj` | Renderuje dashboard (frontend) |
| `GET` | `/api/status` | JSON ze stanem odtwarzacza, harmonogramem, kolejką |
| `GET` | `/logout` | Czyści sesję i wylogowuje |

### Przykładowa odpowiedź `/api/status`

```json
{
  "current_time": "10:37:12",
  "nastepna_przerwa": "10:35:00",
  "nastepna_lekcja": "10:45:00",
  "aktualnie_leci": "Taco Hemingway - Polskie Tango",
  "okladka": "https://i.scdn.co/image/...",
  "czy_gra": true,
  "harmonogram_przerwy": ["08:45:00", "09:40:00", "10:35:00"],
  "harmonogram_lekcje": ["08:55:00", "09:50:00", "10:45:00"],
  "obecny_index": 2,
  "kolejka": [
    {"tytul": "Utwór A", "artysta": "Zespół X", "okladka": "https://..."},
    {"tytul": "Utwór B", "artysta": "Artysta Y", "okladka": "https://..."}
  ]
}
```

---

## Zastosowane struktury programistyczne

| Konstrukcja | Gdzie w kodzie |
|-------------|---------------|
| **Listy + indeksowanie** | `Przerwy[]`, `Lekcje[]`, `kolejka[]` |
| **Słowniki** | `state{}`, parsowanie JSON ze Spotify API |
| **Instrukcja warunkowa** | `if/elif` porównanie czasu z harmonogramem |
| **Pętla `for`** | Iteracja po kolejce utworów, budowanie listy |
| **List comprehension** | `", ".join([a['name'] for a in track['artists']])` |
| **Funkcje** | `login()`, `graj()`, `api_status()`, `get_token()`, `create_spotify_oauth()` |
| **Obsługa wyjątków** | `try/except SpotifyException` przy każdym wywołaniu API |
| **Sesje (ciasteczka)** | Flask `session[]` do przechowywania tokena OAuth |

---

## Troubleshooting

| Problem | Rozwiązanie |
|---------|-------------|
| `spotipy.exceptions.SpotifyException: No active device` | Upewnij się, że Spotify jest otwarty na telefonie lub komputerze |
| Strona przekierowuje w kółko na logowanie | Token wygasł — wyczyść ciasteczka lub odczekaj chwilę |
| `ModuleNotFoundError: flask / spotipy` | Aktywuj venv i uruchom `pip install -r requirements.txt` |
| Muzyka nie włącza się o ustalonej godzinie | Sprawdź format godzin w listach `Przerwy` / `Lekcje` (`"HH:MM:SS"`) |
| `INVALID_CLIENT: Invalid redirect URI` | Dodaj `http://127.0.0.1:5000/authorize` w ustawieniach aplikacji na Spotify Developer Dashboard |
| Dashboard nie odświeża danych | Sprawdź konsolę przeglądarki (F12) pod kątem błędów `fetch()` |

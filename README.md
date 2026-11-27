# Szkolny Radiowęzeł Spotify

Aplikacja webowa w oparciu o **Flask** i **Spotify Web API**, która automatycznie włącza muzykę podczas przerw szkolnych i wstrzymuje ją na czas lekcji zgodnie z zadanym harmonogramem.

## Funkcjonalności

- Automatyczne wznawianie i pauzowanie odtwarzania na podstawie godzin przerw i lekcji
- Panel webowy aktualizowany na żywo (co sekundę)
- Podgląd aktualnie granego utworu wraz z okładką albumu
- Podgląd kolejki nadchodzących utworów (do 8 pozycji)
- Widok harmonogramu z podświetleniem aktywnej przerwy
- Autoryzacja przez Spotify OAuth 2.0 z automatycznym odświeżaniem tokena

---

## Wymagania

- **Python 3.10+**
- **Spotify Premium** (wymagane przez Spotify Web API do sterowania odtwarzaniem)
- Aktywne urządzenie z uruchomioną aplikacją Spotify (desktop, web lub mobile)
- Aplikacja utworzona w [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) (`Client ID` i `Client Secret`)

---

## Instalacja i konfiguracja

### 1. Klonowanie i instalacja zależności

```bash
git clone <URL_REPOZYTORIUM>
cd PythonSpotify

# Utworzenie i aktywacja środowiska wirtualnego
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# .\venv\Scripts\Activate.ps1   # Windows (PowerShell)

# Instalacja pakietów
pip install -r requirements.txt
```

### 2. Konfiguracja Spotify Developer

1. Wejdź na [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) i utwórz nową aplikację (**Create App**).
2. W ustawieniach aplikacji dodaj **Redirect URI**:
   ```text
   http://127.0.0.1:5000/authorize
   ```
3. Skopiuj **Client ID** oraz **Client Secret** i uzupełnij je w pliku `main/app.py` w funkcji `create_spotify_oauth()`:

```python
def create_spotify_oauth():
    return SpotifyOAuth(
        client_id="TWOJ_CLIENT_ID",
        client_secret="TWOJ_CLIENT_SECRET",
        redirect_uri=url_for('authorize', _external=True),
        scope="user-read-playback-state user-modify-playback-state user-read-currently-playing"
    )
```

### 3. Harmonogram przerw

W pliku `main/app.py` ustaw godziny rozpoczęcia przerw i lekcji w formacie `HH:MM:SS`:

```python
Przerwy = ["08:45:00", "09:40:00", "10:35:00", "11:30:00"]
Lekcje  = ["08:55:00", "09:50:00", "10:45:00", "11:40:00"]
```

---

## Uruchomienie

Przed startem upewnij się, że masz otwartą aplikację Spotify na wybranym urządzeniu.

```bash
cd main
python -m flask run
```

Następnie otwórz w przeglądarce:

```text
http://127.0.0.1:5000
```

Po pierwszym wejściu zostaniesz przekierowany na stronę logowania Spotify (OAuth 2.0), a po akceptacji uprawnień aplikacja przeniesie Cię do panelu `/graj`.

> **Windows:** W katalogu `main/` znajduje się także skrypt `run.bat`, który automatyzuje utworzenie `venv`, instalację zależności i start serwera Flask.

---

## Struktura projektu

```text
PythonSpotify/
├── main/
│   ├── app.py                   # Serwer Flask, harmonogram i integracja ze Spotify API
│   ├── run.bat                  # Skrypt uruchomieniowy dla Windows
│   └── templates/
│       └── dashboard.html       # Interfejs panelu webowego
├── requirements.txt             # Zależności (flask, spotipy)
└── README.md
```

---

## Endpointy API

| Metoda | Ścieżka | Opis |
|--------|---------|------|
| `GET` | `/` | Przekierowanie do logowania Spotify OAuth |
| `GET` | `/authorize` | Callback OAuth zapisujący token w sesji |
| `GET` | `/graj` | Główny widok panelu (`dashboard.html`) |
| `GET` | `/api/status` | Aktualny stan odtwarzacza, harmonogram i kolejka (JSON) |
| `GET` | `/logout` | Wylogowanie i wyczyszczenie sesji |

<details>
<summary>Przykładowa odpowiedź <code>GET /api/status</code></summary>

```json
{
  "current_time": "10:37:12",
  "nastepna_przerwa": "10:35:00",
  "nastepna_lekcja": "10:45:00",
  "aktualnie_leci": "Artysta - Tytuł utworu",
  "okladka": "https://i.scdn.co/image/...",
  "czy_gra": true,
  "harmonogram_przerwy": ["08:45:00", "09:40:00", "10:35:00"],
  "harmonogram_lekcje": ["08:55:00", "09:50:00", "10:45:00"],
  "obecny_index": 2,
  "kolejka": [
    {
      "tytul": "Utwór A",
      "artysta": "Zespół X",
      "okladka": "https://i.scdn.co/image/..."
    }
  ]
}
```

</details>

---

## Rozwiązywanie problemów

| Problem | Przyczyna / Rozwiązanie |
|---------|-------------------------|
| `Brak urządzenia Spotify w sieci lub błąd API` | Uruchom Spotify na komputerze lub telefonie i rozpocznij dowolne odtwarzanie, aby urządzenie stało się aktywne. |
| `INVALID_CLIENT: Invalid redirect URI` | Sprawdź, czy w Spotify Developer Dashboard dodano dokładnie `http://127.0.0.1:5000/authorize`. |
| Pętla przekierowań na logowanie | Wyczyść ciasteczka dla `127.0.0.1` lub przejdź na `/logout`. |
| Muzyka nie startuje o wyznaczonej porze | Upewnij się, że godziny w `Przerwy` i `Lekcje` mają format `HH:MM:SS` (np. `"08:45:00"`) i są podane rosnąco. |

import time
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from flask import Flask, url_for, session, request, redirect, render_template, jsonify
import os
from datetime import datetime

app = Flask(__name__)

app.secret_key = 'aaaa'
app.config['SESSION_COOKIE_NAME'] = 'aaaa'

Przerwy = ["15:36:00","00:31:00","00:32:00"]
Lekcje = ["15:36:30","00:31:30","00:32:30"]

state = {
    "PrzerwyIndex": 0,
    "LekcjeIndex": 0,
    "i": 1
}

@app.route('/')
def login():
    sp_oauth = create_spotify_oauth()
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)

@app.route('/authorize')
def authorize():
    sp_oauth = create_spotify_oauth()
    session.clear()
    code = request.args.get('code')
    token_info = sp_oauth.get_access_token(code)
    session["token_info"] = token_info
    return redirect("/graj")

@app.route('/logout')
def logout():
    for key in list(session.keys()):
        session.pop(key)
    return redirect('/')

@app.route('/graj')
def graj():
    session['token_info'], authorized = get_token()
    session.modified = True
    if not authorized:
        return redirect('/')
    # Zwraca Frontend
    return render_template('dashboard.html')

@app.route('/api/status')
def api_status():
    session['token_info'], authorized = get_token()
    if not authorized:
        return jsonify({"error": "Brak autoryzacji"}), 401
        
    sp = spotipy.Spotify(auth=session.get('token_info').get('access_token'))
    czas = datetime.now()
    current_time = czas.strftime("%H:%M:%S")
    
    # Skrócenie zapisu globalnego
    index_p = state["PrzerwyIndex"]
    index_l = state["LekcjeIndex"]
    
    # Przetwarzanie Czasu!
    if index_p >= len(Przerwy) or index_l >= len(Lekcje):
        nastepna_lekcja = "-"
        nastepna_przerwa = "-"
    else:
        # Pauza -> start if Przerwa
        if state['i'] == 1 and current_time >= Przerwy[index_p] and current_time < Lekcje[index_l]:
            state['i'] = 3
            try:
                sp.start_playback()
            except spotipy.exceptions.SpotifyException:
                pass
                
        # Start -> Pauza if Lekcja
        if state['i'] == 3 and current_time >= Lekcje[index_l]:
            try:
                sp.pause_playback()
            except spotipy.exceptions.SpotifyException:
                pass
            state["PrzerwyIndex"] += 1
            state["LekcjeIndex"] += 1
            state['i'] = 1
            
        if state["LekcjeIndex"] < len(Lekcje):
            nastepna_lekcja = Lekcje[state["LekcjeIndex"]]
            nastepna_przerwa = Przerwy[state["PrzerwyIndex"]]
        else:
            nastepna_lekcja = "-"
            nastepna_przerwa = "-"
            
    # Sprawdzanie api spotify co sekunde aby pobrac dane 
    try:
        jsonleci = sp.current_user_playing_track()
        if jsonleci and jsonleci.get('item'):
            artysta = jsonleci['item']['artists'][0]['name']
            tytul = jsonleci['item']['name']
            koleka = f"{artysta} - {tytul}"
            okladka = jsonleci['item']['album']['images'][0]['url'] if jsonleci['item']['album']['images'] else ""
            czy_gra = jsonleci.get('is_playing', False)
        else:
            koleka = "Obecnie nic nie jest odtwarzane (Pauza)"
            okladka = ""
            czy_gra = False
    except Exception:
         koleka = "Brak urządzenia Spotify w sieci lub błąd API"
         okladka = ""
         czy_gra = False

    # Pobieranie kolejki
    kolejka = []
    try:
        queue_data = sp.queue()
        if queue_data and queue_data.get('queue'):
            for track in queue_data['queue'][:8]:  # Maksymalnie 8 utworów
                track_artists = ", ".join([a['name'] for a in track['artists']])
                track_cover = track['album']['images'][-1]['url'] if track['album']['images'] else ""
                kolejka.append({
                    "tytul": track['name'],
                    "artysta": track_artists,
                    "okladka": track_cover
                })
    except Exception:
        kolejka = []

    # Wszystkie dane w JSON 
    return jsonify({
        "current_time": current_time,
        "nastepna_lekcja": nastepna_lekcja,
        "nastepna_przerwa": nastepna_przerwa,
        "aktualnie_leci": koleka,
        "okladka": okladka,
        "czy_gra": czy_gra,
        "harmonogram_przerwy": Przerwy,
        "harmonogram_lekcje": Lekcje,
        "obecny_index": state["PrzerwyIndex"],
        "kolejka": kolejka
    })

def get_token():
    token_valid = False
    token_info = session.get("token_info", {})

    if not (session.get('token_info', False)):
        token_valid = False
        return token_info, token_valid

    now = int(time.time())
    is_token_expired = session.get('token_info').get('expires_at') - now < 60

    if (is_token_expired):
        sp_oauth = create_spotify_oauth()
        token_info = sp_oauth.refresh_access_token(session.get('token_info').get('refresh_token'))

    token_valid = True
    return token_info, token_valid


def create_spotify_oauth():
    return SpotifyOAuth(
            client_id="aaa",
            client_secret="aaa",
            redirect_uri=url_for('authorize', _external=True),
            scope="user-read-playback-state user-modify-playback-state user-read-currently-playing")

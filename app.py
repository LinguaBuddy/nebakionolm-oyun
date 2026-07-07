import os
from flask import Flask, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'nebakionolm_gizli_anahtar'

# InfinityFree sitesinden gelecek bağlantılara izin vermek için CORS ayarı şarttır
# ping_timeout ve ping_interval ile Render'ın bağlantıyı koparmasını önlüyoruz
socketio = SocketIO(
    app, 
    cors_allowed_origins="*", 
    ping_timeout=60, 
    ping_interval=25
)

players = {}
MAX_PLAYERS = 10

@app.route('/')
def home():
    return "NEBAKİONOLM OYUN Backend Sunucusu Aktif!"

@socketio.on('connect')
def handle_connect():
    if len(players) >= MAX_PLAYERS:
        emit('server_message', {'msg': 'Oda dolu! (Maks 10 kişi)'}, room=request.sid)
        return False
    
    players[request.sid] = {
        'id': request.sid[:5], # Oyuncu ID'sini kısa tutalım
        'x': 50,
        'y': 300,
        'color': f"hsl({len(players) * 35}, 80%, 60%)"
    }
    
    emit('current_players', players, room=request.sid)
    emit('new_player', players[request.sid], broadcast=True, include_self=False)

@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in players:
        del players[request.sid]
        emit('player_disconnected', request.sid[:5], broadcast=True)

@socketio.on('player_move')
def handle_move(data):
    if request.sid in players:
        players[request.sid]['x'] = data['x']
        players[request.sid]['y'] = data['y']
        emit('player_moved', players[request.sid], broadcast=True, include_self=False)

@socketio.on('chat_message')
def handle_chat(data):
    if request.sid in players:
        emit('chat_broadcast', {'id': players[request.sid]['id'], 'msg': data['msg']}, broadcast=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port)